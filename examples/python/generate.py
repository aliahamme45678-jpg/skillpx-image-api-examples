"""Generate and save an image using the OpenAI SDK or requests."""

import argparse
import base64
import os
import re
import sys
from pathlib import Path
from uuid import uuid4

import requests


BASE_URL = "https://api.skillpx.com/v1"
TIMEOUT = 300


def generate_with_sdk(api_key, payload, headers):
    from openai import APIConnectionError, APIStatusError, OpenAI

    with OpenAI(
        api_key=api_key, base_url=BASE_URL, timeout=TIMEOUT, max_retries=0
    ) as client:
        try:
            response = client.images.generate(**payload, extra_headers=headers)
        except APIStatusError as error:
            try:
                body = error.response.json()
            except ValueError:
                body = error.body
            raise api_error(
                error.status_code, body, error.response.headers.get("x-request-id")
            ) from None
        except APIConnectionError as error:
            raise RuntimeError(
                f"{type(error).__name__}. Check usage before retrying the same operation."
            ) from None
        return response.data, (response.model_extra or {}).get("request_id") or response._request_id


def generate_with_requests(api_key, payload, headers):
    response = requests.post(
        f"{BASE_URL}/images/generations",
        headers={**headers, "Authorization": f"Bearer {api_key}"},
        json=payload,
        timeout=(10, TIMEOUT),
        allow_redirects=False,
    )
    request_id = response.headers.get("x-request-id")
    if not 200 <= response.status_code < 300:
        try:
            body = response.json()
        except ValueError:
            body = {}
        raise api_error(response.status_code, body, request_id)
    body = response.json()
    return body["data"], body.get("request_id") or request_id


def api_error(status, body, request_id):
    body = body if isinstance(body, dict) else {}
    detail = body.get("error", body)
    detail = detail if isinstance(detail, dict) else {}
    code = detail.get("code") or "unknown_error"
    request_id = body.get("request_id") or detail.get("request_id") or request_id
    return RuntimeError(f"HTTP {status} ({code}), request_id={request_id or 'unavailable'}")


def save_image(image, output_dir):
    if image.get("b64_json"):
        content = base64.b64decode(image["b64_json"], validate=True)
    elif image.get("url"):
        # The image URL is already authorized. Never forward the API key.
        download = requests.get(image["url"], timeout=(10, 60))
        download.raise_for_status()
        content = download.content
    else:
        raise ValueError("The response contains neither b64_json nor url.")

    if content.startswith(bytes.fromhex("89504e470d0a1a0a")):
        suffix = "png"
    elif content.startswith(bytes.fromhex("ffd8ff")):
        suffix = "jpg"
    elif content.startswith(b"RIFF") and content[8:12] == b"WEBP":
        suffix = "webp"
    else:
        raise ValueError("The response does not contain a PNG, JPEG, or WebP image.")

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{uuid4()}.{suffix}"
    path.write_bytes(content)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", choices=("sdk", "requests"), default="sdk")
    parser.add_argument("--model", default="image-2.6")
    parser.add_argument("--size", default="1K")
    parser.add_argument("--prompt", default="A white ceramic cup in soft window light.")
    parser.add_argument("--format", choices=("url", "b64_json"), default="url")
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args()

    api_key = os.environ.get("SKILLPX_API_KEY", "").strip()
    operation_id = os.environ.get("SKILLPX_OPERATION_ID", "")
    if not api_key or api_key == "your_api_key_here":
        parser.error("Set SKILLPX_API_KEY before generating an image.")
    if not re.fullmatch(r"[!-~]{1,128}", operation_id):
        parser.error("Set SKILLPX_OPERATION_ID to 1-128 visible ASCII characters.")

    payload = {
        "model": args.model,
        "prompt": args.prompt,
        "size": args.size,
        "n": 1,
        "response_format": args.format,
    }
    print(f"operation_id={operation_id}", file=sys.stderr, flush=True)
    generate = generate_with_sdk if args.client == "sdk" else generate_with_requests
    images, request_id = generate(api_key, payload, {"Idempotency-Key": operation_id})
    print(f"request_id={request_id or 'unavailable'}", file=sys.stderr)
    if not images:
        raise ValueError("The response contains no images.")
    image = images[0].model_dump() if args.client == "sdk" else images[0]
    print(f"Saved {save_image(image, args.output_dir)}")


if __name__ == "__main__":
    try:
        main()
    except requests.HTTPError as error:
        sys.exit(f"Image download failed (HTTP {error.response.status_code}).")
    except requests.RequestException as error:
        sys.exit(f"{type(error).__name__}. Check usage before retrying the same operation.")
    except (ImportError, ValueError, RuntimeError, OSError) as error:
        sys.exit(str(error))

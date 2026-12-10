import { randomUUID } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { parseArgs } from "node:util";

const baseURL = "https://api.skillpx.com/v1";
const timeout = 300_000;

function apiError(status, body, headerId) {
  const detail = body?.error ?? body;
  const requestId = body?.request_id ?? detail?.request_id ?? headerId;
  return new Error(
    `HTTP ${status} (${detail?.code ?? "unknown_error"}), request_id=${requestId ?? "unavailable"}`,
  );
}

async function generateWithFetch(apiKey, payload, headers) {
  const response = await fetch(`${baseURL}/images/generations`, {
    method: "POST",
    headers: {
      ...headers,
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
    },
    body: JSON.stringify(payload),
    redirect: "error",
    signal: AbortSignal.timeout(timeout),
  });
  const headerId = response.headers.get("x-request-id");
  const body = await response.json().catch(() => null);
  if (!response.ok) throw apiError(response.status, body, headerId);
  return { images: body?.data, requestId: body?.request_id ?? headerId };
}

async function generateWithSdk(apiKey, payload, headers) {
  const { default: OpenAI } = await import("openai");
  let errorBody;
  const client = new OpenAI({
    apiKey,
    baseURL,
    timeout,
    maxRetries: 0,
    // Preserve SkillPX's top-level request_id when the SDK exposes only error details.
    fetch: async (url, options) => {
      const response = await fetch(url, { ...options, redirect: "error" });
      if (!response.ok) errorBody = await response.clone().json().catch(() => null);
      return response;
    },
  });
  try {
    const { data, request_id } = await client.images.generate(payload, { headers }).withResponse();
    return { images: data.data, requestId: data.request_id ?? request_id };
  } catch (error) {
    if (!error.status) throw error;
    throw apiError(error.status, errorBody ?? error.error, error.requestID);
  }
}

async function saveImage(image, outputDir) {
  let bytes;
  if (image.b64_json) {
    bytes = Buffer.from(image.b64_json, "base64");
  } else if (image.url) {
    // Download without forwarding the API key to the image host.
    const response = await fetch(image.url, { signal: AbortSignal.timeout(60_000) });
    if (!response.ok) throw new Error(`Image download failed (HTTP ${response.status}).`);
    bytes = Buffer.from(await response.arrayBuffer());
  } else {
    throw new Error("The response contains neither b64_json nor url.");
  }

  let extension;
  if (bytes.subarray(0, 8).equals(Buffer.from("89504e470d0a1a0a", "hex"))) {
    extension = "png";
  } else if (bytes.subarray(0, 3).equals(Buffer.from("ffd8ff", "hex"))) {
    extension = "jpg";
  } else if (bytes.toString("ascii", 0, 4) === "RIFF" && bytes.toString("ascii", 8, 12) === "WEBP") {
    extension = "webp";
  } else {
    throw new Error("The response does not contain a PNG, JPEG, or WebP image.");
  }

  await mkdir(outputDir, { recursive: true });
  const path = join(outputDir, `${randomUUID()}.${extension}`);
  await writeFile(path, bytes);
  return path;
}

async function main() {
  const { values: options } = parseArgs({
    options: {
      help: { type: "boolean", short: "h" },
      client: { type: "string", default: "fetch" },
      model: { type: "string", default: "image-2.6" },
      size: { type: "string", default: "1K" },
      prompt: { type: "string", default: "A white ceramic cup in soft window light." },
      format: { type: "string", default: "url" },
      "output-dir": { type: "string", default: "output" },
    },
  });
  if (options.help) {
    console.log(
      "Usage: node generate.mjs [--client fetch|sdk] [--model ID] [--size SIZE] " +
      "[--prompt TEXT] [--format url|b64_json] [--output-dir PATH]",
    );
    return;
  }
  if (!["fetch", "sdk"].includes(options.client) || !["url", "b64_json"].includes(options.format)) {
    throw new Error("Use --client fetch|sdk and --format url|b64_json.");
  }

  const apiKey = process.env.SKILLPX_API_KEY?.trim();
  const operationId = process.env.SKILLPX_OPERATION_ID;
  if (!apiKey || apiKey === "your_api_key_here") {
    throw new Error("Set SKILLPX_API_KEY before generating an image.");
  }
  if (!operationId || !/^[!-~]{1,128}$/.test(operationId) || /\s/.test(operationId)) {
    throw new Error("Set SKILLPX_OPERATION_ID to 1–128 visible ASCII characters.");
  }

  const payload = {
    model: options.model,
    prompt: options.prompt,
    size: options.size,
    n: 1,
    response_format: options.format,
  };
  console.error(`operation_id=${operationId}`);
  const generate = options.client === "sdk" ? generateWithSdk : generateWithFetch;
  const { images, requestId } = await generate(apiKey, payload, { "Idempotency-Key": operationId });
  console.error(`request_id=${requestId ?? "unavailable"}`);
  if (!images?.length) throw new Error("The response contains no images.");
  console.log(`Saved ${await saveImage(images[0], options["output-dir"])}`);
}

main().catch((error) => {
  console.error(error.message);
  console.error("If the generation status is uncertain, check usage before retrying.");
  process.exitCode = 1;
});

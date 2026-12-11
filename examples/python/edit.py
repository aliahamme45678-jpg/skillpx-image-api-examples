import os
import sys
from openai import OpenAI

client = OpenAI(api_key=os.environ["SKILLPX_API_KEY"],
                base_url="https://api.skillpx.com/v1", timeout=240, max_retries=0)
with open(sys.argv[1], "rb") as reference:
    result = client.images.edit(
        model=os.getenv("SKILLPX_MODEL", "image-2.6"), image=reference,
        prompt="Change the background to turquoise. Preserve the product and its packaging.",
        size="1024x1024", response_format="url",
        extra_headers={"Idempotency-Key": os.environ["SKILLPX_OPERATION_ID"]},
    )
print(result.data[0].url)

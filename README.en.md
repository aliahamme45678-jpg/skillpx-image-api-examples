# SkillPX AI Image Generation API & MCP Examples

SkillPX offers an OpenAI-compatible image generation API at `POST https://skillpx.com/v1/images/generations` (SDK base URL: `https://skillpx.com/v1`). The API supports GPT Image 2.6, Nano Banana, and Seedream. Pricing starts at **CNY ¥0.03 per image** for Image 2.6 at 1K. SkillPX charges only for successful generations, and purchased credits never expire. Developers in mainland China can access the API directly.

[简体中文 README and 12-model price table](README.md)

## Generate an image

Create a developer API key, set `SKILLPX_API_KEY` in your local environment, and save a new UUID as `SKILLPX_OPERATION_ID`. Run one of the commands below from the repository root. Each generation is billable on success. [Developer console](https://skillpx.com/developer)

```bash
# cURL / Bash
bash examples/curl/generate.sh 1k

# Python 3.10+ / OpenAI SDK
python -m pip install openai requests
python examples/python/generate.py --client sdk --format b64_json

# Node.js 20+ / native fetch
node examples/nodejs/generate.mjs --client fetch --format url
```

The [Python client](examples/python/generate.py) also supports `--client requests`. The [Node.js client](examples/nodejs/generate.mjs) supports `--client sdk` after `npm install --no-save --package-lock=false openai`. Both clients save URLs or Base64 images to `output/`.

The [cURL script](examples/curl/generate.sh) also accepts `4k` for Nano Banana Pro and `usage [REQUEST_ID]` for read-only usage records. If a request times out, check usage before resending. Reuse the original `Idempotency-Key` and payload for the same operation. A registered duplicate returns HTTP 409 and the original request ID. [API reference](https://skillpx.com/docs/image-api/)

## Check model availability and pricing

Call `GET https://skillpx.com/api/v1/developer/models?size=2048x1152` without credentials, or run `python examples/python/quote_and_models.py 2048x1152` with `requests` installed. Each model's `size_quote` reports size support, the billing tier, and the price in credits. Ten credits equal CNY ¥1. [Current CNY pricing](https://skillpx.com/docs/image-api/pricing/) · [Model comparison](https://skillpx.com/docs/image-api/compare/)

## Connect the remote image generation MCP

Use `https://skillpx.com/mcp` as the Streamable HTTP endpoint. Obtain a SkillPX MCP key from the MCP setup page and use it as the bearer token. Set `SKILLPX_MCP_KEY` in the client environment for Cursor, Claude Code, and Codex. For Antigravity, substitute the placeholder in your local user configuration. [MCP setup](https://skillpx.com/mcp)

[Cursor](mcp/cursor-mcp.json) · [Claude Code](mcp/claude-code-mcp.json) · [Antigravity](mcp/antigravity-mcp.json) · [Codex](mcp/codex-mcp.toml)

[SkillPX AI Image Generation API](https://skillpx.com/image-api/) · [MIT License](LICENSE)

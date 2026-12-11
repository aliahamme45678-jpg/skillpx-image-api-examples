# SkillPX AI Image Generation API & MCP Examples

SkillPX offers an OpenAI-compatible image generation API at `POST https://api.skillpx.com/v1/images/generations` (SDK base URL: `https://api.skillpx.com/v1`). The API supports GPT Image 2.6, Nano Banana, and Seedream. The table below lists CNY prices for every supported size. SkillPX charges only for successful generations, and purchased credits never expire. Developers in mainland China can access the API directly.

[简体中文 README and 12-model price table](README.md)

- Interactive API Docs (Apifox): https://s.apifox.cn/fa2bdeb7-d619-4ca0-af85-cfd4ded0eeab

## Model prices in CNY per image

All 12 models support reference image edits with the same per-image pricing as generation. The four Nano Banana models share 10 concurrent generation or edit requests per API key by default. Contact support for higher limits.

<!-- prices:begin -->
| Model ID | 1K | 1.5K | 2K | 4K | 8K |
|---|---:|---:|---:|---:|---:|
| `image-2.6` | ¥0.03 | — | — | — | — |
| `gpt-image-2.6-flare` | ¥0.06 | — | — | — | — |
| `gpt-image-2.6-sunburst` | ¥0.10 | — | — | — | — |
| `gpt-image-2.5` | ¥0.05 | — | ¥0.10 | ¥0.14 | — |
| `gpt-image-2.5-flare` | ¥0.12 | — | ¥0.14 | ¥0.17 | — |
| `gpt-image-2.5-sunburst` | ¥0.14 | — | ¥0.17 | ¥0.20 | — |
| `nano-banana-2` | ¥0.06 | — | ¥0.07 | ¥0.08 | — |
| `nano-banana-2.1` | ¥0.07 | — | ¥0.08 | ¥0.09 | — |
| `nano-banana-3` | ¥0.07 | — | ¥0.09 | ¥0.10 | ¥0.14 |
| `nano-banana-pro` | ¥0.10 | — | ¥0.12 | ¥0.14 | — |
| `seedream-5.5` | ¥0.20 | ¥0.22 | ¥0.27 | — | — |
| `seedream-5.0-pro` | ¥0.12 | — | ¥0.14 | — | — |
<!-- prices:end -->

For 4K/8K use `timeout=180` seconds or longer and prefer `url` responses. The original `https://skillpx.com/v1/*` endpoints remain compatible without redirects.

## Edit an image

Set `SKILLPX_API_KEY` and a fresh `SKILLPX_OPERATION_ID` for each distinct operation. Choose one example. The Python and Node examples use the OpenAI SDK. [Edit API guide](https://api.skillpx.com/docs/image-to-image-api/)

```bash
python examples/python/edit.py product.webp
node examples/nodejs/edit.mjs product.webp
bash examples/curl/edit.sh product.webp
```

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

The [cURL script](examples/curl/generate.sh) also accepts `4k` for Nano Banana Pro and `usage [REQUEST_ID]` for read-only usage records. If a request times out, check usage before resending. Reuse the original `Idempotency-Key` and payload for the same operation. A registered duplicate returns HTTP 409 and the original request ID. [API reference](https://api.skillpx.com/docs/)

## Check model availability and pricing

Call `GET https://api.skillpx.com/api/v1/developer/models?size=2048x1152` without credentials, or run `python examples/python/quote_and_models.py 2048x1152` with `requests` installed. Each model's `size_quote` reports size support, the billing tier, and the price in credits. Ten credits equal CNY ¥1. [Current CNY pricing](https://api.skillpx.com/docs/pricing/) · [Model comparison](https://api.skillpx.com/docs/compare/)

## Connect the remote image generation MCP

Use `https://api.skillpx.com/mcp` as the Streamable HTTP endpoint. Obtain a SkillPX MCP key from the MCP setup page and use it as the bearer token. Set `SKILLPX_MCP_KEY` in the client environment for Cursor, Claude Code, and Codex. For Antigravity, substitute the placeholder in your local user configuration. [MCP setup](https://skillpx.com/mcp)

[Cursor](mcp/cursor-mcp.json) · [Claude Code](mcp/claude-code-mcp.json) · [Antigravity](mcp/antigravity-mcp.json) · [Codex](mcp/codex-mcp.toml)

[SkillPX AI Image Generation API](https://api.skillpx.com/) · [MIT License](LICENSE)

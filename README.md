# SkillPX AI 生图 API & MCP 调用示例（GPT Image 2.6 / Nano Banana / Seedream）

SkillPX AI 生图 API 兼容 OpenAI Images 标准接口，文生图请求发送到 `POST https://api.skillpx.com/v1/images/generations`。
生图按人民币逐张计费，Image 2.6 的 1K 规格单价见下表，**失败 0 扣费**，充值积分永不过期。
国内开发者可以直连 API，也可以让 Cursor、Claude Code、Antigravity 或 Codex 通过远程生图 MCP `https://api.skillpx.com/mcp` 调用图片工具。

[English README](README.en.md)

- [AI 生图 API 介绍](https://api.skillpx.com/)
- [API 完整文档](https://api.skillpx.com/docs/)
- 在线调试文档（Apifox）：https://s.apifox.cn/fa2bdeb7-d619-4ca0-af85-cfd4ded0eeab
- [模型价格与各分辨率单价表](https://api.skillpx.com/docs/pricing/)
- [12 款模型实测与规格对比](https://api.skillpx.com/docs/compare/)
- [生图 MCP 一键接入](https://skillpx.com/mcp)
- [获取 API Key（开发者控制台）](https://skillpx.com/developer)

## 12 款生图模型、分辨率与人民币单价

单位为人民币元/张。每列对应一个计费分辨率，`—` 表示该模型没有这一档。表格于 2026-12-10 与公开模型目录及官网价格表核对。1 元兑换 10 积分，API、MCP 和网页生图共用账户积分。调用前查询当前模型状态和尺寸报价。[模型价格与各分辨率单价表](https://api.skillpx.com/docs/pricing/)

12 款模型均支持垫图，与文生图同价。Nano Banana 四款模型的文生图和垫图共用单 Key 默认 10 个并发名额，大批量需求可联系提额。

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

4K/8K 建议客户端 `timeout >= 180s`，优先使用 `url` 返回格式。旧地址 `https://skillpx.com/v1/*` 持续兼容，不会 301。

## 垫图与图生图

设置 `SKILLPX_API_KEY`，为每次独立操作设置新的 `SKILLPX_OPERATION_ID`。以下三种调用任选一种，Python 和 Node 示例使用 OpenAI SDK。[参考图编辑文档](https://api.skillpx.com/docs/image-to-image-api/)

```bash
python examples/python/edit.py product.webp
node examples/nodejs/edit.mjs product.webp
bash examples/curl/edit.sh product.webp
```

## 5 分钟快速上手

在仓库根目录打开终端。从开发者控制台创建 Key，在本机设置 `SKILLPX_API_KEY`。为每次新生图生成并保存一个 UUID，设为 `SKILLPX_OPERATION_ID`。选一种示例执行，成功出图会扣费。同一任务断线重发时，沿用原编号和原参数。示例直接读取进程环境变量，请勿把真实密钥写进代码或提交到 Git。[获取 API Key（开发者控制台）](https://skillpx.com/developer)

Bash（含 Git Bash）可以用下列方式输入值。

```bash
read -rsp 'SkillPX API Key: ' SKILLPX_API_KEY; printf '\n'
read -rp 'New operation UUID: ' SKILLPX_OPERATION_ID
export SKILLPX_API_KEY SKILLPX_OPERATION_ID
```

PowerShell 7 可用 `$env:SKILLPX_API_KEY = Read-Host -MaskInput 'SkillPX API Key'`。每次新任务可用 `$env:SKILLPX_OPERATION_ID = [guid]::NewGuid().ToString()` 生成编号，运行前保存它。

### cURL

```bash
# 直接调用接口，返回 JSON（Bash / Git Bash）
curl -fsS --retry 0 --max-time 300 'https://api.skillpx.com/v1/images/generations' \
  -H "Authorization: Bearer $SKILLPX_API_KEY" \
  -H "Idempotency-Key: $SKILLPX_OPERATION_ID" \
  -H 'Content-Type: application/json' \
  --data '{"model":"image-2.6","prompt":"白色陶瓷杯，窗边自然光","size":"1K","n":1,"response_format":"url"}'
```

[完整 cURL 脚本](examples/curl/generate.sh) 支持 `1k`（Image 2.6）、`4k`（Nano Banana Pro）、`quote [SIZE]`（免费询价）和 `usage [REQUEST_ID]`（只读用量）。例如运行 `bash examples/curl/generate.sh quote 2048x1152`。运行 `bash examples/curl/generate.sh 4k` 前，为这次新生图换一个新任务编号。

### Python 3.10+

```bash
python -m pip install openai requests
python examples/python/generate.py --client sdk --format b64_json
```

[Python 生图示例](examples/python/generate.py) 也支持 `--client requests --format url`，两种客户端都会把图片保存到 `output/`。只查模型与尺寸价格时，执行 `python examples/python/quote_and_models.py 2048x1152` 即可，依赖 `requests`，无需 API Key。

### Node.js 20+

```bash
node examples/nodejs/generate.mjs --client fetch --format url
```

[Node.js 生图示例](examples/nodejs/generate.mjs) 的原生 `fetch` 无需安装依赖。使用官方 SDK 时，先运行 `npm install --no-save --package-lock=false openai`，再运行 `node examples/nodejs/generate.mjs --client sdk --format b64_json`。两种客户端都将图片保存到 `output/`。

## 生图 MCP 配置

SkillPX 生图 MCP 使用 Streamable HTTP。登录 MCP 接入页取得 `SKILLPX_MCP_KEY` 对应的 MCP Key。Cursor、Claude Code 和 Codex 从其进程环境读取该变量。配置后重新连接，先让助手列出图片工具或查询规格，再按需生成图片。[生图 MCP 一键接入](https://skillpx.com/mcp)

### Cursor

将 `skillpx` 条目合并到用户目录的 `~/.cursor/mcp.json`，或使用项目内的 `.cursor/mcp.json`。配置文件可直接复制。[Cursor 配置文件](mcp/cursor-mcp.json) · [Cursor 接入说明](https://api.skillpx.com/docs/mcp/cursor/)

```json
{
  "mcpServers": {
    "skillpx": {
      "url": "https://api.skillpx.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:SKILLPX_MCP_KEY}"
      }
    }
  }
}
```

### Claude Code

将 `skillpx` 条目合并到项目根目录的 `.mcp.json`，启动 Claude Code 后在 `/mcp` 检查状态。[Claude Code 配置文件](mcp/claude-code-mcp.json) · [Claude Code 接入说明](https://api.skillpx.com/docs/mcp/claude-code/)

```json
{
  "mcpServers": {
    "skillpx": {
      "type": "http",
      "url": "https://api.skillpx.com/mcp",
      "headers": {
        "Authorization": "Bearer ${SKILLPX_MCP_KEY}"
      }
    }
  }
}
```

### Antigravity

从 MCP 管理界面打开实际使用的 `mcp_config.json`，合并 `skillpx` 条目，并在本机用户配置中替换 `your_mcp_key_here`。真实 Key 仅留在本机。[Antigravity 配置文件](mcp/antigravity-mcp.json) · [Antigravity 接入说明](https://api.skillpx.com/docs/mcp/antigravity/)

```json
{
  "mcpServers": {
    "skillpx": {
      "serverUrl": "https://api.skillpx.com/mcp",
      "headers": {
        "Authorization": "Bearer your_mcp_key_here"
      }
    }
  }
}
```

### Codex

将这段配置合并到 `~/.codex/config.toml`，在 Codex 的进程环境中设置 `SKILLPX_MCP_KEY`。[Codex 配置文件](mcp/codex-mcp.toml) · [Codex 接入说明](https://api.skillpx.com/docs/mcp/codex/)

```toml
[mcp_servers.skillpx]
url = "https://api.skillpx.com/mcp"
bearer_token_env_var = "SKILLPX_MCP_KEY"
```

## 常见问题

### SkillPX 生图 API 兼容 OpenAI SDK 吗？

兼容 OpenAI Images 文生图调用。Python 的 `OpenAI(base_url=...)` 和 Node.js 的 `new OpenAI({ baseURL: ... })` 都设为 `https://api.skillpx.com/v1`，填入 SkillPX 开发者 Key 和表中的 Model ID，调用 `images.generate`。每次传 `n: 1`，客户端兼容 `url` 和 `b64_json`。[API 完整文档](https://api.skillpx.com/docs/)

### 生图失败或客户端超时会扣费吗？

服务端成功出图才扣费，服务端判定失败不扣费。客户端超时后，服务端仍可能完成并计费。先用 `bash examples/curl/generate.sh usage "$SKILLPX_REQUEST_ID"` 查询，拿不到请求 ID 时查最近记录或开发者控制台。[API 完整文档](https://api.skillpx.com/docs/)

### 怎么用幂等键防重复出图和扣费？

每次新任务使用唯一 `Idempotency-Key`。同一任务如需重发，使用原键和原参数，并关闭 SDK 自动重试。已登记的键再次提交时会返回 `409 duplicate_request` 和原 `request_id`，可据此查询原任务的用量状态。[API 完整文档](https://api.skillpx.com/docs/)

### 如何免费查精确尺寸和计费档位？

调用 `GET https://api.skillpx.com/api/v1/developer/models?size=2048x1152`，查看对应模型的 `size_quote`，重点看 `status`、`billing_tier` 和 `price_credits`。例如 Nano Banana Pro 对 `2048x1152` 报 2K 档，单价见上表，Image 2.6 对这个尺寸返回 `unsupported_size`。成功询价后，生成仍传原始宽高。查询免鉴权且不扣费。[API 完整文档](https://api.skillpx.com/docs/)

### API Key 和 MCP Key 从哪里获取？

API Key 在开发者控制台创建，用于生成接口和用量接口。MCP Key 在生图 MCP 接入页登录后获取，用于远程 MCP 的 `Authorization: Bearer …` 请求头。[获取 API Key（开发者控制台）](https://skillpx.com/developer) · [生图 MCP 一键接入](https://skillpx.com/mcp)

示例代码采用 [MIT 许可证](LICENSE)。

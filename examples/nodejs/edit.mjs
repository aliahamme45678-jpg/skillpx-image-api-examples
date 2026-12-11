import fs from "node:fs";
import OpenAI from "openai";

const client = new OpenAI({ apiKey: process.env.SKILLPX_API_KEY,
  baseURL: "https://api.skillpx.com/v1", timeout: 240000, maxRetries: 0 });
if (!process.env.SKILLPX_OPERATION_ID) throw new Error("Set SKILLPX_OPERATION_ID");
const result = await client.images.edit({
  model: process.env.SKILLPX_MODEL || "image-2.6",
  image: fs.createReadStream(process.argv[2]),
  prompt: "Change the background to turquoise. Preserve the product and its packaging.",
  size: "1024x1024", response_format: "url",
}, { headers: { "Idempotency-Key": process.env.SKILLPX_OPERATION_ID } });
console.log(result.data[0].url);

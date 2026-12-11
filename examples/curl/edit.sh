#!/usr/bin/env bash
set -eu
curl --fail-with-body --retry 0 --max-time 240 https://api.skillpx.com/v1/images/edits \
  -H "Authorization: Bearer ${SKILLPX_API_KEY:?}" \
  -H "Idempotency-Key: ${SKILLPX_OPERATION_ID:?}" \
  -F "model=${SKILLPX_MODEL:-image-2.6}" -F "image=@${1:?reference file required}" \
  -F 'prompt=Change the background to turquoise. Preserve the product.' \
  -F 'size=1024x1024' -F 'response_format=url'

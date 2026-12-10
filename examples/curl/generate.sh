#!/usr/bin/env bash
set -euo pipefail

base_url='https://api.skillpx.com'
export LC_ALL=C

usage() {
  cat <<'HELP'
Usage: bash examples/curl/generate.sh COMMAND
  1k                    Generate one 1K Image 2.6 image (billable on success)
  4k                    Generate one 4K Nano Banana Pro image (billable on success)
  quote [SIZE]          Quote a size without a key (default: 2048x1152)
  usage [REQUEST_ID]    Read usage for this API key (last 7 days or exact ID)

Set SKILLPX_API_KEY for 1k/4k/usage. For generation, save a unique
SKILLPX_OPERATION_ID before sending. If you need to resend the same
operation, reuse that ID and the same command.
HELP
}

require_api_key() {
  if [[ -z ${SKILLPX_API_KEY:-} || ${SKILLPX_API_KEY:-} == your_api_key_here ]]; then
    printf 'Set SKILLPX_API_KEY first.\n' >&2
    exit 2
  fi
}

generate() {
  require_api_key
  local operation_id=${SKILLPX_OPERATION_ID:-}
  if [[ ! $operation_id =~ ^[!-~]{1,128}$ ]]; then
    printf 'Set SKILLPX_OPERATION_ID to 1–128 visible ASCII characters.\n' >&2
    exit 2
  fi
  printf 'operation_id=%s\n' "$operation_id" >&2
  curl -q --silent --show-error --fail-with-body --retry 0 --max-time 300 \
    "$base_url/v1/images/generations" \
    -H "Authorization: Bearer $SKILLPX_API_KEY" \
    -H "Idempotency-Key: $operation_id" \
    -H 'Content-Type: application/json' \
    --data-binary "$1"
}

case "${1:-help}" in
  1k)
    generate '{"model":"image-2.6","prompt":"A white ceramic cup in soft window light.","size":"1K","n":1,"response_format":"url"}'
    ;;
  4k)
    generate '{"model":"nano-banana-pro","prompt":"A coastal observatory under a clear night sky, fine architectural detail.","size":"4K","n":1,"response_format":"url"}'
    ;;
  quote)
    curl -q --silent --show-error --fail-with-body --max-time 30 --get \
      "$base_url/api/v1/developer/models" --data-urlencode "size=${2:-2048x1152}"
    ;;
  usage)
    require_api_key
    filters=(--data-urlencode 'days=7' --data-urlencode 'page=1' --data-urlencode 'page_size=20')
    if [[ -n ${2:-} ]]; then
      filters=(--data-urlencode "request_id=$2")
    fi
    curl -q --silent --show-error --fail-with-body --max-time 30 --get \
      "$base_url/api/v1/developer/usage" \
      -H "Authorization: Bearer $SKILLPX_API_KEY" "${filters[@]}"
    ;;
  help|-h|--help)
    usage
    ;;
  *)
    usage >&2
    exit 2
    ;;
esac

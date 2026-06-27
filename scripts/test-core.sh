#!/usr/bin/env bash
# Smoke-test the core classify + compose path via OpenRouter (run on VPS with .env loaded).
# Usage: OPENROUTER_API_KEY=sk-or-... ./scripts/test-core.sh

set -euo pipefail

: "${OPENROUTER_API_KEY:?Set OPENROUTER_API_KEY}"

MESSAGE="${1:-I am furious about my viewing! Also what is the price for https://www.daft.ie/for-sale/example }"

curl -s https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer ${OPENROUTER_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "HTTP-Referer: https://ai-development.ie" \
  -H "X-Title: Property Support Demo" \
  -d "$(jq -n \
    --arg msg "$MESSAGE" \
    '{
      model: "google/gemini-2.5-flash",
      response_format: { type: "json_object" },
      messages: [
        { role: "system", content: "Classify for property support demo. Return JSON: sentiment, query_type, listing_url, search_query, confidence." },
        { role: "user", content: $msg }
      ]
    }')" | jq .

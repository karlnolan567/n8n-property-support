// Parse OpenRouter classification response
const item = $input.first().json;
const content = item.choices?.[0]?.message?.content ?? item.message?.content ?? '{}';
let parsed;
try {
  parsed = typeof content === 'string' ? JSON.parse(content) : content;
} catch {
  parsed = {
    sentiment: 'not_angry',
    query_type: 'general',
    listing_url: null,
    search_query: null,
    confidence: 0.5,
  };
}
const input = $('Set Input').first().json;
const messageBody = (input.message_body ?? '').toString();
const queryType = parsed.query_type || 'general';

// Escalation requires explicit complaint/hostility in the message text.
// The LLM over-flags routine property searches as angry — do not trust its label alone.
const COMPLAINT_RE = /\b(angry|annoyed|annoying|furious|frustrated|unacceptable|ridiculous|disgusted|outraged|terrible service|useless|unprofessional|complaint|complaining|disappointed|fed up|very upset|sick of|had enough|third time|3rd time|no one has|nobody has|still waiting|haven't heard|havent heard|no response|never replied|never responded|worst experience|incompetent|disgraceful)\b/i;

function detectSentiment(text, qType) {
  const t = text.trim();
  if (!t) return 'not_angry';

  const hasComplaint = COMPLAINT_RE.test(t);
  const isShouting = t.length > 20 && t === t.toUpperCase() && /[A-Z]{4,}/.test(t);

  if (hasComplaint || isShouting) {
    return 'angry';
  }

  // Routine property lookups are never angry without complaint language.
  if (qType === 'property_search' || qType === 'listing_url') {
    return 'not_angry';
  }

  return 'not_angry';
}

return [{
  json: {
    ...input,
    sentiment: detectSentiment(messageBody, queryType),
    query_type: queryType,
    listing_url: parsed.listing_url || null,
    search_query: parsed.search_query || null,
    confidence: parsed.confidence ?? 0.5,
  },
}];

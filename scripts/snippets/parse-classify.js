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

// Escalation uses message text only — never trust the LLM sentiment label.
const COMPLAINT_RE = /\b(angry|annoyed|annoying|furious|frustrated|unacceptable|ridiculous|disgusted|outraged|terrible service|useless|unprofessional|complaint|complaining|disappointed|fed up|very upset|sick of|had enough|not working|doesn't work|does not work|isn't working|is not working|(?:first|second|third|fourth|fifth|sixth|fouth|\d+(?:st|nd|rd|th))\s+time|no one has|nobody has|still waiting|haven't heard|havent heard|no response|never replied|never responded|worst experience|incompetent|disgraceful|sent this message|don'?t ignore|do not ignore|ignore this message|really need this|need this (?:query|question) answered|please answer|stop ignoring)\b/i;

function detectSentiment(text) {
  const t = text.trim();
  if (!t) return 'not_angry';

  if (COMPLAINT_RE.test(t)) return 'angry';
  if (t.length > 20 && t === t.toUpperCase() && /[A-Z]{4,}/.test(t)) return 'angry';

  return 'not_angry';
}

return [{
  json: {
    ...input,
    sentiment: detectSentiment(messageBody),
    query_type: queryType,
    listing_url: parsed.listing_url || null,
    search_query: parsed.search_query || null,
    confidence: parsed.confidence ?? 0.5,
  },
}];

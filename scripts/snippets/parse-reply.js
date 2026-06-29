// Parse Compose Reply LLM output and merge with classification context.
const item = $input.first().json;
const content = item.choices?.[0]?.message?.content ?? '{}';
let reply_body = '';
try {
  const parsed = typeof content === 'string' ? JSON.parse(content) : content;
  reply_body = parsed.reply_body || (typeof content === 'string' ? content : JSON.stringify(content));
} catch {
  reply_body = typeof content === 'string' ? content : JSON.stringify(content);
}

const base = $('Prepare Compose').first().json;

return [{ json: { ...base, reply_body } }];

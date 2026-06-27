// Parse Compose Reply LLM output and merge with the branch that ran.
function nodeJson(name) {
  try {
    const n = $(name);
    if (n?.first()) return n.first().json;
  } catch {
    // Node was not executed on this branch — expected for switch paths.
  }
  return null;
}

const item = $input.first().json;
const content = item.choices?.[0]?.message?.content ?? '{}';
let reply_body = '';
try {
  const parsed = typeof content === 'string' ? JSON.parse(content) : content;
  reply_body = parsed.reply_body || (typeof content === 'string' ? content : JSON.stringify(content));
} catch {
  reply_body = typeof content === 'string' ? content : JSON.stringify(content);
}

const base =
  nodeJson('Parse Listing HTML') ||
  nodeJson('Parse Search HTML') ||
  nodeJson('General Query') ||
  nodeJson('Parse Classify');

return [{ json: { ...base, reply_body } }];

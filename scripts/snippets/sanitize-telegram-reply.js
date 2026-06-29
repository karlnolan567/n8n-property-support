// Strip markdown, escape HTML, remove inline URLs; append one Daft anchor link.
const core = $input.first().json;
let text = (core.reply_body ?? '').toString();
text = text
  .replace(/\*\*/g, '')
  .replace(/\*/g, '-')
  .replace(/_/g, '')
  .replace(/`/g, "'")
  .replace(/https?:\/\/\S+/g, '')
  .replace(/[ \t]+\n/g, '\n')
  .replace(/\n{3,}/g, '\n\n')
  .replace(/\n*This message was sent automatically with n8n[^\n]*/gi, '')
  .trim();

function escapeHtml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

let body = escapeHtml(text);
const searchUrl = core.listing_search_url;
if (searchUrl && core.query_type === 'property_search') {
  const href = searchUrl.replace(/&/g, '&amp;');
  body += `\n\n<a href="${href}">Search matching listings on Daft.ie</a>`;
}

return [{ json: { ...core, reply_body: body } }];

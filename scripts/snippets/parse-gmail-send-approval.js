// Parse approval reply in karlnolancompany@gmail.com inbox.
const email = $input.first().json;
const subject = (email.subject || '').toString();
const body = (email.text || email.snippet || '').toString();
const combined = `${subject}\n${body}`;

const tokenMatch = combined.match(/Ref:\s*([a-f0-9]{8})/i) || combined.match(/\b([a-f0-9]{8})\b/);
const token = tokenMatch ? tokenMatch[1] : '';

if (!token) {
  return [];
}

// Ignore the initial approval request (not a human reply).
if (/waiting for your approval/i.test(body) || /Approval required/i.test(body)) {
  return [];
}

const firstLine = body.trim().split(/\r?\n/).find((line) => line.trim())?.trim().toUpperCase() || '';
let action = '';
if (firstLine === 'APPROVE' || firstLine.startsWith('APPROVE ')) action = 'approve';
else if (firstLine === 'DENY' || firstLine.startsWith('DENY ')) action = 'deny';

if (!action) {
  return [];
}

return [{
  json: {
    source: 'gmail',
    action,
    token,
    gmail_message_id: email.id,
  },
}];

// Persist escalation email and prepare Telegram approval message + callback tokens.
const fs = require('fs');
const crypto = require('crypto');

const esc = $input.first().json;
const token = crypto.randomBytes(4).toString('hex');
const managerChatId = ($env.MANAGER_TELEGRAM_CHAT_ID || '7813999484').toString();

function escapeTelegramHtml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

const payload = {
  token,
  subject: esc.subject,
  body: esc.body,
  channel: esc.channel,
  sender_label: esc.sender_label,
  created_at: new Date().toISOString(),
};

fs.mkdirSync('/files/escalations', { recursive: true });
fs.writeFileSync(`/files/escalations/${token}.json`, JSON.stringify(payload));

const previewRaw = esc.body.length > 3500 ? `${esc.body.slice(0, 3500)}\n...(truncated)` : esc.body;
const preview = escapeTelegramHtml(previewRaw);
const approvalText = [
  'ESCALATION APPROVAL REQUIRED',
  '',
  `Subject: ${escapeTelegramHtml(esc.subject)}`,
  '',
  '--- Email body preview ---',
  preview,
  '',
  'Tap Approve to send the manager email, or Deny to skip.',
].join('\n');

return [{
  json: {
    ...esc,
    escalation_token: token,
    manager_chat_id: managerChatId,
    approval_text: approvalText,
    approve_callback: `esc:approve:${token}`,
    deny_callback: `esc:deny:${token}`,
  },
}];

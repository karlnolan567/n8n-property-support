// Persist outbound email and build Gmail approval request in the support inbox.
const fs = require('fs');
const crypto = require('crypto');

const item = $input.first().json;
if (item.error === 'empty') {
  return [{ json: item }];
}

const token = crypto.randomBytes(4).toString('hex');
const supportEmail = ($env.SUPPORT_EMAIL || 'karlnolancompany@gmail.com').toString();
const recipientEmail = ($env.MANAGER_EMAIL || 'karlnolan@gmail.com').toString();

const payload = {
  token,
  outbound_subject: item.outbound_subject,
  outbound_body: item.outbound_body,
  chat_id: item.chat_id,
  sender_id: item.sender_id,
  sender_label: item.sender_label,
  created_at: new Date().toISOString(),
};

fs.mkdirSync('/files/sends', { recursive: true });
fs.writeFileSync(`/files/sends/${token}.json`, JSON.stringify(payload));

const approvalSubject = `[SEND APPROVAL] Ref: ${token}`;

return [{
  json: {
    ...item,
    token,
    approval_email: supportEmail,
    recipient_email: recipientEmail,
    approval_subject: approvalSubject,
  },
}];

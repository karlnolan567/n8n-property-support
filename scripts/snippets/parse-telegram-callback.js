// Parse Telegram inline-button callback (esc:approve:TOKEN or esc:deny:TOKEN).
const body = $input.first().json.body || {};
const cq = body.callback_query;
if (!cq) {
  throw new Error('Expected callback_query in webhook body');
}

const data = (cq.data || '').toString();
const parts = data.split(':');
const action = parts[1] || '';
const token = parts[2] || '';

if (!['approve', 'deny'].includes(action) || !token) {
  throw new Error(`Unrecognised escalation callback: ${data}`);
}

return [{
  json: {
    action,
    token,
    callback_query_id: cq.id,
    manager_chat_id: cq.message?.chat?.id,
    approval_message_id: cq.message?.message_id,
  },
}];

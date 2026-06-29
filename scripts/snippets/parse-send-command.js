// Parse /send <message> from Telegram execute-workflow input.
const input = $input.first().json;
const raw = (input.message_text || '').toString().trim();
const match = raw.match(/^\/send(?:@\w+)?\s*([\s\S]*)$/i);

if (!match) {
  throw new Error(`Expected /send command, got: ${raw.slice(0, 80)}`);
}

const outboundBody = (match[1] || '').trim();
if (!outboundBody) {
  return [{
    json: {
      ...input,
      error: 'empty',
      ack_text: 'Usage: /send <message>\n\nExample: /send Hello from the bot',
    },
  }];
}

const senderLabel = input.sender_label || 'Telegram user';
const subject = `Telegram /send from ${senderLabel}`;

return [{
  json: {
    ...input,
    outbound_subject: subject,
    outbound_body: outboundBody,
    ack_text: 'Approval request sent to karlnolancompany@gmail.com. Reply APPROVE or DENY to that email before anything is sent to karlnolan@gmail.com.',
  },
}];

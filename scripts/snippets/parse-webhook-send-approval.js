// Parse GET /webhook/send-approval?token=...&action=approve|deny
const q = $input.first().json.query || {};
const token = (q.token || '').toString();
const action = (q.action || '').toString().toLowerCase();

if (!/^[a-f0-9]{8}$/i.test(token) || !['approve', 'deny'].includes(action)) {
  return [{
    json: {
      source: 'webhook',
      invalid: true,
      token,
      action,
    },
  }];
}

return [{
  json: {
    source: 'webhook',
    invalid: false,
    token,
    action,
  },
}];

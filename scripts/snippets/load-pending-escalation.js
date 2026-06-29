// Load pending escalation email by token from /files/escalations/.
const fs = require('fs');
const input = $input.first().json;
const token = input.token;
const path = `/files/escalations/${token}.json`;

if (!fs.existsSync(path)) {
  throw new Error(`No pending escalation found for token ${token} (expired or already handled)`);
}

const pending = JSON.parse(fs.readFileSync(path, 'utf8'));
try {
  fs.unlinkSync(path);
} catch {
  // already removed
}

return [{
  json: {
    ...input,
    ...pending,
  },
}];

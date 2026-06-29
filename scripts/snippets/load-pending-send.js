// Load pending /send email by token from /files/sends/.
const fs = require('fs');
const input = $input.first().json;
const token = input.token;
const path = `/files/sends/${token}.json`;

if (!fs.existsSync(path)) {
  return [{
    json: {
      ...input,
      found: false,
    },
  }];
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
    found: true,
  },
}];

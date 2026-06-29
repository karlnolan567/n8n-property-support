// Build HTML approval email with Approve / Deny buttons for /send.
function escapeHtml(s) {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

const item = $input.first().json;
const token = item.token;
const webhookBase = ($env.WEBHOOK_URL || ($env.N8N_PUBLIC_HOST ? `https://${$env.N8N_PUBLIC_HOST}` : '')).toString().replace(/\/$/, '');
const baseUrl = webhookBase ? `${webhookBase}/webhook/send-approval` : '';
const approveUrl = `${baseUrl}?token=${encodeURIComponent(token)}&action=approve`;
const denyUrl = `${baseUrl}?token=${encodeURIComponent(token)}&action=deny`;

const preview = escapeHtml(item.outbound_body || '');
const sender = escapeHtml(item.sender_label || 'Telegram user');
const senderId = escapeHtml(String(item.sender_id || ''));
const recipient = escapeHtml(item.recipient_email || 'karlnolan@gmail.com');

const buttonRow = baseUrl
  ? `<table role="presentation" cellpadding="0" cellspacing="0" style="margin:28px 0 8px;">
  <tr>
    <td style="padding-right:12px;">
      <a href="${approveUrl}" style="display:inline-block;background:#15803d;color:#ffffff;text-decoration:none;font-weight:600;font-size:15px;padding:12px 28px;border-radius:8px;">Approve</a>
    </td>
    <td>
      <a href="${denyUrl}" style="display:inline-block;background:#b91c1c;color:#ffffff;text-decoration:none;font-weight:600;font-size:15px;padding:12px 28px;border-radius:8px;">Deny</a>
    </td>
  </tr>
</table>`
  : `<p style="color:#b45309;">Webhook URL not configured — reply to this email with <strong>APPROVE</strong> or <strong>DENY</strong> on the first line.</p>`;

const approvalBodyHtml = `<!DOCTYPE html>
<html>
<body style="margin:0;padding:0;background:#f4f6f8;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#1f2937;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f8;padding:32px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 2px 8px rgba(15,23,42,0.08);">
          <tr>
            <td style="background:#1e3a5f;padding:24px 28px;">
              <p style="margin:0;font-size:12px;letter-spacing:0.08em;text-transform:uppercase;color:#93c5fd;">Telegram /send</p>
              <h1 style="margin:8px 0 0;font-size:22px;line-height:1.3;color:#ffffff;">Approval required</h1>
            </td>
          </tr>
          <tr>
            <td style="padding:28px;">
              <p style="margin:0 0 20px;font-size:15px;line-height:1.6;">A <code style="background:#f3f4f6;padding:2px 6px;border-radius:4px;">/send</code> command is waiting for your review before anything is emailed.</p>
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:20px;font-size:14px;">
                <tr><td style="padding:8px 0;color:#6b7280;width:110px;">From</td><td style="padding:8px 0;"><strong>${sender}</strong> <span style="color:#6b7280;">(${senderId})</span></td></tr>
                <tr><td style="padding:8px 0;color:#6b7280;">Will send to</td><td style="padding:8px 0;"><strong>${recipient}</strong></td></tr>
                <tr><td style="padding:8px 0;color:#6b7280;">Reference</td><td style="padding:8px 0;font-family:monospace;">${escapeHtml(token)}</td></tr>
              </table>
              <p style="margin:0 0 8px;font-size:12px;letter-spacing:0.06em;text-transform:uppercase;color:#6b7280;">Message preview</p>
              <div style="background:#f8fafc;border:1px solid #e5e7eb;border-radius:8px;padding:16px;font-size:15px;line-height:1.6;white-space:pre-wrap;">${preview}</div>
              ${buttonRow}
              <p style="margin:16px 0 0;font-size:13px;line-height:1.5;color:#6b7280;">You can also reply to this email with <strong>APPROVE</strong> or <strong>DENY</strong> on the first line.</p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>`;

return [{
  json: {
    ...item,
    approval_body_html: approvalBodyHtml,
  },
}];

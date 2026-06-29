// Build manager escalation email subject + body from Run Core output.
const core = $('Run Core').first().json;
const brief = core.manager_brief || {};
const solutions = (brief.suggested_solutions || []).map((s, i) => `${i + 1}. ${s}`).join('\n');
const body = [
  `From: ${core.sender_label}`,
  `Channel: ${core.channel}`,
  '',
  'Original message:',
  core.original_message,
  '',
  'Issue summary:',
  brief.issue_summary || 'n/a',
  '',
  'Why flagged angry:',
  brief.customer_sentiment_note || 'n/a',
  '',
  'Suggested solutions:',
  solutions || 'n/a',
  '',
  'Note: Customer already received an automated reply. Please follow up personally.',
].join('\n');

return [{
  json: {
    subject: `[ESCALATION] Angry customer — ${core.sender_label} via ${core.channel}`,
    body,
    channel: core.channel,
    sender_label: core.sender_label,
  },
}];

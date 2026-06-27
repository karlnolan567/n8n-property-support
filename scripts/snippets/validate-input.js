// Fail fast when sub-workflow is tested without a message (manual run with empty form).
const input = $input.first().json;
const body = (input.message_body ?? '').toString().trim();
if (!body) {
  throw new Error(
    'message_body is empty. When testing property-support-core manually, fill in the When Called test inputs (or use the pinned demo data). In production, Gmail/Telegram workflows pass this automatically.'
  );
}
return [{ json: input }];

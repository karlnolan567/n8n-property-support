// Parse Manager Brief LLM output; tolerate common Gemini JSON malformations.
function parseBriefContent(content) {
  if (!content) return {};
  let raw = typeof content === 'string' ? content.trim() : JSON.stringify(content);
  raw = raw.replace(/^```(?:json)?\s*/i, '').replace(/\s*```$/i, '').trim();
  // Gemini sometimes emits ""key"" and """string""" — repair before parse.
  raw = raw.replace(/""+(\w+)""+/g, '"$1"');
  raw = raw.replace(/"""(.*?)"""/gs, (_, text) => JSON.stringify(text));

  try {
    return JSON.parse(raw);
  } catch {
    const brief = {};
    for (const field of ['issue_summary', 'customer_sentiment_note', 'urgency']) {
      const match = raw.match(new RegExp(`"${field}"\\s*:\\s*"((?:\\\\.|[^"\\\\])*)"`, 's'));
      if (match) brief[field] = match[1].replace(/\\"/g, '"');
    }
    const solutionsMatch = raw.match(/"suggested_solutions"\s*:\s*\[([\s\S]*?)\]/);
    if (solutionsMatch) {
      brief.suggested_solutions = [...solutionsMatch[1].matchAll(/"((?:\\.|[^"\\])*)"/g)].map((m) =>
        m[1].replace(/\\"/g, '"'),
      );
    }
    return brief;
  }
}

const item = $input.first().json;
const content = item.choices?.[0]?.message?.content ?? '{}';
const brief = parseBriefContent(content);
const base = $('Parse Reply').first().json;
return [{ json: { ...base, manager_brief: brief } }];

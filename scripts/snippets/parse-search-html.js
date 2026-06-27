// Parse Daft search results page — top 3 listings
const raw = $input.first().json;
const html = typeof raw === 'string' ? raw : (raw.data || raw.body || '');
const input = $('Parse Classify').first().json;
const blocked = /service unavailable|access denied|cf-browser-verification|just a moment/i.test(html);

const listings = [];
const cardRegex = /data-testid="search-result"[\s\S]*?<\/a>/gi;
const blocks = html.match(cardRegex) || html.match(/<a[^>]+href="(\/for-sale\/[^"]+)"[\s\S]{0,2000}?€[\d,]+/gi) || [];

for (const block of blocks.slice(0, 3)) {
  const url = (block.match(/href="(\/[^"]+)"/) || [])[1];
  const price = (block.match(/€([\d,]+)/) || [])[1];
  const title = (block.match(/title="([^"]+)"/) || block.match(/>([^<]{10,80})</) || [])[1];
  if (url || title) {
    listings.push({
      title: (title || 'Listing').trim(),
      price: price ? `€${price}` : 'Price on request',
      url: url ? (url.startsWith('http') ? url : `https://www.daft.ie${url}`) : null,
    });
  }
}

const property_data = {
  source: 'property_search',
  search_query: input.search_query,
  listings,
  scrape_ok: !blocked && listings.length > 0,
  scrape_error: blocked ? 'Daft.ie blocked this request (common from VPS IPs)' : null,
};

return [{ json: { ...input, property_data } }];

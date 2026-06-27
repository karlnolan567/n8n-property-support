// Extract property fields from Daft listing HTML (JSON-LD + meta fallbacks)
const raw = $input.first().json;
const html = typeof raw === 'string' ? raw : (raw.data || raw.body || '');
const input = $('Parse Classify').first().json;
const blocked = /service unavailable|access denied|cf-browser-verification|just a moment/i.test(html);

function pick(re, label) {
  const m = html.match(re);
  return m ? m[1].trim() : null;
}

let title = pick(/<meta[^>]+property="og:title"[^>]+content="([^"]+)"/i, 'title');
let price = pick(/"price":\s*"([^"]+)"/i, 'price') || pick(/"price":\s*(\d+)/i, 'price');
let address = pick(/"streetAddress":\s*"([^"]+)"/i, 'address');
let beds = pick(/"numberOfBedrooms":\s*(\d+)/i, 'beds');
let baths = pick(/"numberOfBathroomsTotal":\s*(\d+)/i, 'baths');
let ber = pick(/BER[^>]*>([A-G]\d?)/i, 'ber');

const ldMatches = html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/gi) || [];
for (const block of ldMatches) {
  try {
    const raw = block.replace(/<script[^>]*>/i, '').replace(/<\/script>/i, '');
    const data = JSON.parse(raw);
    const nodes = Array.isArray(data) ? data : [data];
    for (const node of nodes) {
      if (node['@type'] === 'SingleFamilyResidence' || node['@type'] === 'Apartment' || node['@type'] === 'Product') {
        title = title || node.name;
        address = address || node.address?.streetAddress;
      }
      if (node.offers?.price) price = String(node.offers.price);
    }
  } catch {
    // ignore malformed JSON-LD blocks
  }
}

const property_data = {
  source: 'listing_url',
  title: title || 'Unknown listing',
  price: price || 'Price not listed',
  address: address || 'Address not listed',
  bedrooms: beds || 'n/a',
  bathrooms: baths || 'n/a',
  ber: ber || 'n/a',
  listing_url: input.listing_url,
  scrape_ok: !blocked && Boolean(title || price || address),
  scrape_error: blocked ? 'Daft.ie blocked this request (common from VPS IPs)' : null,
};

return [{ json: { ...input, property_data } }];

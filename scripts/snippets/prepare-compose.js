// Build Compose Reply prompts from classification (no external property API).
const input = $input.first().json;
const qt = input.query_type || 'general';

const searchQuery = (input.search_query || input.message_body || '').trim();
const encoded = encodeURIComponent(searchQuery || 'Ireland property for sale');
const listingSearchUrl = `https://www.daft.ie/property-for-sale/ireland?ad_type=sale&source=page&query=${encoded}`;

const PROPERTY_SEARCH_SYSTEM = [
  'You are the property search assistant for Rathmines Property Partners, a fictional Irish estate agency demo.',
  'The customer is searching for property listings. Use their message and the normalized search_query to answer.',
  'You do not have live access to Daft.ie — do not claim you fetched live data.',
  'Helpfully describe what kinds of properties typically match their criteria (location, price, beds), typical price ranges, and areas to consider.',
  'Then include a section titled "Examples:" with exactly 3 numbered illustrative property descriptions (not real addresses).',
  'Do not include URLs in the reply — a Daft.ie search link is appended automatically.',
  'Recommend they check Daft.ie or MyHome.ie for current listings, or contact the agency for a viewing.',
  'Plain text only — no markdown, asterisks, or underscores.',
  'Return JSON only: { "reply_body": "..." }.',
].join(' ');

const LISTING_URL_SYSTEM = [
  'You are a helpful agent for Rathmines Property Partners, a fictional Irish estate agency demo.',
  'The customer shared a property listing URL. You cannot fetch the page — discuss what they might want to know',
  '(viewing, offer process, similar stock in the area) and offer to help them proceed with the agency.',
  'Return JSON only: { "reply_body": "..." }. Plain text only — no markdown.',
].join(' ');

const GENERAL_SYSTEM = [
  'You are a helpful customer support agent for Rathmines Property Partners, a fictional Irish estate agency demo.',
  'Answer general questions about buying, renting, viewings, areas, or how to use this bot.',
  'Do not mention Daft.ie scrape failures — there is no live scrape in this demo.',
  'Return JSON only: { "reply_body": "..." }. Plain text only — no markdown.',
].join(' ');

let compose_system = GENERAL_SYSTEM;
if (qt === 'property_search') compose_system = PROPERTY_SEARCH_SYSTEM;
else if (qt === 'listing_url') compose_system = LISTING_URL_SYSTEM;

const compose_user = JSON.stringify({
  message: input.message_body,
  query_type: qt,
  search_query: input.search_query || null,
  listing_url: input.listing_url || null,
  listing_search_url: qt === 'property_search' ? listingSearchUrl : null,
});

return [{ json: { ...input, compose_system, compose_user, listing_search_url: listingSearchUrl } }];

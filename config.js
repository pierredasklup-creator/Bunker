/* $BUNKER: the only file to edit when token details are confirmed.
   Leave a value as null and the site shows it as "Pending". */
const BUNKER = {
  x: "https://x.com/BunkerTokenX", // X (Twitter) profile, e.g. "https://x.com/yourhandle" or "@yourhandle". Shown in the bar at the top.
  mint: "3yee2yMQacViqSYSCZuaMSqsjAtpVVvoGNnpZCGHqREV", // SPL token mint address, e.g. "AbC...xyz". Shown in the top bar. Turns on Copy, the Explorer link and holdings lookup.
  supply: "1,000,000,000", // e.g. "1,000,000,000"
  launch: "29 December 2026", // e.g. "14 March 2027, 18:00 UTC"
  decimals: "6", // e.g. "6"
  buy: null,           // https link where people can swap for $BUNKER. The buy button stays locked until this and mint are both set.
  venue: null,         // e.g. "Raydium"
  allocation: { gold: null, silver: null, usdt: null }, // e.g. "40%"
  rewardMints: {       // token addresses of the reward assets themselves, NOT the $BUNKER contract (that is mint, above)
    gold: "Xsv9hRk1z5ystj9MhnA7Lq4vjSsLwzL2nxrwmwtD3re",   // GLDx, Gold xStock
    silver: "XsxAd6okt8y1RRK6gNg7iJaqiWNiq5Md5EDf3ZrF2dm", // SLVx, iShares Silver Trust xStock
    usdt: "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB" // USDT on Solana
  },
  schedule: null,      // how often rewards go out
  format: "Tokens on Solana",        // how gold and silver rewards are delivered
  eligibility: "$BUNKER holders",
  minimum: null        // smallest holding that qualifies, e.g. "10,000 $BUNKER"
};
if (typeof window !== 'undefined') window.BUNKER = BUNKER; else module.exports = BUNKER; // shared with api/holdings.js

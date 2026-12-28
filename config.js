/* $BUNKER: the only file to edit when token details are confirmed.
   Leave a value as null and the site shows it as "Pending". */
const BUNKER = {
  mint: null,          // SPL token mint address, e.g. "AbC...xyz". Turns on Copy, the Explorer link and holdings lookup.
  supply: null,        // e.g. "1,000,000,000"
  launch: null,        // e.g. "14 March 2027, 18:00 UTC"
  decimals: null,      // e.g. "6"
  venue: null,         // e.g. "Raydium"
  allocation: { gold: null, silver: null, usdt: null }, // e.g. "40%"
  schedule: null,      // how often rewards go out
  format: null,        // how gold and silver rewards are delivered
  eligibility: null    // e.g. minimum holding
};
if (typeof window !== 'undefined') window.BUNKER = BUNKER; else module.exports = BUNKER; // shared with api/holdings.js

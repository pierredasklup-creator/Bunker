/* Copy and layout data for every room. x/y/w/h are % positions on the floor plan render. */
const ROOMS = [
  { id:'airlock', key:'airlock', name:'Airlock', x:6.5, y:4.4, w:28.7, h:46.1, info:'The only way in. A steel vault door stands between the outside world and the reserves.', tour:'The blast door shuts behind you. You are in the airlock. Behind this door sit the three essentials: gold, silver and USDT.' },
  { id:'vault', key:'reward', name:'Reward Vault', x:35.7, y:8.6, w:28.7, h:41.9, info:'Gold on the left, silver on the right, USDT in the middle. Pick up each asset and turn it over.', tour:'The Reward Vault. This is the basket: three assets side by side. How much of each goes to holders is still pending.' },
  { id:'lab', key:'lab', name:'Concept Lab', x:64.8, y:12.9, w:28.7, h:37.6, info:'Three specimens under glass, and the reasoning behind a three-asset reward system.', tour:'The Concept Lab. Each specimen behaves differently, and each has its own risks. That difference is the idea.' },
  { id:'desk', key:'desk', name:'Launch Desk', x:64.8, y:49.9, w:28.7, h:37.6, info:'Token status, contract address and the Solana Explorer link.', tour:'The Launch Desk. When the contract address is confirmed it appears here first. Until then, treat any address you see elsewhere as fake.' },
  { id:'records', key:'records', name:'Records Terminal', x:35.7, y:49.9, w:28.7, h:37.6, info:'Look up a public Solana wallet address. No wallet connection needed.', tour:'The Records Terminal reads public addresses only. It will never ask you to connect, sign or share a seed phrase.' },
  { id:'manual', key:'manual', name:'Field Manual', x:6.5, y:49.9, w:28.7, h:37.6, info:'Straight answers about the token, the rewards and staying safe.', tour:'Last stop, the Field Manual. If a question is not settled yet, the manual says so.' }
];
const ASSETS = [
  { id:'gold', name:'Gold', line:'The oldest reserve there is. Dense, scarce, and trusted long before anyone built a bunker.', why:'Gold does not depend on any one company or government to exist. People have used it to store value for thousands of years.', risk:'Its price moves, and it can fall for years at a time.', focus:[-.29,.04] },
  { id:'usdt', name:'USDT', line:'A dollar-pegged stablecoin that moves on-chain. The part of the basket you can spend without a smelter.', why:'USDT aims to track the US dollar and settles on Solana, so it is the basket’s most direct asset to move or use.', risk:'It relies on its issuer, Tether, and on the peg holding.', focus:[0,.04] },
  { id:'silver', name:'Silver', line:'Money and raw material at once. Industry uses it up; stackers put it away.', why:'Silver is both a precious metal and an industrial one, so its price answers to different forces than gold.', risk:'It usually swings more sharply than gold, in both directions.', focus:[.29,.04] }
];
const FAQ = [
  ['What is $BUNKER?', 'A Solana reward token with a survival theme. The concept is a reward basket made of three assets: gold, silver and USDT.'],
  ['When does it launch?', 'Pending. The date will be posted on the Launch Desk once it is confirmed.'],
  ['What is the contract address?', 'Pending. Only trust the address shown on the Launch Desk. Anyone offering you a $BUNKER address before it appears there is not to be believed.'],
  ['How are rewards split between the three assets?', 'Pending. No percentages, amounts or schedule have been confirmed, so none are shown.'],
  ['Will I receive physical gold and silver?', 'Pending. How the metal rewards are delivered, whether as tokenised metal or in another form, has not been confirmed.'],
  ['Are rewards guaranteed?', 'No. Nothing on this site promises a reward, a yield or a profit. Token prices and reward assets can fall, and you could lose everything you put in.'],
  ['How does the rewards checker work?', 'It checks that your address is a valid Solana public key. Once the token is live it can also read that wallet’s $BUNKER balance from the public ledger. Reward records will follow when distributions are set up.'],
  ['Is it safe to enter my wallet address?', 'A public address is safe to look up, although anyone who has it can see that wallet’s history. Never type a seed phrase or private key into any website. We will never ask for one.']
];
/* The walk: pre-rendered camera moves between rooms, scrubbed by scroll.
   n = frames, cut = where the next room starts (the closed door both shots share), fx = horizontal framing over the move. */
const ease = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
const TRAVEL = window.FRAMES.map((f, i) => ({ ...f, fx: [p => .5 + .155 * ease(f.cut + .06, 1, p), p => .655 - .155 * ease(.32, .67, p)][i] || (() => .5) }));

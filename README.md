# $BUNKER | The Reward Vault

A static site with no build step. Serve the folder, or push to `main` and Vercel deploys it.

    python3 -m http.server 8000

## When token details are confirmed

Edit `config.js` only. `x` (X profile) and `mint` (contract address) also fill the bar at the top of every page. Any value left as `null` shows as **Pending** across the site. Setting `mint` turns on the
Copy button, the Solana Explorer link and the balance lookup in the Records Terminal.

The balance lookup runs in `api/holdings.js`, so no RPC key ever reaches the browser. It uses the `SOLANA_RPC_URL`
environment variable in Vercel if set, and otherwise the rate-limited public Solana endpoint.

## How it is made

- `assets/` holds path-traced renders (Blender Cycles). Each room is a still, a depth map and a separate alarm-light pass.
- `assets/film/` holds one short H.264 clip per walk between two rooms (`m` = portrait phones). Each starts and ends on the room pictures.
- `js/stage.js` shows the room picture, plays the clip to the next room, and cross-fades if a clip cannot play.
- `js/app.js` runs navigation, scroll-to-next-room, the vault replay, floor plan, turntables, terminal and guided tour.
- `js/rooms.js` holds the copy, including the FAQ. `js/sound.js` synthesises all audio.
- `studio/` holds the scene source for re-rendering. It is not deployed.
- `brand/` holds the X logo and banner (source: `studio/brand.py`). It is not deployed.

## Sound, buying guide and pass
- `studio/sound.py` makes every file in `assets/snd` (all synthesised, no samples). Clip soundtracks `0`-`5` are timed to `assets/film/0`-`5`; if a clip changes, change its times there too.
- The buy button on the Launch Desk opens only when both `mint` and `buy` (an https link) are set in `config.js`.
- `js/pass.js` draws the bunker pass in the visitor's browser. Names are never sent to a server.

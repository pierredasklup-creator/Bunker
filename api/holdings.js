// GET /api/holdings?owner=<wallet>: reads that wallet's $BUNKER balance.
// Runs on the server so the RPC URL stays private. Set SOLANA_RPC_URL in Vercel to use your own provider.
const config = require('../config.js');

module.exports = async (req, res) => {
  const owner = String(req.query.owner || '');
  if (!config.mint) return res.status(409).json({ error: 'not_launched' });
  if (!/^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(owner)) return res.status(400).json({ error: 'bad_address' });
  try {
    const r = await fetch(process.env.SOLANA_RPC_URL || 'https://api.mainnet-beta.solana.com', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(9000),
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'getTokenAccountsByOwner', params: [owner, { mint: config.mint }, { encoding: 'jsonParsed' }] })
    });
    const j = await r.json();
    if (!r.ok || j.error) throw new Error('rpc');
    const amount = j.result.value.reduce((s, a) => s + Number(a.account.data.parsed.info.tokenAmount.uiAmountString), 0);
    res.setHeader('Cache-Control', 's-maxage=20');
    res.status(200).json({ amount });
  } catch { res.status(502).json({ error: 'rpc_unavailable' }); }
};

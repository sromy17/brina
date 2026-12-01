# BRINA Screen — Markets v3 Spec (Dense redesign)

Prepared Nov 7, 2026 from Shravan's Nov 6 brief. Status: holdings lineup
complete, awaiting his go to build. Album-art v2.8 fix ships separately and
is still unverified in-room.

## His brief (Nov 6, 2026)
- Dense becomes a finance-first dashboard: "Lot of finances tho that's the
  main thing… More graphs. More tech bro finance."
- Left: every holding with price, day %, and its own mini chart.
- Center: one hero candlestick chart per holding, rotating ~20s.
  (TradingView widgets are web embeds a Roku cannot run — the Mac draws
  the candles itself from Yahoo price data and serves PNGs.)
- Right top: ONE tech/AI story at a time, shuffling ~15s, each story its
  own card — filtered to work talking points: new models, Nvidia/Jensen
  Huang, OpenAI/Anthropic moves, chip news. Job-post listings are the
  anti-example to filter out.
- Right middle: a real calendar day timeline — events as blocks showing
  start→end duration.
- Right bottom: compact weather strip. Sports lives ONLY in the bottom
  scrolling ticker now.
- Headers white with a small accent tick (the all-blue lettering in 2.7
  shouted). Accent color still flips against the wallpaper scene.
- Background dimmed on this mode too.

## Holdings lineup (complete — no tickers missing)
Taxable (Fidelity individual TOD):
- QQQM — $1,050/mo of the $1,500 auto-invest (70%)
- VXUS — $450/mo (30%)
- ARTY — shares still held, dropped from new buys Nov 1; still a holding,
  still gets a row + chart

Roth IRA (per Shravan, Nov 3, 2026 — already on file):
- FZROX (Fidelity ZERO Total Market) ~70%
- FZILX (Fidelity ZERO International) ~30%

Benchmark:
- SPY — tagged as benchmark (also the Quant Lab paper-trading instrument)

## Technical caveat settled in this spec
FZROX and FZILX are mutual funds, not ETFs: they price once a day at NAV,
so there are no intraday candles for them — open/high/low/close are the
same NAV print. Design rule:
- ETFs (QQQM, VXUS, ARTY, SPY): hero rotation uses real candlesticks.
- Roth pair (FZROX, FZILX): hero rotation uses a daily NAV line/area
  chart, labelled "NAV · daily" so it never pretends to be a candle chart.
- Left-column mini charts follow the same rule per row.

## Open items before build
1. Shravan's go (the only blocker left).
2. Album art: v2.8 verification is a separate in-room test (Music mode,
   song playing) — do not claim Markets is verified from this spec.

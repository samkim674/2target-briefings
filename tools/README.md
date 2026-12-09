# 2Target Daily Briefing — build kit

Builds the 6-page antique-style briefing (Korean + English) and the files the
Telegram bot sends. Everything here is public; never put tokens or chat IDs here.

## Files
- `build_deck.js` — builds the PPTX from a data module. `DATA=<path/to/data.js> OUT="<name_{L}>.pptx" node tools/build_deck.js ko|en` (`{L}` becomes KR/EN).
- `chart.py` — 5-minute BTC candlestick chart with zones and signal arrows. `python3 tools/chart.py ko|en a <bars.csv> <cfg.json>`.
- `apply_theme.js`, `logo.png` — theme helper and 2Target logo used by `build_deck.js`.
- `example/` — the Dec 9, 2026 briefing: `data.js` (all slide text, both languages), `cfg.json` (chart zones/signals), `btc5m.csv` (bars).

## Data formats
- `btc5m.csv`: one line, records separated by `;`, each `unix_seconds,open,high,low,close` (5-minute bars from 00:00 KST).
- `cfg.json`: `{"out_dir": "<folder>", "zones": [[low, high, "#2563EB" (lower) or "#DC2626" (upper), alpha, "label"], ...], "sigs": [[unix_seconds, "BUY"|"SELL", "A"|"B"], ...]}`. Charts are written to `<out_dir>/chart_ko.png` and `chart_en.png`.
- `data.js`: copy `example/data.js` and replace every value (keep the structure and keys; `chart` must point at the chart PNGs; keep the `disc` disclaimer text exactly).

## Daily output
Put each day's files in `briefings/YYYY-MM-DD/`:
`2Target_Daily_KR_YYYY-MM-DD.pptx`, `..._EN_...pptx`, the matching `.pdf` (LibreOffice `--convert-to pdf`) and `_pptx.zip`.
Telegram bots can only send PDF/ZIP/GIF from a URL, so send the PDF and the ZIP using
`https://raw.githubusercontent.com/samkim674/2target-briefings/main/briefings/YYYY-MM-DD/<file>`.

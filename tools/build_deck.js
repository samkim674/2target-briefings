const pptxgen = require("pptxgenjs");
const { applyTheme } = require(require("path").join(__dirname, "apply_theme.js"));
const K = process.argv[2] === "ko";
const { L } = require(require("path").resolve(process.env.DATA))(K);

const HF = K ? "Batang" : "Bookman Old Style";   // classic serif headings
const BF = K ? "Malgun Gothic" : "Calibri";       // clean body
const PAPER = "F4ECD8", INK = "2B2118", BROWN = "6B4F3A", GOLD = "A8862F", RULE = "C9B48A", SOFT = "EADFC4";
const UP = "9E2B25", DN = "2F4A6D", GRN = "4E6B3A";
const THEME = { name: "2Target Antique", headFontFace: HF, bodyFontFace: BF,
  colors: { dk1: INK, lt1: PAPER, dk2: BROWN, lt2: SOFT, accent1: GOLD, accent2: UP, accent3: DN, accent4: GRN, accent5: RULE, accent6: "8A6A1F", hlink: DN, folHlink: BROWN } };

const sh = () => ({ type: "outer", color: "000000", blur: 1.5, offset: 1.2, angle: 45, opacity: 0.28 });
const shs = () => ({ type: "outer", color: "000000", blur: 1, offset: 0.8, angle: 45, opacity: 0.18 });

const X = {
  eyebrow: ["I · OVERVIEW", "II · MARKET", "III · FOCUS", "IV · WATCHLIST", "V · 9GMS", "VI · SUMMARY"],
  footer: "2TARGET GLOBAL  ·  DAILY CRYPTO BRIEFING",
  outro: "Read the structure. Trade with a plan.",
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: HF, bodyFontFace: BF };
pres.title = "2Target Daily Crypto Briefing";
const W = 13.333, H = 7.5, M = 0.75, CW = W - 2 * M;
const LOGO_W = 1.55, LOGO_H = LOGO_W * 152 / 640;

pres.defineSlideMaster({
  title: "ANTIQUE", background: { color: PAPER },
  objects: [
    { rect: { x: 0.25, y: 0.25, w: W - 0.5, h: H - 0.5, fill: { type: "none" }, line: { color: GOLD, width: 1.5 } } },
    { rect: { x: 0.33, y: 0.33, w: W - 0.66, h: H - 0.66, fill: { type: "none" }, line: { color: GOLD, width: 0.5 } } },
    { image: { path: require("path").join(__dirname, "logo.png"), x: W - M - LOGO_W, y: 0.52, w: LOGO_W, h: LOGO_H } },
    { text: { text: X.footer, options: { x: M, y: 6.92, w: 6, h: 0.2, fontFace: HF, fontSize: 8, color: BROWN, charSpacing: 2, margin: 0 } } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.78, w: 9.2, h: 0.62, fontFace: HF, fontSize: 28, bold: true, color: INK, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
});
const t = (s, txt, o) => s.addText(txt, Object.assign({ margin: 0, isTextBox: true, fontFace: BF }, o));
const rule = (s, x, y, w, c = RULE, wt = 0.75) => s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color: c, width: wt } });
const vrule = (s, x, y, h) => s.addShape(pres.shapes.LINE, { x, y, w: 0, h, line: { color: RULE, width: 0.75 } });
const head = (s, x, y, w, txt) => { t(s, "◆  " + txt, { x, y, w, h: 0.34, fontFace: HF, fontSize: 14, bold: true, color: INK, valign: "middle", shadow: shs() }); rule(s, x, y + 0.4, w, GOLD, 1); };

function page(i) {
  const s = pres.addSlide({ masterName: "ANTIQUE" });
  t(s, `${X.eyebrow[i]}   —   ${L.date}`, { x: M, y: 0.52, w: 9, h: 0.24, fontFace: HF, fontSize: 9.5, color: GOLD, bold: true, charSpacing: 1 });
  s.addText([{ text: L.pages[i], options: { shadow: sh() } }], { placeholder: "title" });
  rule(s, M, 1.5, CW, GOLD, 1.25);
  rule(s, M, 1.55, CW, GOLD, 0.5);
  t(s, `— ${String(i + 1)} —`, { x: W - M - 1, y: 6.92, w: 1, h: 0.2, fontFace: HF, fontSize: 9, color: BROWN, align: "right" });
  t(s, [{ text: L.disc[0] + "   ", options: { bold: true, color: BROWN } }, { text: L.disc[1] + " " + L.disc[2], options: { color: "7A6650" } }],
    { x: M, y: 6.27, w: CW, h: 0.58, fontSize: 7, valign: "top", lineSpacingMultiple: 0.95 });
  rule(s, M, 6.2, CW, RULE, 0.5);
  return s;
}
const TOP = 1.8, BOT = 6.05;

// 1 ─ Overview + news
{ const s = page(0); const lw = 4.9, rx = M + lw + 0.45, rw = CW - lw - 0.45;
  t(s, [{ text: L.coin + "   ", options: { fontFace: HF, fontSize: 18, bold: true, color: INK } }, { text: L.tick, options: { fontSize: 9.5, color: BROWN } }], { x: M, y: TOP, w: lw, h: 0.38, valign: "middle" });
  t(s, [{ text: (L.price || "47,824.8"), options: { shadow: sh() } }], { x: M, y: TOP + 0.45, w: 3.2, h: 0.75, fontFace: HF, fontSize: 38, bold: true, color: UP, valign: "middle" });
  t(s, [{ text: L.chg, options: { bold: true, color: UP, fontSize: 13 } }, { text: "\n" + L.chgNote, options: { color: BROWN, fontSize: 9 } }], { x: M + 3.2, y: TOP + 0.55, w: lw - 3.2, h: 0.55, align: "right", valign: "middle" });
  head(s, M, TOP + 1.35, lw, L.infoH);
  L.info.forEach(([k, v], i) => {
    const y = TOP + 1.85 + i * 0.29;
    t(s, k, { x: M, y, w: 2.3, h: 0.29, fontSize: 11, color: BROWN, valign: "middle" });
    t(s, v, { x: M + 2.3, y, w: lw - 2.3, h: 0.29, fontSize: 11.5, bold: true, color: INK, align: "right", valign: "middle" });
  });
  vrule(s, M + lw + 0.22, TOP, BOT - TOP);
  head(s, rx, TOP, rw, L.newsH);
  let y = TOP + 0.55;
  t(s, L.tabs[0].toUpperCase(), { x: rx, y, w: 2, h: 0.24, fontFace: HF, fontSize: 9.5, bold: true, color: GOLD, charSpacing: 1 }); y += 0.3;
  const item = ([h, src]) => { t(s, h, { x: rx, y, w: rw - 1.9, h: 0.38, fontSize: 12.5, color: INK, valign: "middle" }); t(s, src + " · " + (L.srcDate || "26.12.08"), { x: rx + rw - 1.85, y, w: 1.85, h: 0.38, fontSize: 9, italic: true, color: BROWN, align: "right", valign: "middle" }); rule(s, rx, y + 0.44, rw, SOFT, 0.75); y += 0.52; };
  L.news.forEach(item);
  y += 0.12;
  t(s, L.tabs[1].toUpperCase(), { x: rx, y, w: 2, h: 0.24, fontFace: HF, fontSize: 9.5, bold: true, color: GOLD, charSpacing: 1 }); y += 0.3;
  L.notices.forEach(item);
}

// 2 ─ Market
{ const s = page(1);
  const n = 4, bw = CW / n;
  L.mStats.forEach(([k, v, c, col], i) => {
    const x = M + i * bw;
    if (i) vrule(s, x, TOP + 0.05, 1.25);
    t(s, k, { x: x + 0.2, y: TOP, w: bw - 0.4, h: 0.28, fontSize: 11, color: BROWN, align: "center" });
    t(s, [{ text: v, options: { shadow: sh() } }], { x: x + 0.2, y: TOP + 0.3, w: bw - 0.4, h: 0.62, fontFace: HF, fontSize: 30, bold: true, color: i === 2 ? UP : INK, align: "center", valign: "middle" });
    const cc = col === "D93A2B" ? UP : col === "1A6FE0" ? DN : BROWN;
    t(s, c, { x: x + 0.2, y: TOP + 0.95, w: bw - 0.4, h: 0.26, fontSize: 11, bold: true, color: cc, align: "center" });
  });
  rule(s, M, TOP + 1.45, CW, RULE);
  const y2 = TOP + 1.7, lw = 6.9, rx = M + lw + 0.45, rw = CW - lw - 0.45;
  head(s, M, y2, lw, L.mSumH);
  t(s, L.mSum.map((x, i) => ({ text: x, options: { bullet: { code: "25C6" }, breakLine: i < L.mSum.length - 1, paraSpaceAfter: 6 } })), { x: M, y: y2 + 0.55, w: lw, h: BOT - y2 - 0.6, fontSize: 12.5, color: INK, valign: "top" });
  vrule(s, M + lw + 0.22, y2, BOT - y2);
  head(s, rx, y2, rw, L.evH);
  L.ev.forEach(([d, e], i) => {
    const y = y2 + 0.6 + i * 0.52;
    t(s, d, { x: rx, y, w: 1.35, h: 0.42, fontFace: HF, fontSize: 11, bold: true, color: GOLD, valign: "middle" });
    t(s, e, { x: rx + 1.4, y, w: rw - 1.4, h: 0.42, fontSize: 12, color: INK, valign: "middle" });
  });
}

// 3 ─ Focus
{ const s = page(2); const lw = 7.5, rx = M + lw + 0.45, rw = CW - lw - 0.45;
  t(s, [{ text: L.fSub, options: { shadow: shs() } }], { x: M, y: TOP, w: lw, h: 0.42, fontFace: HF, fontSize: 18, bold: true, color: INK, valign: "middle" });
  L.fLv.forEach(([p, k, d, col], i) => {
    const y = TOP + 0.6 + i * 0.68, c = col === "D93A2B" ? UP : col === "1A6FE0" ? DN : BROWN;
    t(s, [{ text: p, options: { shadow: shs() } }], { x: M, y, w: 1.6, h: 0.55, fontFace: HF, fontSize: 18, bold: true, color: c, valign: "middle" });
    t(s, k, { x: M + 1.75, y, w: 2.9, h: 0.55, fontSize: 12.5, bold: true, color: INK, valign: "middle" });
    t(s, d, { x: M + 4.7, y, w: lw - 4.7, h: 0.55, fontSize: 11, italic: true, color: BROWN, valign: "middle" });
    rule(s, M, y + 0.61, lw, SOFT);
  });
  vrule(s, M + lw + 0.22, TOP, BOT - TOP);
  head(s, rx, TOP, rw, L.fH);
  t(s, L.fNote, { x: rx, y: TOP + 0.6, w: rw, h: 1.8, fontSize: 13, color: INK, valign: "top", lineSpacingMultiple: 1.2 });
  t(s, K ? "현재가" : "Last", { x: rx, y: BOT - 1.0, w: rw, h: 0.28, fontSize: 10.5, color: BROWN });
  t(s, [{ text: (L.price || "47,824.8"), options: { shadow: sh() } }], { x: rx, y: BOT - 0.72, w: rw, h: 0.65, fontFace: HF, fontSize: 32, bold: true, color: UP, valign: "middle" });
}

// 4 ─ Watchlist
{ const s = page(3); const lw = 5.3, rx = M + lw + 0.45, rw = CW - lw - 0.45;
  head(s, M, TOP, lw, L.wH);
  const wl = L.wl || [["BTC", "47,832.0", 0.92], ["ETH", "1,451.16", 0.61], ["SOL", "60.24", 1.91], ["XRP", "0.7958", 1.12], ["ADA", "0.1301", 0.77], ["DOGE", "0.04926", 1.48], ["LTC", "35.96", 2.65], ["BNB", "450.59", 0.06]];
  wl.forEach(([sy, p, c], i) => {
    const y = TOP + 0.55 + i * 0.36, col = c > 0 ? UP : c < 0 ? DN : BROWN;
    t(s, sy, { x: M, y, w: 1.4, h: 0.36, fontFace: HF, fontSize: 12.5, bold: true, color: INK, valign: "middle" });
    t(s, p, { x: M + 1.4, y, w: 2.0, h: 0.36, fontSize: 12.5, color: INK, align: "right", valign: "middle" });
    t(s, c == null ? "—" : (c > 0 ? "▲ " : c < 0 ? "▼ " : "– ") + Math.abs(c).toFixed(2) + "%", { x: M + 3.5, y, w: lw - 3.5, h: 0.36, fontSize: 12.5, bold: true, color: col, align: "right", valign: "middle" });
    rule(s, M, y + 0.36, lw, SOFT);
  });
  t(s, L.wNote, { x: M, y: TOP + 3.55, w: lw, h: 0.6, fontSize: 10.5, italic: true, color: BROWN, valign: "top" });
  vrule(s, M + lw + 0.22, TOP, BOT - TOP);
  head(s, rx, TOP, rw, L.zH);
  L.zones.forEach(([k, r, c], i) => {
    const y = TOP + 0.6 + i * 0.55, col = c === "D93A2B" ? UP : DN;
    t(s, k, { x: rx, y, w: 3.8, h: 0.46, fontSize: 12, color: INK, valign: "middle" });
    t(s, [{ text: r, options: { shadow: shs() } }], { x: rx + 3.8, y, w: rw - 3.8, h: 0.46, fontFace: HF, fontSize: 15, bold: true, color: col, align: "right", valign: "middle" });
    rule(s, rx, y + 0.5, rw, SOFT);
  });
  t(s, L.zNote, { x: rx, y: TOP + 2.95, w: rw, h: 1.1, fontSize: 12.5, color: INK, valign: "top", lineSpacingMultiple: 1.15 });
}

// 5 ─ 9GMS
{ const s = page(4); const lw = 6.6, rx = M + lw + 0.45, rw = CW - lw - 0.45;
  const ih = BOT - TOP, iw = Math.min(lw, ih * 6.4 / 4.2);
  s.addImage({ path: L.chart, x: M, y: TOP, w: iw, h: iw * 4.2 / 6.4 });
  vrule(s, M + lw + 0.22, TOP, BOT - TOP);
  head(s, rx, TOP, rw, L.sH);
  const cx = [0, 0.75, 1.9, 3.05], cw = [0.75, 1.15, 1.15, rw - 3.05];
  L.sCols.forEach((h, j) => t(s, h, { x: rx + cx[j], y: TOP + 0.55, w: cw[j], h: 0.26, fontFace: HF, fontSize: 9.5, bold: true, color: GOLD }));
  L.sigs.forEach(([tm, sd, p, a], i) => {
    const y = TOP + 0.85 + i * 0.46, buy = /BUY|매수/.test(sd);
    t(s, tm, { x: rx + cx[0], y, w: cw[0], h: 0.42, fontSize: 12, color: INK, valign: "middle" });
    t(s, (buy ? "▲ " : "▼ ") + sd, { x: rx + cx[1], y, w: cw[1], h: 0.42, fontSize: 12, bold: true, color: buy ? UP : DN, valign: "middle" });
    t(s, p, { x: rx + cx[2], y, w: cw[2], h: 0.42, fontFace: HF, fontSize: 12.5, bold: true, color: INK, valign: "middle" });
    t(s, a, { x: rx + cx[3], y, w: cw[3], h: 0.42, fontSize: 10, italic: true, color: BROWN, valign: "middle" });
    rule(s, rx, y + 0.44, rw, SOFT);
  });
  t(s, L.bNote, { x: rx, y: TOP + 0.95 + L.sigs.length * 0.46 + 0.15, w: rw, h: 1.2, fontSize: 11, italic: true, color: BROWN, valign: "top", lineSpacingMultiple: 1.1 });
}

// 6 ─ Summary
{ const s = page(5);
  t(s, L.oneH, { x: M, y: TOP, w: CW, h: 0.26, fontFace: HF, fontSize: 10, bold: true, color: GOLD, align: "center", charSpacing: 1 });
  t(s, [{ text: "“ " + L.one + " ”", options: { shadow: sh() } }], { x: M, y: TOP + 0.28, w: CW, h: 0.6, fontFace: HF, fontSize: 21, bold: true, color: INK, align: "center", valign: "middle" });
  rule(s, W / 2 - 1.5, TOP + 1.0, 3.0, GOLD, 1);
  const y2 = TOP + 1.2, lw = 7.3, rx = M + lw + 0.45, rw = CW - lw - 0.45;
  L.sum.forEach(([k, v], i) => {
    const y = y2 + i * 0.53;
    t(s, k, { x: M, y, w: 1.3, h: 0.48, fontFace: HF, fontSize: 12.5, bold: true, color: [GOLD, UP, GRN, DN, "8A6A1F"][i], valign: "middle" });
    t(s, v, { x: M + 1.35, y, w: lw - 1.35, h: 0.48, fontSize: 11.5, color: INK, valign: "middle" });
    rule(s, M, y + 0.5, lw, SOFT);
  });
  vrule(s, M + lw + 0.22, y2, BOT - y2);
  head(s, rx, y2, rw, L.chkH);
  L.chk.forEach((c, i) => {
    const y = y2 + 0.55 + i * 0.5;
    t(s, ["I", "II", "III"][i] + ".", { x: rx, y, w: 0.45, h: 0.42, fontFace: HF, fontSize: 12, bold: true, color: GOLD, valign: "middle" });
    t(s, c, { x: rx + 0.5, y, w: rw - 0.5, h: 0.42, fontSize: 11.5, color: INK, valign: "middle" });
  });
  t(s, [{ text: X.outro, options: { shadow: shs() } }], { x: rx, y: BOT - 0.62, w: rw, h: 0.3, fontFace: HF, fontSize: 12.5, italic: true, bold: true, color: BROWN });
  t(s, L.close, { x: rx, y: BOT - 0.3, w: rw, h: 0.26, fontSize: 10.5, color: BROWN });
}

(async () => {
  const out = process.env.OUT ? process.env.OUT.replace("{L}", K ? "KR" : "EN") : (K ? "2Target_Daily_Antique_KR_2026-12-08.pptx" : "2Target_Daily_Antique_EN_2026-12-08.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log(out);
})();

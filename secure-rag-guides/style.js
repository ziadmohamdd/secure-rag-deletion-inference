// The shared design of the guides and the course report: cover, headings, tables, notes and figures.
const fs = require("fs"), path = require("path"), D = require("docx");
const W = 9026, A = path.join(__dirname, "assets"), PAGES = path.join(A, "contents_pages.json");
const C = { night: "0B2A2E", teal: "17777A", rust: "B63C1A", mint: "A9E5D2", mist: "EDF4F2", line: "C9DAD7", ink: "0F2B2E", soft: "4D696B" };
const none = { style: D.BorderStyle.NONE, size: 0, color: "FFFFFF" }, thin = { style: D.BorderStyle.SINGLE, size: 4, color: C.line };
const bare = { top: none, bottom: none, left: none, right: none, insideVertical: none, insideHorizontal: none };
const HEAD = "Georgia", BODY = "Calibri", MM = 1440 / 25.4;
const COVER = { full: 128, band: 84, slim: 66 };
const png = (f, w, h, alt, extra) => new D.ImageRun({ type: "png", data: fs.readFileSync(path.join(A, f)), transformation: { width: w, height: h }, altText: { title: alt, description: alt, name: f }, ...extra });
const fill = c => ({ type: D.ShadingType.CLEAR, fill: c, color: "auto" });

function styled() {
  const size = 22;
  const run = (t, o = {}) => t.split("**").map((x, i) => new D.TextRun({ text: x, bold: i % 2 === 1 || o.bold, italics: o.italics, size: o.size, color: o.color, font: o.font }));
  const item = (t, reference, o = {}) => new D.Paragraph({ children: run(t), numbering: { reference, level: 0 }, spacing: { after: 70, line: 264 }, keepLines: true, ...o });
  const box = (kids, w, o = {}) => new D.TableCell({ width: { size: w, type: D.WidthType.DXA }, shading: o.fill && fill(o.fill), margins: { top: o.pad ?? 130, bottom: o.pad ?? 130, left: o.side ?? 200, right: o.side ?? 200 }, borders: { ...bare, ...o.borders }, verticalAlign: o.v, children: kids });
  const table = (rows, ws, o = {}) => new D.Table({ width: { size: W, type: D.WidthType.DXA }, columnWidths: ws, borders: bare, layout: D.TableLayoutType.FIXED, rows, ...o });
  const k = {
    small: size - 3,
    p: (t, o = {}) => new D.Paragraph({ children: run(t, o), spacing: { after: o.after ?? 130, line: 271 }, alignment: o.center ? D.AlignmentType.CENTER : D.AlignmentType.LEFT, keepNext: o.keepNext, indent: o.indent }),
    h: (t, more = [], tabStops) => {
      const m = t.match(/^(\d+)\.\s+(.*)$/), id = "s_" + t.toLowerCase().replace(/[^a-z0-9]+/g, "_").slice(0, 34);
      const p = new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, tabStops, children: [new D.Bookmark({ id, children: m ? [new D.TextRun({ text: m[1] + ".", color: C.rust }), new D.TextRun(" " + m[2])] : [new D.TextRun(t)] }), ...more] });
      return Object.assign(p, { headingText: t, headingId: id });
    },
    h2: t => new D.Paragraph({ heading: D.HeadingLevel.HEADING_2, children: [new D.TextRun(t)] }),
    q: t => new D.Paragraph({ children: run(t, { bold: true, color: C.teal, size: 23 }), keepNext: true, spacing: { before: 60, after: 40 } }),
    b: ts => ts.map(t => item(t, "b")),
    n: (ts, ref) => ts.map((t, i) => item(t, ref, { keepNext: i < ts.length - 1 })),
    cap: t => new D.Paragraph({ children: run(t, { size: size - 3, color: C.soft }), spacing: { before: 70, after: 220 } }),
    tcap: t => new D.Paragraph({ children: run(t, { size: size - 3, color: C.soft }), spacing: { before: 140, after: 90 }, keepNext: true }),
    img: (f, w, h, alt) => new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { before: 100, after: 180 }, children: [png(f, w, h, alt)] }),
    fig: (f, w, h, alt) => {
      const d = fs.readFileSync(path.join(A, f)), pw = d.readUInt32BE(16), ph = d.readUInt32BE(20);
      return new D.Paragraph({ keepNext: true, alignment: D.AlignmentType.CENTER, spacing: { before: 120 }, children: [png(f, 575, Math.round(575 * ph / pw), alt)] });
    },
    t: (rows, widths) => {
      const sum = widths.reduce((a, b) => a + b), ws = widths.map(w => Math.round(W * w / sum)); ws[0] += W - ws.reduce((a, b) => a + b);
      const whole = rows.length <= 8;         // short tables stay on one page, long ones may continue with the header repeated
      return table(rows.map((r, i) => new D.TableRow({ tableHeader: i === 0, cantSplit: true, children: r.map((c, j) => box(
        [new D.Paragraph({ keepNext: i < rows.length - 1 && (whole || i < 2 || i === rows.length - 2), children: run(String(c), { bold: i === 0 || (j === 0 && r.length > 2), size: size - 2, color: i ? undefined : "FFFFFF" }) })],
        ws[j], { pad: 65, side: 110, fill: i ? (i % 2 ? undefined : C.mist) : C.teal, borders: { bottom: thin }, v: D.VerticalAlignTable.CENTER })) })), ws);
    },
    gap: () => new D.Paragraph({ children: [], spacing: { after: 0, line: 200, lineRule: D.LineRuleType.EXACT } }),
    note: t => [table([new D.TableRow({ cantSplit: true, children: [box([new D.Paragraph({ children: run(t, { size: 23 }), spacing: { line: 280 } })], W, { fill: C.mist, pad: 170, side: 240 })] })], [W]), k.gap()],
    stats: rows => {
      const w = Math.floor(W / rows.length), ws = rows.map((_, i) => i ? w : W - w * (rows.length - 1));
      return [table([new D.TableRow({ cantSplit: true, children: rows.map(([n, t], i) => box([
        new D.Paragraph({ children: [new D.TextRun({ text: n, font: HEAD, bold: true, size: 36, color: C.teal })], spacing: { after: 30 } }),
        new D.Paragraph({ children: run(t, { size: 19, color: C.soft }) })], ws[i], { side: 90, pad: 80, borders: { top: { style: D.BorderStyle.SINGLE, size: 12, color: C.teal } } })) })], ws), k.gap()];
    },
    break: () => new D.Paragraph({ children: [new D.PageBreak()], spacing: { after: 0 } }),
    contents: () => ({ contents: true }),
    cover: (kind, title, sub, when) => {
      const mm = COVER[kind], px = 96 / 25.4;
      const image = png(`cover_${kind}.png`, 210 * px, mm * px, "Dark cover on which the words \u201chand over the login page before April\u201d break into dust", { floating: { behindDocument: true, allowOverlap: true, horizontalPosition: { relative: D.HorizontalPositionRelativeFrom.PAGE, offset: 0 }, verticalPosition: { relative: D.VerticalPositionRelativeFrom.PAGE, offset: 0 } } });
      const big = { full: 54, band: 46, slim: 46 }[kind];
      return [new D.Paragraph({ children: [image], spacing: { after: 0, line: 20, lineRule: D.LineRuleType.EXACT } }),
        table([new D.TableRow({ height: { value: Math.round((mm - 25.4 + 7) * MM), rule: D.HeightRule.EXACT }, children: [box([
          new D.Paragraph({ heading: D.HeadingLevel.TITLE, children: [new D.TextRun({ text: title, size: big })] }),
          typeof sub === "string" ? new D.Paragraph({ children: [new D.TextRun({ text: sub, color: "FFFFFF", size: kind === "full" ? 26 : 25 })], spacing: { after: 60 } }) : sub,
          new D.Paragraph({ children: [new D.TextRun({ text: when, color: C.mint, size: 21 })] })], W, { pad: 0, side: 0 })] })], [W])];
    },
  };
  const toc = (kids, file) => {
    const hs = kids.filter(x => x.headingText), pages = (fs.existsSync(PAGES) ? JSON.parse(fs.readFileSync(PAGES, "utf8")) : {})[file] || {}, half = Math.ceil(hs.length / 2), w = W / 2;
    const line = x => new D.Paragraph({ tabStops: [{ type: D.TabStopType.RIGHT, position: w - 180 }], spacing: { after: 70 }, children: [new D.InternalHyperlink({ anchor: x.headingId, children: [new D.TextRun({ text: x.headingText, size: 20 }), new D.TextRun({ text: "\t" + (pages[x.headingText] ?? ""), size: 21, color: C.soft })] })] });
    return [new D.Paragraph({ children: [new D.TextRun({ text: "Contents", font: HEAD, bold: true, size: 28, color: C.teal })], spacing: { before: 160, after: 120 } }),
      table([new D.TableRow({ children: [hs.slice(0, half), hs.slice(half)].map((g, i) => box(g.map(line), w, { pad: 0, side: i ? 165 : 0 })) })], [w, w])];
  };
  k.save = (file, title, list, dir) => {
    const head = (s, b, a, color) => ({ run: { font: HEAD, size: s, bold: true, color }, paragraph: { spacing: { before: b, after: a }, keepNext: true } });
    const num = (reference, format, text) => ({ reference, levels: [{ level: 0, format, text, alignment: D.AlignmentType.LEFT, style: { run: { color: C.rust, bold: true }, paragraph: { indent: { left: 460, hanging: 320 } } } }] });
    let kids = list.flat(); kids = kids.flatMap(x => x.contents ? toc(kids, file) : [x]);
    const doc = new D.Document({ creator: "Data Security project", lastModifiedBy: "Data Security project", title, numbering: { config: [num("b", D.LevelFormat.BULLET, "\u2022"), ...["n1", "n2", "n3", "n4", "n5"].map(r => num(r, D.LevelFormat.DECIMAL, "%1."))] },
      styles: { default: { document: { run: { font: BODY, size, color: C.ink } }, title: head(48, 0, 120, "FFFFFF"), heading1: head(31, 340, 130, C.teal), heading2: head(24, 220, 90, C.ink) } },
      sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1300, left: 1440, right: 1440 } } },
        footers: { default: new D.Footer({ children: [new D.Paragraph({ border: { top: { ...thin, space: 6 } }, tabStops: [{ type: D.TabStopType.RIGHT, position: W }], children: [new D.TextRun({ text: title, size: 18, color: C.soft }), new D.TextRun({ children: ["\t", D.PageNumber.CURRENT], size: 18, color: C.soft })] })] }) }, children: kids }] });
    return D.Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(dir, file), b); console.log(file); });
  };
  return k;
}
module.exports = { styled, C };

/* US-style invoice + scope PDF for the sales desk's "Make invoice" (Manav, 17 Dec 2026: "generating invoice their way").
   Page 1: INVOICE, number, date, Due on receipt, Bill to, one line item, total in USD, how to pay (card link, US bank
   transfer, international wire in USD: whichever the company has set up). Page 2: the scope of work and terms.
   Payment details come from the desk's private settings (idesk_paycfg), never from this public code. */
import { jsPDF } from "jspdf";

type J = Record<string, any>;
const NAVY: [number, number, number] = [19, 32, 61];
const GREY: [number, number, number] = [100, 116, 139];
const INK: [number, number, number] = [15, 23, 42];
const money = (n: number) => "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const nice = (iso: string) => new Date(iso + "T12:00:00Z").toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric", timeZone: "UTC" });

export function invoicePdf(inv: J, cfg: J): Buffer {
  const d = new jsPDF({ unit: "pt", format: "letter" });
  const W = 612, L = 54, R = W - 54;
  const from: J = cfg.from || {};
  const font = (sz: number, bold = false, c = INK) => { d.setFont("helvetica", bold ? "bold" : "normal"); d.setFontSize(sz); d.setTextColor(c[0], c[1], c[2]); };
  const foot = (n: number) => { d.setDrawColor(226, 232, 240); d.line(L, 752, R, 752); font(8, false, GREY); d.text(String(from.name || "Indi IT Solutions") + "  ·  " + inv.no, L, 766); d.text("Page " + n + " of 2", R, 766, { align: "right" }); };
  const wrap = (txt: string, x: number, y: number, w: number, lh: number) => { const lines = d.splitTextToSize(txt, w); d.text(lines, x, y); return y + lines.length * lh; };

  /* Page 1: the invoice */
  font(19, true, NAVY); d.text(String(from.name || "Indi IT Solutions"), L, 72);
  font(8.5, false, GREY); let fy = 88;
  for (const ln of [...(from.lines || []), [from.web, from.email].filter(Boolean).join("  ·  ")].filter(Boolean)) { d.text(String(ln), L, fy); fy += 12; }
  font(26, true, NAVY); d.text("INVOICE", R, 76, { align: "right" });
  const meta: [string, string][] = [["Invoice number", inv.no], ["Invoice date", nice(inv.date)], ["Due", inv.paidAt ? "Paid" : "On receipt"]];
  let my = 96; for (const [k, v] of meta) { font(9, false, GREY); d.text(k, R - 96, my, { align: "right" }); font(9, true); d.text(v, R, my, { align: "right" }); my += 14; }
  if (inv.paidAt) { font(14, true, [22, 163, 74]); const pt = "PAID " + nice(inv.paidAt); const pw = d.getTextWidth(pt) + 24; d.setDrawColor(22, 163, 74); d.setLineWidth(2.5); d.roundedRect(R - pw, my + 2, pw, 30, 4, 4); d.text(pt, R - pw / 2, my + 22, { align: "center" }); d.setLineWidth(1); }

  let y = 176;
  font(7.5, true, GREY); d.text("BILL TO", L, y); d.text("PROJECT", 330, y);
  font(10.5, true); d.text(String(inv.bill.business || ""), L, y + 16);
  font(10); let by = y + 30;
  for (const ln of [inv.bill.person, ...(String(inv.bill.address || "").split("\n")), inv.bill.email, inv.bill.site].filter((x: any) => x && String(x).trim())) { d.text(String(ln).trim(), L, by); by += 13; }
  font(10.5, true); d.text(String(inv.item.name), 330, y + 16);
  font(9.5, false, [51, 65, 85]); wrap("Work starts within one business day of payment and is live on your site in 3 to 5 days. Scope and terms on page 2.", 330, y + 30, 228, 12);

  y = Math.max(by, y + 80) + 18;
  font(7.5, true, GREY); d.text("DESCRIPTION", L, y); d.text("QTY", 470, y, { align: "right" }); d.text("AMOUNT", R, y, { align: "right" });
  d.setDrawColor(...NAVY); d.setLineWidth(1.5); d.line(L, y + 6, R, y + 6); d.setLineWidth(1);
  font(10.5, true); d.text(String(inv.item.name), L, y + 24); d.text("1", 470, y + 24, { align: "right" }); d.text(money(inv.amount), R, y + 24, { align: "right" });
  font(9, false, [71, 85, 105]); let iy = wrap(String(inv.item.detail || ""), L, y + 38, 370, 11.5);
  d.setDrawColor(226, 232, 240); d.line(L, iy + 4, R, iy + 4);
  y = iy + 24;
  font(10); d.text("Subtotal", 360, y); d.text(money(inv.amount), R, y, { align: "right" });
  d.setDrawColor(...NAVY); d.setLineWidth(1.5); d.line(350, y + 10, R, y + 10); d.setLineWidth(1);
  font(12.5, true); d.text(inv.paidAt ? "Total paid (USD)" : "Total due (USD)", 360, y + 28); d.text(money(inv.amount), R, y + 28, { align: "right" });
  font(8.5, false, GREY); d.text("One-time payment. No monthly fee, no automatic renewal.", R, y + 44, { align: "right" });

  y += 66;
  if (!inv.paidAt) {
    const opts: { title: string; rows: [string, string][]; link?: string }[] = [];
    if (cfg.card) opts.push({ title: "Pay by card (Visa, Mastercard, Amex), takes a minute", rows: [["Secure link", String(cfg.card)]], link: String(cfg.card) });
    if (cfg.ach) opts.push({ title: "Pay by bank transfer (ACH) from your US bank", rows: [["Account name", cfg.ach.name], ["Bank", cfg.ach.bank], ["Routing number", cfg.ach.routing], ["Account number", cfg.ach.account], ["Account type", cfg.ach.type || "Checking"]] });
    if (cfg.wire) opts.push({ title: "Pay by international wire, sent in US dollars (USD)", rows: [["Beneficiary", cfg.wire.beneficiary], ["Bank", cfg.wire.bank], ["Account number", cfg.wire.account], ["SWIFT code", cfg.wire.swift], ...(cfg.wire.branch ? [["Branch", cfg.wire.branch] as [string, string]] : []), ["Reference", inv.no]] });
    if (opts.length) {
      const h = 30 + opts.reduce((a, o) => a + 20 + o.rows.length * 13 + 8, 0);
      d.setDrawColor(203, 213, 225); d.roundedRect(L, y, R - L, h, 8, 8);
      font(11, true); d.text("How to pay", L + 16, y + 22);
      let oy = y + 42; let n = 0;
      for (const o of opts) {
        n++; d.setFillColor(...NAVY); d.circle(L + 24, oy - 3, 8, "F"); font(8.5, true, [255, 255, 255]); d.text(String(n), L + 24, oy, { align: "center" });
        font(10, true); d.text(o.title, L + 40, oy); oy += 15;
        for (const [k, v] of o.rows) { font(9, false, GREY); d.text(k, L + 40, oy); font(9); if (o.link && k === "Secure link") { d.setTextColor(79, 70, 229); d.textWithLink(String(v), L + 150, oy, { url: o.link }); } else d.text(String(v || ""), L + 150, oy); oy += 13; }
        oy += 8;
      }
      y += h + 22;
    }
  } else { font(10, false, [51, 65, 85]); d.text("Payment received in full on " + nice(inv.paidAt) + ". Thank you!", L, y); y += 22; }
  font(9.5, false, [51, 65, 85]);
  wrap("Thank you for your business. Questions about this invoice? Reply on WhatsApp" + (from.email ? " or email " + from.email : "") + " and we answer the same day.", L, y, R - L, 12);
  foot(1);

  /* Page 2: scope and terms */
  d.addPage();
  font(16, true, NAVY); d.text(String(inv.item.name) + ": scope of work", L, 72);
  font(10, false, [71, 85, 105]); d.text("Prepared for " + inv.bill.business + (inv.bill.site ? ", " + inv.bill.site : "") + ", with invoice " + inv.no + ".", L, 90);
  let sy = 118;
  const sec = (h: string, items: string[] | string) => {
    font(10.5, true, NAVY); d.text(h, L, sy); sy += 14; font(9.5);
    if (Array.isArray(items)) for (const it of items) { d.text("\u2022", L + 4, sy); sy = wrap(it, L + 16, sy, R - L - 16, 12) + 1; }
    else sy = wrap(items, L, sy, R - L, 12);
    sy += 10;
  };
  sec("What you get", ["A full audit of your website: what Google and AI assistants read today", "Keyword research for the services and places you want customers from", "New page titles, descriptions and headings on your key pages", "Descriptions (alt text) on your images, so Google can read them", "Broken links and wrong page addresses fixed", "Your sitemap and robots.txt set up and sent to Google", "Structured data (schema), so Google can show your business details", "Setup so AI assistants such as ChatGPT can read and cite your site", "A video walkthrough of every change on your live site, and a before and after report"]);
  sec("Timeline", ["Day 0: payment, then you share access to your site (about 10 minutes, we guide you)", "Days 1 to 5: we make the changes on your live site, with a short update each working day", "Day 5 at the latest: the walkthrough video and the report"]);
  sec("Price", money(inv.amount) + " USD, one time, paid before work starts. Anything beyond this scope is quoted in writing first; nothing is added without your yes.");
  sec("Our promise", ["Before we start: change your mind and you get a full refund.", "After delivery: if anything listed above is missing or not working, we fix it at no cost.", "We do not promise rankings or a number of calls. Nobody honest can; Google decides. We promise the work above, done and shown to you."]);
  sec("Your site stays yours", "Every change belongs to you. We use your access only for this work, never share your data, and you can remove our access the day we finish.");
  sec("Who we are", String(from.name || "Indi IT Solutions") + ", " + String((from.lines || []).slice(-1)[0] || "India") + ". Our team works US business hours.");
  foot(2);
  return Buffer.from(d.output("arraybuffer"));
}

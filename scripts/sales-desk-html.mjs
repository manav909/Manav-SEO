// Builds dist/sales-desk.html: the app's index.html with the Indi IT sales desk's own app settings in the head, so
// "Add to Home Screen" (iPhone and Android) opens /sales-desk, not the SEO Season home page. Served by the
// /sales-desk rewrite in vercel.json. Run after vite build.
import { readFileSync, writeFileSync } from "node:fs";
const src = readFileSync("dist/index.html", "utf8");
let out = src
  .replace(/<link rel="manifest"[^>]*>/i, '<link rel="manifest" href="/sales-desk.webmanifest" />')
  .replace(/<link rel="apple-touch-icon"[^>]*>/i, '<link rel="apple-touch-icon" href="/sales-desk-180.png" />')
  .replace(/<meta name="theme-color"[^>]*>/i, '<meta name="theme-color" content="#13203d" />')
  .replace(/<meta name="apple-mobile-web-app-title"[^>]*>/i, '<meta name="apple-mobile-web-app-title" content="Indi Sales" />')
  .replace(/<title>[\s\S]*?<\/title>/i, '<title>Indi IT sales desk</title><meta name="robots" content="noindex,nofollow" />');
const checks = ["sales-desk.webmanifest", "sales-desk-180.png", "Indi Sales", "Indi IT sales desk"];
for (const c of checks) if (!out.includes(c)) { console.error("sales-desk.html: missing " + c); process.exit(1); }
writeFileSync("dist/sales-desk.html", out);
console.log("sales-desk.html written");

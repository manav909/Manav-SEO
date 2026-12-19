"""Look of the leadership report PDF (1600 x 900 landscape pages)."""
CSS = r"""
@page{size:1600px 900px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#060b1d}
body{font-family:Inter,Arial,sans-serif;color:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:1600px;height:900px;position:relative;overflow:hidden;padding:78px 96px 70px;page-break-after:always;
 background:radial-gradient(1200px 700px at 85% -10%,rgba(99,102,241,.35),transparent 60%),radial-gradient(900px 600px at -10% 110%,rgba(37,211,102,.16),transparent 60%),linear-gradient(160deg,#0b1430,#070c20 70%)}
.pg.light{background:linear-gradient(180deg,#f5f7ff,#eef1fb);color:#0d1636}
.top{position:absolute;top:34px;left:96px;right:96px;display:flex;justify-content:space-between;font:700 15px Inter;letter-spacing:3px;text-transform:uppercase;color:#a5b4fc}
.light .top{color:#4f46e5}
.top span{color:#8b95b8;letter-spacing:2px}
.foot{position:absolute;bottom:28px;left:96px;right:96px;display:flex;justify-content:space-between;font:600 15px Inter;color:#8b95b8}
.k{font:800 18px Inter;letter-spacing:4px;text-transform:uppercase;color:#a5b4fc;margin-bottom:14px}
.light .k{color:#4f46e5}
h1{font:900 76px/1.02 'Inter Display',Inter;letter-spacing:-2px}
h2{font:900 58px/1.05 'Inter Display',Inter;letter-spacing:-1.5px;max-width:1300px}
h2 em,h1 em{font-style:normal;color:#5eead4}
.light h2 em{color:#0ea5a4}
.sub{font:500 26px/1.4 Inter;color:#c7cfe8;margin-top:16px;max-width:1250px}
.light .sub{color:#3b4566}
.big{font:900 150px/0.95 'Inter Display',Inter;letter-spacing:-5px}
.num{font:900 96px/1 'Inter Display',Inter;letter-spacing:-3px}
.lbl{font:700 24px/1.3 Inter;color:#dfe5ff;margin-top:10px}
.light .lbl{color:#1d2752}
.note{font:500 19px/1.4 Inter;color:#9aa5c8;margin-top:8px}
.light .note{color:#5b6688}
.grid{display:grid;gap:26px}
.card{background:rgba(255,255,255,.06);border:1px solid rgba(165,180,252,.22);border-radius:28px;padding:30px 34px}
.light .card{background:#fff;border:1px solid #dfe4f5;box-shadow:0 12px 40px rgba(28,38,90,.08)}
.g{color:#4ade80}.b{color:#a5b4fc}.a{color:#fbbf24}.s{color:#38bdf8}.t{color:#5eead4}
.light .g{color:#16a34a}.light .b{color:#4f46e5}.light .a{color:#d97706}.light .s{color:#0284c7}
.pill{display:inline-block;border-radius:999px;padding:8px 18px;font:800 18px Inter;letter-spacing:1px}
.row{display:flex;gap:26px;align-items:stretch}
img.sh{border-radius:22px;box-shadow:0 30px 80px rgba(0,0,0,.45);display:block}
.phone{width:290px;height:560px;border-radius:44px;border:10px solid #111a36;box-shadow:0 40px 90px rgba(0,0,0,.55),0 0 0 2px #2b3766;overflow:hidden;background:#fff}
.phone img{width:100%;display:block}
.tl{position:relative;margin-top:26px}
.ev{display:flex;gap:22px;align-items:flex-start;margin:0 0 16px}
.ev .tm{flex:none;width:210px;font:800 20px/1.25 Inter;color:#a5b4fc;text-align:right;padding-top:6px}
.ev .dot{flex:none;width:22px;height:22px;border-radius:50%;background:#6366f1;margin-top:9px;box-shadow:0 0 0 6px rgba(99,102,241,.25)}
.ev.they .dot{background:#25d366;box-shadow:0 0 0 6px rgba(37,211,102,.22)}
.ev .tx{font:600 23px/1.35 Inter;color:#e6ebff}
.ev.they .tx b{color:#4ade80}
.bub{border-radius:20px;padding:16px 22px;font:600 24px/1.35 Inter;max-width:560px}
.bub.them{background:#fff;color:#0d1636;border-top-left-radius:6px}
.bub.us{background:#d9fdd3;color:#0a2a12;border-top-right-radius:6px;margin-left:auto}
.bub small{display:block;font:600 17px/1.3 Inter;color:#4f5b7d;margin-top:8px}
.bar{height:26px;border-radius:13px;background:linear-gradient(90deg,#6366f1,#5eead4)}
.chk{display:flex;gap:16px;align-items:flex-start;font:600 24px/1.35 Inter;margin:0 0 16px;color:#e6ebff}
.light .chk{color:#1d2752}
.chk i{flex:none;width:36px;height:36px;border-radius:50%;background:#22c55e;color:#04220f;font:900 22px/36px Inter;text-align:center;font-style:normal;margin-top:1px}
.q{font:800 34px/1.3 'Inter Display',Inter;color:#fff}
.q:before{content:'\201C';color:#4ade80}.q:after{content:'\201D';color:#4ade80}
"""

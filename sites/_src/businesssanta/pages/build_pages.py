#!/usr/bin/env python3
"""Builds the Business Santa SEO pages (industries, local SEO hub, AI search, guides) as fast static HTML,
plus sitemap.xml. Run after editing content.py. One URL per page, same HTML for phones and desktops."""
import os, json, html, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guide_img
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import BLOG
from content import SITE, TODAY, INDUSTRIES, HUB, AI_PAGE, ADS_PAGE, GUIDES, GOOGLE_LOCAL, ROOF_EXTRA, ROOF_GUIDES, DENT_EXTRA, DENT_GUIDES, SALON_EXTRA, SALON_GUIDES, PLUMB_EXTRA, PLUMB_GUIDES, HVAC_EXTRA, REST_GUIDES, RETAIL_GUIDES, HOLIDAY_HUB, HOLIDAY_GUIDES, GOOGLE_SPECIAL
# Topic clusters: an industry page plus its supporting guides. Add a new cluster here.
CLUSTER_GUIDES = ROOF_GUIDES + DENT_GUIDES + SALON_GUIDES + PLUMB_GUIDES + REST_GUIDES + RETAIL_GUIDES
EXTRAS = {"seo-for-roofers": ROOF_EXTRA, "seo-for-dentists": DENT_EXTRA, "seo-for-salons-and-spas": SALON_EXTRA, "seo-for-plumbers": PLUMB_EXTRA, "seo-for-hvac": HVAC_EXTRA}
ALLG = GUIDES + CLUSTER_GUIDES + HOLIDAY_GUIDES
XH = "/" + HOLIDAY_HUB["slug"]
RES_FOR = {"plumbing": ["us-hvac-durham", "us-remodeling-group"], "roofing": ["us-remodeling-group", "us-hvac-durham"], "hvac": ["us-hvac-durham"]}

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../businesssanta"))
E = html.escape
ORG = {"@id": f"{SITE}/#org"}
FOUNDER = {"@id": f"{SITE}/#manav"}
PRICES = [("On-page SEO fixes", 120), ("Technical SEO fixes", 160)]
WA_OFFER = "https://wa.me/917009775189?text=" + "Hi%20Business%20Santa%2C%20I%27d%20like%20the%20%24149%20Holiday%20Google%20tune-up."
WA = "https://wa.me/917009775189?text=" + "Hi%20Business%20Santa%2C%20I%27d%20like%20a%20free%20check%20for%20my%20business."

CSS = """@font-face{font-family:"BS Head";src:url(/assets/img/bs-head-800.woff2) format("woff2");font-weight:600 900;font-display:swap}
@font-face{font-family:"BS Serif";src:url(/assets/img/bs-serif-i.woff2) format("woff2");font-style:italic;font-weight:400;font-display:swap}
:root{--y:#FDB913;--yd:#8a5a00;--ink:#0f172a;--ink2:#334155;--mut:#64748b;--line:#e5e7eb;--soft:#f8fafc;--navy:#0b1220;--f:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;--fh:"BS Head",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;--fs:"BS Serif",Georgia,serif}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;font:17px/1.6 var(--f);color:var(--ink2);background:#fff}
a{color:var(--ink)}img{max-width:100%;height:auto}
.w{max-width:780px;margin:0 auto;padding:0 20px}
.hd{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.96);border-bottom:1px solid var(--line)}
.hd .w{display:flex;align-items:center;justify-content:space-between;height:60px;max-width:1080px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font:800 1.05rem var(--fh);letter-spacing:-.02em}.brand img{border-radius:50%}.brand i{font-style:normal;color:var(--yd)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:12px 20px;border-radius:999px;background:var(--y);color:#111;font:800 1rem var(--fh);text-decoration:none;letter-spacing:-.01em}
.btn.dk{background:var(--navy);color:#fff;padding:10px 16px;font-size:.92rem}
.btn.wa{background:#25D366;color:#052e16}
.crumb{margin:22px 0 0;font-size:.85rem;color:var(--mut)}.crumb a{color:var(--mut)}
h1,h2,h3{font-family:var(--fh);font-weight:800;color:var(--ink);letter-spacing:-.03em;margin:0;text-wrap:balance}p,li{text-wrap:pretty}
h1{margin-top:14px;font-size:clamp(2.2rem,6vw,3.4rem);line-height:1.02;letter-spacing:-.04em}
h2{margin-top:52px;font-size:clamp(1.65rem,4.5vw,2.2rem);line-height:1.08}
h3{font-size:1.15rem;line-height:1.25;letter-spacing:-.015em}
.ac{font-family:var(--fs);font-style:italic;font-weight:400;letter-spacing:-.01em;color:var(--yd);font-size:1.08em}
h1 .ac{display:block;color:var(--ink)}h1 .ac span{background:linear-gradient(transparent 64%,rgba(253,185,19,.7) 64%,rgba(253,185,19,.7) 92%,transparent 92%)}
.ans{margin:22px 0 0;padding:18px 20px;border-left:4px solid var(--y);background:#fffaeb;border-radius:0 14px 14px 0;color:var(--ink);font-size:1.08rem}
.lead{font-size:1.08rem}
.qs{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 0;padding:0;list-style:none}.qs li{padding:8px 14px;border-radius:999px;background:var(--soft);box-shadow:0 0 0 1px var(--line);font-size:.93rem;color:var(--ink)}
.qs li::before{content:"\\201C"}.qs li::after{content:"\\201D"}
.grid{display:grid;grid-template-columns:1fr;gap:12px;margin-top:18px}@media(min-width:700px){.grid{grid-template-columns:1fr 1fr}.grid>:last-child:nth-child(odd),.rs>:last-child:nth-child(odd){grid-column:1/-1}.rs>:last-child:nth-child(odd){display:grid;grid-template-columns:1fr 1fr}.rs>:last-child:nth-child(odd) img{height:100%}}
.card{padding:18px;border-radius:18px;background:#fff;box-shadow:0 0 0 1px var(--line),0 8px 24px rgba(15,23,42,.05)}.card p{margin:6px 0 0;font-size:.97rem}
ol.steps{counter-reset:s;list-style:none;margin:18px 0 0;padding:0}ol.steps li{counter-increment:s;position:relative;padding:0 0 18px 50px}ol.steps li::before{content:counter(s);position:absolute;left:0;top:0;display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--y);color:#111;font:800 .95rem var(--fh)}
ol.steps b{display:block;color:var(--ink);font-family:var(--fh);letter-spacing:-.01em}
.price{display:grid;grid-template-columns:1fr;gap:10px;margin-top:16px}@media(min-width:600px){.price{grid-template-columns:repeat(2,1fr)}}@media(min-width:1000px){.price{grid-template-columns:repeat(4,1fr)}}
.price div{padding:16px;border-radius:16px;background:var(--soft);box-shadow:0 0 0 1px var(--line)}.price b{display:block;font:800 1.5rem var(--fh);color:var(--ink)}.price span{font-size:.9rem}
.faq details{border-bottom:1px solid var(--line)}.faq summary{cursor:pointer;list-style:none;padding:16px 28px 16px 0;position:relative;font:800 1.05rem var(--fh);color:var(--ink);letter-spacing:-.01em}.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";position:absolute;right:4px;top:12px;font-size:1.4rem;color:var(--yd)}.faq details[open] summary::after{content:"\\2212"}.faq p{margin:0 0 16px}
.cta{margin:56px 0 0;padding:28px 22px;border-radius:24px;background:var(--navy);color:#cbd5e1;text-align:center}.cta h2{margin:0;color:#fff}.cta .ac{color:var(--y)}.cta p{margin:10px auto 18px;max-width:520px}
.cta .row{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.by{display:flex;align-items:center;gap:14px;margin:40px 0 0;padding:16px;border-radius:18px;background:var(--soft)}.by img{border-radius:50%;flex:none}.by p{margin:2px 0 0;font-size:.92rem}
.src{margin-top:10px;font-size:.88rem;color:var(--mut)}
.also{margin:18px 0 0;padding:14px 18px;background:#f5f7fb;border-radius:12px;font-size:.98rem}.note{margin:18px 0 0;padding:14px 18px;background:#f5f7fb;border-left:4px solid #FDB913;border-radius:12px}.note p{margin:0}.note ul{margin:8px 0 0;padding-left:20px}.note li{margin:6px 0}.also a{font-weight:600}
.rel{margin:48px 0 0}.rel ul{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0;padding:0;list-style:none}.rel a{display:inline-block;padding:8px 14px;border-radius:999px;background:var(--soft);box-shadow:0 0 0 1px var(--line);text-decoration:none;font-size:.92rem}
.proof{margin-top:18px}.proof .sum{display:flex;align-items:center;gap:12px;margin-bottom:12px}.proof .sum b{font:800 2.2rem var(--fh);color:var(--ink)}.proof .sum span{font-size:.92rem}.st{color:#f5a400;letter-spacing:2px}
.rv{display:grid;grid-template-columns:1fr;gap:12px}@media(min-width:760px){.rv{grid-template-columns:repeat(3,1fr)}}
.rv article{padding:16px;border-radius:18px;background:#fff;box-shadow:0 0 0 1px var(--line)}.rv h3{margin:6px 0 0;font-size:1.02rem}.rv blockquote{margin:8px 0 10px;font-size:.95rem;color:var(--ink2)}.rv small{color:var(--mut);font-size:.82rem}
.cq{margin:18px 0 0;padding:20px 22px;border-radius:18px;background:var(--navy);color:#fff}.cq blockquote{margin:6px 0 10px;font:600 1.08rem/1.5 var(--f);color:#fff}.cq .cqh{display:flex;align-items:center;gap:10px;font-size:.9rem;color:#cbd5e1}.cq .cqh b{font:800 1.3rem var(--fh);color:var(--y)}.cq .cqf{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;font-size:.88rem;color:#cbd5e1}.cq a{color:var(--y);font-weight:700}
.mid{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin:40px 0 0;padding:18px 20px;border-radius:18px;background:#fff3c4}.mid p{margin:0;color:var(--ink);font-weight:700}
.sct{margin:28px 0;padding:22px 18px;border:1px solid #e2e8f0;border-radius:24px;background:#fff}.sct-t{display:flex;flex-wrap:wrap;align-items:center;gap:10px;font-weight:700}.sct select{padding:10px 12px;border:1px solid #cbd5e1;border-radius:12px;font:16px var(--f);background:#fff}
.scq{list-style:none;margin:18px 0 8px;padding:0;counter-reset:q}.scq li{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:14px 0;border-top:1px solid #eef2f7;counter-increment:q}.scq li>span{flex:1 1 320px}.scq li>span:before{content:counter(q) ". ";font-weight:700;color:var(--navy)}
.yn{display:flex;gap:8px}.yn button{min-width:64px;padding:9px 14px;border:1px solid #cbd5e1;border-radius:999px;background:#fff;font:600 15px var(--f);cursor:pointer}.yn button.on[data-v="1"]{background:#16a34a;border-color:#16a34a;color:#fff}.yn button.on[data-v="0"]{background:#dc2626;border-color:#dc2626;color:#fff}
.sct .err{color:#dc2626;min-height:1px}.sct>.btn{border:0;cursor:pointer}.scr{display:none;scroll-margin-top:84px;margin-top:22px;padding:20px;border-radius:20px;background:var(--navy);color:#cbd5e1}.scr.on{display:grid;gap:14px}@media(min-width:700px){.scr.on{grid-template-columns:auto 1fr}.scr .scf,.scr .row,.scr .shr{grid-column:1/-1}}
.scn{display:flex;flex-direction:column;align-items:center;justify-content:center;width:120px;height:120px;border-radius:50%;background:var(--y);color:var(--navy)}.scn b{font-size:2.6rem;line-height:1}.scn span{font-size:.8rem}.scr h3{margin:0;color:#fff}.scr p{margin:6px 0 0}
.scf{margin:0;padding-left:20px}.scf li{margin:6px 0}.scf li.top{color:#fff;font-weight:700}.shr{margin:0;font-size:.9rem}.shr a,.shr button{margin-right:10px;color:#fff;text-decoration:underline;background:none;border:0;font:inherit;cursor:pointer;padding:0}
.lead-f{margin:56px 0 0;padding:26px 20px;border-radius:24px;background:var(--navy);color:#cbd5e1}.lead-f h2{margin:0;color:#fff}.lead-f .ac{color:var(--y)}.lead-f>p{margin:10px 0 16px}
.lead-f form{display:grid;grid-template-columns:1fr;gap:10px}@media(min-width:700px){.lead-f form{grid-template-columns:1fr 1fr}.lead-f .full{grid-column:1/-1}}
.lead-f label{display:block;font-size:.85rem;color:#e2e8f0}.lead-f label small{color:#94a3b8}.lead-f input{display:block;width:100%;margin-top:4px;padding:12px 14px;border:1px solid #334155;border-radius:12px;background:#0f172a;color:#fff;font:16px var(--f)}.lead-f textarea{display:block;width:100%;margin-top:4px;padding:12px 14px;border:1px solid #334155;border-radius:12px;background:#0f172a;color:#fff;font:16px var(--f);resize:vertical}.lead-f .ck{display:flex;align-items:center;gap:10px}.lead-f .ck input{width:20px;height:20px;margin:0;flex:none}
.lead-f input.bad{border-color:#f87171}.lead-f .err{min-height:1px;color:#fca5a5;font-size:.9rem}.lead-f button{width:100%;border:0;cursor:pointer}.lead-f .or{margin:12px 0;text-align:center;color:#94a3b8;font-size:.85rem}
.lead-f .done{display:none;padding:18px;border-radius:16px;background:#052e16;color:#bbf7d0}.lead-f .done.on{display:block}.lead-f .priv{margin:4px 0 0;font-size:.8rem;color:#94a3b8}.lead-f .priv a{color:#cbd5e1}
.tiles{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:20px}@media(min-width:700px){.tiles{grid-template-columns:repeat(4,1fr)}}
.tiles div{padding:16px;border-radius:16px;background:var(--soft);box-shadow:0 0 0 1px var(--line)}.tiles b{display:block;font:800 1.7rem var(--fh);color:var(--ink);letter-spacing:-.03em}.tiles span{font-size:.88rem;line-height:1.35;display:block;margin-top:4px}
.meta{margin:14px 0 0;font-size:.92rem;color:var(--mut)}
.rs{display:grid;grid-template-columns:1fr;gap:14px;margin-top:18px}@media(min-width:700px){.rs{grid-template-columns:1fr 1fr}}
.rs a{display:flex;flex-direction:column;border-radius:18px;overflow:hidden;text-decoration:none;color:var(--ink2);background:#fff;box-shadow:0 0 0 1px var(--line),0 8px 24px rgba(15,23,42,.06);transition:transform .15s}.rs a:hover{transform:translateY(-2px)}
.rs img{display:block;width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;background:#0c1321}.rs .t{padding:14px 16px 16px;flex:1;display:flex;flex-direction:column}.rs .t span:last-child{margin-top:auto;padding-top:8px}.rs .t b{display:block;font:800 1.15rem var(--fh);color:var(--ink);letter-spacing:-.02em}.rs .t span{display:block;margin-top:4px;font-size:.9rem}.rs .t i{font-style:normal;color:var(--yd);font-weight:700}
.shot{margin:18px 0 0}.shot img{display:block;width:100%;border-radius:16px;box-shadow:0 0 0 1px var(--line)}.shot figcaption{margin-top:6px;font-size:.85rem;color:var(--mut)}
.qt{margin:14px 0 0;padding:14px 18px;border-left:4px solid var(--y);background:var(--soft);border-radius:0 14px 14px 0;color:var(--ink)}.qt small{display:block;margin-top:4px;color:var(--mut);font-size:.85rem}
.sample{margin:22px 0 0;padding:16px 18px;border-radius:16px;background:#fff3c4;color:var(--ink)}
.kw{margin-top:14px}.kw h3{margin:22px 0 0}
.clu{margin:40px 0 0;padding:18px 20px;border-radius:18px;box-shadow:0 0 0 2px var(--y)}.clu h2{margin:0;font-size:1.35rem}.clu ul{margin:10px 0 0;padding-left:1.1em}.clu li{margin:6px 0}
.bar{position:fixed;left:0;right:0;bottom:0;z-index:9;display:flex;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(255,255,255,.97);box-shadow:0 -6px 20px rgba(15,23,42,.08);transition:transform .25s}
.bar .btn{flex:1}.bar .btn.wa{flex:none;padding:12px 16px}.bar.hide{transform:translateY(110%)}@media(min-width:900px){.bar{display:none}}
body{padding-bottom:76px}@media(min-width:900px){body{padding-bottom:0}}
.ft{margin-top:64px;padding:28px 0 40px;border-top:1px solid var(--line);font-size:.88rem;color:var(--mut)}.ft .ftg{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;max-width:1080px}.ft nav{display:flex;flex-direction:column;gap:7px}.ft nav b{font:800 .95rem var(--fh);color:var(--ink);margin-bottom:2px}.ft a{color:var(--mut);text-decoration:none}.ft a:hover{color:var(--ink);text-decoration:underline}.ft .ftc{max-width:1080px;margin-top:26px;padding-top:16px;border-top:1px solid var(--line)}@media(max-width:760px){.ft .ftg{grid-template-columns:1fr 1fr;gap:26px 18px}}
"""
CSS += """.xm{display:block;background:var(--navy);color:#fff;text-align:center;font-size:.9rem;padding:8px 16px;text-decoration:none}.xm b{color:var(--y);font-weight:700}.offer{margin:28px 0;padding:22px 22px 20px;border-radius:18px;background:var(--navy);color:#fff;box-shadow:inset 0 4px 0 var(--y)}.offer .ok{margin:0 0 4px;font-size:.78rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--y)}.offer h2{color:#fff;margin:0 0 10px}.offer h2 span{color:var(--y);white-space:nowrap}.offer ul{margin:0 0 16px;padding-left:20px;display:grid;gap:6px;color:#e2e8f0}.offer .row{display:flex;flex-wrap:wrap;gap:10px}.xm:hover b{text-decoration:underline}
.tbl{overflow-x:auto;margin:0 0 1.2em}.tbl table{width:100%;border-collapse:collapse;font-size:.95rem}.tbl th,.tbl td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}.tbl th{background:var(--soft);color:var(--ink);font-weight:700}.tbl td:first-child{white-space:nowrap}
@media(max-width:600px){.tbl td:first-child{white-space:normal}}"""


JS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "track.js")).read() + "\n" + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engage.js")).read() + r"""
(function(){var B=window.BST,MAIL="seo@businesssanta.com",k=(document.getElementById("lf")||{}).dataset;if(k&&k.type)B.type(k.type.charAt(0).toUpperCase()+k.type.slice(1));
document.querySelectorAll("[data-wa]").forEach(function(a){a.addEventListener("click",function(){B.contact("WhatsApp","WhatsApp "+a.dataset.wa)})});
document.querySelectorAll('a[href="#check"]').forEach(function(a){a.addEventListener("click",function(){B.event("OpenedFreeCheck",{from:a.closest(".bar")?"bar":a.closest(".mid")?"mid":"header"})})});
var f=document.getElementById("lf"),er=document.getElementById("lfErr"),b=document.getElementById("lfB");if(!f)return;
function v(id){return document.getElementById(id).value.trim()}function bad(id,m){var el=document.getElementById(id);el.classList.add("bad");el.focus();er.textContent=m;B.formError("page check",id);return false}
f.addEventListener("input",function(e){e.target.classList.remove("bad");er.textContent=""});
var PD="/assets/pdf/";var PACKS={home:["business-santa-home-services-results.pdf","home services and construction businesses"],local:["business-santa-local-services-results.pdf","local service businesses"],shop:["business-santa-shops-and-stores-results.pdf","shops and online stores"],us:["business-santa-us-client-results.pdf","US businesses"]};
var PACKK={plumbing:"home",roofing:"home",hvac:"home",remodeling:"home",dental:"local",salon:"local",law:"local",restaurant:"local",store:"shop"};
function packHTML(k){var g=PACKK[k]||"us",p=PACKS[g];return '<p style="margin:14px 0 0">While you wait, see real, dated results from '+p[1]+' like yours:</p><a href="'+PD+p[0]+'" target="_blank" rel="noopener" data-track="results-pack" style="display:inline-block;margin-top:10px;padding:12px 18px;border-radius:999px;background:#FDB913;color:#0b1220;font-weight:800;text-decoration:none">Open the results pack (PDF)</a>'+(g!=="us"?'<a href="'+PD+PACKS.us[0]+'" target="_blank" rel="noopener" data-track="results-pack-us" style="display:inline-block;margin:10px 0 0 14px;color:inherit;font-weight:700">All US results</a>':'');}
f.addEventListener("submit",function(e){e.preventDefault();er.textContent="";
if(!v("lfN"))return bad("lfN","Add your business name so we know who you are.");if(!v("lfC"))return bad("lfC","Add your city and state, so we can check your local competition.");
if(!v("lfW"))return bad("lfW","Add your name so we know who to reply to.");if(!/^\S+@\S+\.\S+$/.test(v("lfE")))return bad("lfE","Add an email we can send your check to.");
b.disabled=true;b.textContent="Sending...";var t=f.dataset.type;
fetch("https://formsubmit.co/ajax/"+encodeURIComponent(MAIL),{method:"POST",headers:{"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify({_subject:"Free check request: "+v("lfN")+" ("+v("lfC")+")",_template:"box",_captcha:"false",_replyto:v("lfE"),name:v("lfW"),email:v("lfE"),phone:v("lfP")||"Not given",business_type:t,business_name:v("lfN"),website:v("lfS")||"No website yet",city:v("lfC"),page:location.href,came_from:B.sourceText()})})
.then(function(r){return r.json().catch(function(){return{}}).then(function(j){if(!r.ok||String(j.success)==="false")throw 0})})
.then(function(){B.lead({content_name:"Free check",method:"Email",business_type:t},{email:v("lfE"),phone:v("lfP"),name:v("lfW"),city:v("lfC")});f.style.display="none";var D=document.getElementById("lfD");D.classList.add("on");D.insertAdjacentHTML("beforeend",packHTML(t))})
.catch(function(){b.disabled=false;b.textContent="Send me my free check";er.innerHTML='That didn\'t go through. Try again, or email us at <a href="mailto:'+MAIL+'">'+MAIL+"</a>."})});
var bar=document.getElementById("bar"),ck=document.getElementById("check");if(bar&&ck&&"IntersectionObserver"in window)new IntersectionObserver(function(es){bar.classList.toggle("hide",es[0].isIntersecting)},{rootMargin:"0px 0px -10% 0px"}).observe(ck);
})();"""

def page_links(cur):
    """A short, relevant set of next pages for the end of each page (all pages stay listed on /guides and in the footer)."""
    gl = lambda g: g["h1"].rstrip(":") + ": " + g["h1ac"] if g["h1"].endswith(":") else g["h1"] + " " + g["h1ac"]
    ind = {p["slug"]: p for p in INDUSTRIES}
    me = next((g for g in ALLG if g["slug"] == cur), None)
    out = []
    if me and me.get("parent") in ind:
        out.append(("/" + me["parent"], ind[me["parent"]]["h1"]))
        sib = [g for g in CLUSTER_GUIDES if g.get("parent") == me["parent"]]
    elif me and me.get("holiday"):
        out.append((XH, "Christmas plan 2026")); sib = HOLIDAY_GUIDES
    elif cur in ind:
        sib = [g for g in CLUSTER_GUIDES if g.get("parent") == cur]
        out += list(ind[cur].get("more", ()))
    elif cur == HUB["slug"]:
        out += list(HUB.get("more", ())); sib = GUIDES
    elif cur == HOLIDAY_HUB["slug"]:
        sib = []
    else:
        sib = GUIDES
    out += [("/" + g["slug"], gl(g)) for g in sib if g["slug"] != cur][:4]
    if XH not in [u for u, _ in out] and cur != HOLIDAY_HUB["slug"]: out.append((XH, "Christmas plan 2026"))
    out += [("/local-seo", "Local SEO for any business"), ("/ai-search-optimization", "Get recommended by ChatGPT"), ("/google-and-meta-ads", "Google and Meta ads"), ("/results", "Client results"), ("/guides", f"All {len(ALLG)} guides")]
    seen, res = set(), []
    for u, t in out:
        if u != "/" + cur and u not in seen: seen.add(u); res.append((u, t))
    return res

# Site-wide link lists. Footers on every page (inner pages, desktop home, mobile home) are built from these,
# the same lists the sitemap uses, so a new page shows up everywhere on the next build.
# Give a new page a short "nav" label in content.py; otherwise one is derived.
_GNAV = {"guides/google-business-profile-checklist": "Google profile checklist",
         "guides/why-my-business-is-not-on-google-maps": "Not on Google Maps?",
         "guides/roofing-seo-keywords": "Roofing SEO keywords",
         "guides/google-business-profile-for-roofers": "Google profile for roofers",
         "guides/roofing-leads-after-a-storm": "Storm season leads",
         "guides/roofing-seo-cost": "Roofing SEO cost"}
def _ilabel(p): return p.get("nav") or {"retail stores and boutiques": "Retail stores"}.get(p["noun"], p["noun"]).capitalize()
def _glabel(g): return g.get("nav") or _GNAV.get(g["slug"]) or g["h1"].rstrip(":?")
IND_LINKS = [("/" + p["slug"], _ilabel(p)) for p in INDUSTRIES]
GUIDE_LINKS = [("/" + g["slug"], _glabel(g)) for g in ALLG]
# Footers show a short, curated list plus the guides library, so they stay tidy as guides are added.
_FG = ["guides/google-business-profile-checklist", "guides/why-my-business-is-not-on-google-maps", "guides/holiday-hours-on-google", "guides/small-business-saturday-checklist", "guides/get-found-on-chatgpt-by-holiday-shoppers"]
FOOT_GUIDES = [l for l in GUIDE_LINKS if l[0].lstrip("/") in _FG] + [("/blog", "Blog"), ("/guides", f"All {len(ALLG)} guides")]
SVC_LINKS = [(XH, "Christmas plan 2026"), ("/dear-business-santa", "Dear Business Santa"), ("/local-seo", "Local SEO services"), ("/ai-search-optimization", "Get recommended by ChatGPT"), ("/google-and-meta-ads", "Google and Meta ads")]
def _nav(label, links, cls=""):
    return f'<nav aria-label="{label}"{cls}><b>{label}</b>' + "".join(f'<a href="{u}">{E(t)}</a>' for u, t in links) + "</nav>"

FOOTER = ('<footer class="ft"><div class="w ftg">'
    + _nav("Services", [("/", "Home")] + SVC_LINKS + [("/google-profile-score", "Free profile score"), ("https://seoseason.com/businesssanta", "Services and prices"), ("/#check", "Free check")])
    + _nav("By industry", IND_LINKS) + _nav("Guides", FOOT_GUIDES)
    + _nav("Company", [("/results", "Client results"), ("/white-label-local-seo", "For agencies"), ("/12-days-of-business-santa", "12 Days of Santa"), ("https://seoseason.com/", "SEO Season"), ("https://www.instagram.com/businesssanta", "Instagram"), ("https://www.linkedin.com/showcase/businesssanta", "LinkedIn"), ("https://www.youtube.com/@BusinessSantaofficial", "YouTube"), ("https://www.pickanagency.com/agencies/business-santa?ref=pa-d5e5fdd0d8d4cb21c4815b92b91baa48", "Featured on Pick an Agency"), ("/privacy", "Privacy"), ("/terms", "Terms"), ("mailto:seo@businesssanta.com", "seo@businesssanta.com")])
    + '</div><div class="w ftc">© 2026 Business Santa, powered by SEO Season. Serving small businesses in all 50 states.</div></footer>')

# Who we are, on every page: Google and AI assistants read each page on its own, so each one names the business,
# its founder and the website, matching the full description on the home page (same @id values).
import home_ld
def _site_nodes():
    keep = {"WebSite": None,
            "Organization": ["@type", "@id", "name", "alternateName", "legalName", "foundingDate", "url", "logo", "image", "description", "email", "areaServed", "founder", "parentOrganization", "sameAs", "contactPoint"],
            "Person": ["@type", "@id", "name", "jobTitle", "url", "worksFor", "description"]}
    out = []
    for n in home_ld.org():
        t = n["@type"] if isinstance(n["@type"], str) else n["@type"][0]
        if n["@id"] == f"{SITE}/#site": out.append(n)
        elif n["@id"] == f"{SITE}/#org": out.append({k: n[k] for k in keep["Organization"] if k in n})
        elif n["@id"] == f"{SITE}/#manav": out.append({k: n[k] for k in keep["Person"] if k in n})
        elif n["@id"] == f"{home_ld.SS}/#org": out.append({k: n[k] for k in ("@type", "@id", "name", "url") if k in n})
    return out
SITE_NODES = _site_nodes()

def shell(slug, title, desc, body, graph, crumb_name, og_type="website", parent=None, og_img="/assets/img/og.jpg", crumb_mid=None):
    url = f"{SITE}/{slug}"
    img = {"@type": "ImageObject", "url": SITE + og_img, "width": 1200, "height": 630 if og_img in ("/assets/img/og.jpg", "/assets/img/og-12-days.jpg") else 675}
    par = next((i for i in INDUSTRIES if i["slug"] == parent), None)
    graph = [
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc, "inLanguage": "en-US",
         "isPartOf": {"@id": f"{SITE}/#site"}, "about": ORG, "dateModified": TODAY, "primaryImageOfPage": img,
         "breadcrumb": {"@id": url + "#crumb"}},
        {"@type": "BreadcrumbList", "@id": url + "#crumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Business Santa", "item": SITE + "/"},
            *([{"@type": "ListItem", "position": 2, "name": par["h1"], "item": f"{SITE}/{par['slug']}"}] if par else []),
            *([{"@type": "ListItem", "position": 2, "name": crumb_mid[1], "item": SITE + crumb_mid[0]}] if crumb_mid else []),
            {"@type": "ListItem", "position": 3 if (par or crumb_mid) else 2, "name": crumb_name, "item": url}]},
    ] + graph + SITE_NODES
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    rel = "".join(f'<li><a href="{u}">{E(t)}</a></li>' for u, t in page_links(slug))
    return f"""<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#0b1220">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" as="font" type="font/woff2" href="/assets/img/bs-head-800.woff2" crossorigin>
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Business Santa">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}{og_img}">
<meta property="og:image:width" content="{img['width']}">
<meta property="og:image:height" content="{img['height']}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
{"" if slug == HOLIDAY_HUB["slug"] else (f'<a class="xm" href="{XH}#offer">Holiday Google tune-up, $149 until Dec 10: <b>get found by Christmas shoppers</b></a>' if TODAY <= "2026-12-10" else f'<a class="xm" href="{XH}">Christmas is close: <b>see what to fix on Google before December 25</b></a>')}
<header class="hd"><div class="w"><a class="brand" href="/"><img src="/assets/img/logo-96.webp" alt="" width="36" height="36">Business <i>Santa</i></a><a class="btn dk" href="#check">Free check</a></div></header>
<main class="w">
<nav class="crumb" aria-label="Breadcrumb"><a href="/">Business Santa</a> › {f'<a href="/{par["slug"]}">{E(par["h1"])}</a> › ' if par else ''}{f'<a href="{crumb_mid[0]}">{E(crumb_mid[1])}</a> › ' if crumb_mid else ''}<span>{E(crumb_name)}</span></nav>
{body}
<section class="rel"><h2>More from Business Santa</h2><ul>{rel}</ul></section>
</main>
<div class="bar" id="bar"><a class="btn" href="#check">Get my free check</a><a class="btn wa" href="{WA}" rel="noopener" data-wa="bar" aria-label="Message us on WhatsApp">WhatsApp</a></div>
{FOOTER}
<script>{JS}</script>
</body>
</html>
"""

def h1(a, ac):
    return f'<h1>{E(a)} <span class="ac"><span>{E(ac)}</span></span></h1>'

def faq_html(faq):
    # An FAQ entry may carry a third item: the same answer as HTML with links, shown on the page (the JSON-LD keeps the plain text).
    return '<div class="faq">' + "".join(f"<details><summary>{E(f[0])}</summary><p>{f[2] if len(f) > 2 else E(f[1])}</p></details>" for f in faq) + "</div>"

def faq_ld(url, faq):
    return {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
        {"@type": "Question", "name": f[0], "acceptedAnswer": {"@type": "Answer", "text": f[1]}} for f in faq]}

def service_ld(url, name, desc, stype):
    return {"@type": "Service", "@id": url + "#service", "name": name, "serviceType": stype, "description": desc,
            "provider": ORG, "areaServed": {"@type": "Country", "name": "United States"}, "url": url,
            "offers": [{"@type": "Offer", "name": n, "price": str(p), "priceCurrency": "USD", "priceSpecification": {"@type": "PriceSpecification", "minPrice": p, "priceCurrency": "USD"}} for n, p in PRICES]
                      + [{"@type": "Offer", "name": "Free check", "price": "0", "priceCurrency": "USD"}]}

def price_html():
    return ('<div class="price" data-track="pricing"><div><b>Free</b><span>Your first check, from a real person. No card, no contract.</span></div>'
            '<div><b>From $120</b><span>On-page SEO fixes, one time.</span></div>'
            '<div><b>From $160</b><span>Technical SEO fixes, one time.</span></div>'
            '<div><b>$299/mo</b><span>Monthly local SEO for one location. No contract.</span></div></div>'
            '<p class="src">More locations, ads and full AI search plans are quoted after the free check. <a href="https://seoseason.com/businesssanta">See every service and price</a>.</p>')

REV = [("Patient, plain-English help", "I\u2019m not a website or technology person at all, so having someone who takes the time to explain things and answer my questions means a lot to me.", "Technical SEO"),
       ("Technical problems, solved", "Manav and team were exceptional. I had a lot of technical SEO issues with my new website\u2026", "Technical SEO"),
       ("Worth 5 to 10 times what I paid", "The quality and depth of research was extraordinary, easily worth 5-10 times what I paid", "Full SEO package")]

CLUTCH_Q = "All their reports and pre-meeting materials are well-prepared, and they have good presentations."
def clutch_html():
    """Anonymous Clutch quote card (Manav, 19 Nov 2026): client's own words only, no name, company, count or schema."""
    return ('<figure class="cq" data-track="clutch-review"><div class="cqh"><b>5.0</b><span class="st" aria-label="5 out of 5 stars">\u2605\u2605\u2605\u2605\u2605</span><span>on Clutch</span></div>'
            f'<blockquote>\u201c{E(CLUTCH_Q)}\u201d</blockquote><figcaption class="cqf"><span>Manager, Travel Agency</span>'
            '<a href="https://clutch.co/profile/business-santa" rel="noopener" target="_blank">Read the review on Clutch</a></figcaption></figure>')

def proof_html(who, track=None):
    cards = "".join(f'<article><span class="st" aria-label="5 out of 5 stars">\u2605\u2605\u2605\u2605\u2605</span><h3>{E(h)}</h3><blockquote>\u201c{E(q)}\u201d</blockquote><small>Verified client of Manav S, United States \u00b7 {E(sv)}</small></article>' for h, q, sv in REV)
    return (f'<h2>What owners <span class="ac">say about us</span></h2><div class="proof" data-track="reviews"><div class="sum"><b>4.9</b><span><span class="st">\u2605\u2605\u2605\u2605\u2605</span><br>{E(track) if track else "Founder Manav S: 4.9 average from 2,000+ client reviews and 3,000+ orders over 10+ years."} Screenshots on request.</span></div><div class="rv">{cards}</div>{clutch_html()}</div>'
            f'<div class="mid"><p>Want to know what is holding your {E(who)} back?</p><a class="btn" href="#check">Get my free check</a></div>')

def form_html(k, who):
    return (f'<section class="lead-f" id="check" data-track="form"><h2>Get a free check for your <span class="ac">{E(who)}</span></h2>'
            '<p>A real person on our team checks how you show up on Google, Google Maps and ChatGPT, and sends you a short plain-English report with your top 3 fixes. No card, no contract.</p>'
            f'<form id="lf" novalidate data-type="{E(k)}"><label>Business name<input id="lfN" autocomplete="organization" required></label><label>City and state<input id="lfC" autocomplete="address-level2" placeholder="Austin, TX" required></label>'
            '<label>Your name<input id="lfW" autocomplete="name" required></label><label>Email<input id="lfE" type="email" inputmode="email" autocomplete="email" required></label>'
            '<label>Phone <small>(optional)</small><input id="lfP" type="tel" inputmode="tel" autocomplete="tel"></label><label>Website <small>(optional)</small><input id="lfS" inputmode="url" autocomplete="url"></label>'
            '<div class="err full" id="lfErr" role="alert"></div><button class="btn full" type="submit" id="lfB">Send me my free check</button><p class="priv full">Plus: our client results pack (PDF) opens right after you send.</p>'
            '<p class="priv full">We only use your details to reply to you. <a href="/privacy">Privacy policy</a></p></form>'
            '<div class="done" id="lfD" role="status"><b>Got it, thank you!</b> Jyoti from our team will reach out soon with your free check.</div>'
            f'<div class="or">or</div><a class="btn wa" href="{WA}" rel="noopener" data-wa="form" style="width:100%">Message us on WhatsApp</a></section>')

def cta(k, who):
    return form_html(k, who)

def _old_cta(k, who):
    return (f'<section class="cta"><h2>Get a free check for your <span class="ac">{E(who)}</span></h2>'
            '<p>A real person on our team checks how you show up on Google, Google Maps and ChatGPT, and sends you a short plain-English report with your top 3 fixes.</p>'
            f'<div class="row"><a class="btn" href="/?type={k}#check">Get my free check</a><a class="btn wa" href="{WA}" rel="noopener">WhatsApp us</a></div></section>')

def _mdy(d):
    import datetime as _dt
    x = _dt.date.fromisoformat(d); return x.strftime('%B ') + str(x.day) + x.strftime(', %Y')

def byline(d=None):
    return ('<div class="by"><img src="/assets/img/logo-96.webp" alt="Manav S" width="56" height="56" loading="lazy">'
            '<div><b>Written by Manav S</b><p>Founder of Business Santa and SEO Season. 10+ years in SEO and 3,000+ orders for businesses in the US and worldwide. '
            f'Updated {_mdy(d) if d else "November 2026"}.</p></div></div>')

def google_src(extra=()):
    links = "; ".join(f'<a href="{u}" rel="noopener">{E(t)}</a>' for u, t in [GOOGLE_LOCAL, *extra])
    return f'<p class="src">Source{"s" if extra else ""}: {links}.</p>'

def cluster_html(parent, cur=None):
    gs = [g for g in CLUSTER_GUIDES if g["parent"] == parent and g["slug"] != cur]
    if not gs: return ""
    par = next(i for i in INDUSTRIES if i["slug"] == parent)
    li = "".join(f'<li><a href="/{g["slug"]}">{E(g["title"].split(" | ")[0])}</a></li>' for g in gs)
    back = f'<li><a href="/{parent}">{E(par["h1"])}: the full guide</a></li>' if cur else ""
    return f'<section class="clu"><h2>{E(par["h1"])} guides</h2><ul>{back}{li}</ul></section>'

def extra_html(p):
    return "".join(f"<h2>{h}</h2>{b}" for h, b in EXTRAS.get(p["slug"], [])) + cluster_html(p["slug"])

def build_industry(p):
    url = f"{SITE}/{p['slug']}"
    fixes = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in p["fixes"])
    body = f"""{h1(p['h1'], p['h1ac'])}
<p class="ans">{E(p['answer'])}</p>
<p class="lead">{E(p['intro'])}</p>{p.get('top', '')}
<h2>What your customers <span class="ac">type into Google</span></h2>
<p>These are the searches that bring {E(p['noun'])} new customers. Each one needs your business to look relevant, close and trusted.</p>
<ul class="qs">{''.join(f'<li>{E(q)}</li>' for q in p['searches'])}</ul>
<h2>What we fix for <span class="ac">{E(p['noun'])}</span></h2>
<div class="grid">{fixes}</div>
{res_block(RES_FOR.get(p['k'], ["us-pet-hospice", "us-hvac-durham"]), **p.get('res', {}))}
{proof_html(p['biz'], p.get('track'))}
<h2>How Google picks the <span class="ac">top 3 on the map</span></h2>
<p>Google ranks local results on three things: <b>relevance</b> (how well your profile matches the search), <b>distance</b> (how close you are to the person searching) and <b>prominence</b> (how well known and well reviewed you are). You cannot move your shop, so we work on relevance and prominence: a complete profile, pages that match each service, steady reviews and consistent listings.</p>
{google_src()}
<h2>Showing up in <span class="ac">ChatGPT and AI answers</span></h2>
<p>{E(p['ai'])} <a href="/ai-search-optimization">How AI search optimization works</a>.</p>
{extra_html(p)}
<h2>How it <span class="ac">works</span></h2>
<ol class="steps"><li><b>Tell us about your {E(p['biz'])}</b>A one minute form, or a WhatsApp message.</li><li><b>Get your free check</b>A real person checks Google, Google Maps, ChatGPT and your website, and sends you a short report with your top 3 fixes.</li><li><b>You decide</b>Do the fixes yourself, or have us do them. You approve every change, and you see the results in your own Google account.</li></ol>
<h2>What it <span class="ac">costs</span></h2>
{price_html()}
<h2>Questions {E(p['noun'])} <span class="ac">ask us</span></h2>
{faq_html(p['faq'])}
{cta(p['k'], p['biz'])}"""
    graph = [service_ld(url, p["title"].split(":")[0], p["answer"], "Local SEO"), faq_ld(url, p["faq"])]
    return shell(p["slug"], p["title"], p["desc"], body, graph, p["h1"])

def build_hub(p):
    url = f"{SITE}/{p['slug']}"
    parts = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in p["parts"])
    inds = "".join(f'<div class="card"><h3><a href="/{i["slug"]}">{E(i["h1"])}</a></h3><p>{E(i["searches"][0])}, {E(i["searches"][1])} and more.</p></div>' for i in INDUSTRIES)
    body = f"""{h1(p['h1'], p['h1ac'])}
<p class="ans">{E(p['answer'])}</p>
<p class="lead">{E(p['intro'])}</p>
<h2>What local SEO <span class="ac">includes</span></h2>
<div class="grid">{parts}</div>
<h2>How Google picks the <span class="ac">top 3 on the map</span></h2>
<p>Google ranks local results on <b>relevance</b>, <b>distance</b> and <b>prominence</b>. Distance is fixed by where you are. Relevance and prominence are what local SEO improves: a complete Google Business Profile, pages for each service, reviews, and the same details everywhere online.</p>
{google_src()}
{res_block(["us-pet-hospice", "us-hvac-durham"])}
<h2>Local SEO <span class="ac">for your industry</span></h2>
<div class="grid">{inds}</div>
<h2 id="prices" style="scroll-margin-top:80px">What it <span class="ac">costs</span></h2>
{price_html()}
{p.get('cost_note', '')}
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
{cta(p['k'], 'business')}"""
    graph = [service_ld(url, "Local SEO services for small businesses", p["answer"], "Local SEO"), faq_ld(url, p["faq"])]
    return shell(p["slug"], p["title"], p["desc"], body, graph, "Local SEO services")

def build_ai(p):
    url = f"{SITE}/{p['slug']}"
    how = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in p["how"])
    steps = "".join(f"<li><b>{E(t)}</b>{E(d)}</li>" for t, d in p["steps"])
    body = f"""{h1(p['h1'], p['h1ac'])}
<p class="ans">{E(p['answer'])}</p>{p.get('top', '')}
<h2>How AI assistants <span class="ac">choose a business</span></h2>
<div class="grid">{how}</div>
<h2>What we <span class="ac">do</span></h2>
<ol class="steps">{steps}</ol>
<h2>What it <span class="ac">costs</span></h2>
{price_html()}
{res_block(["us-pet-hospice", "us-metal-buildings"], "Named in AI answers: <span class=\"ac\">real clients</span>")}
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
{cta(p['k'], 'business')}"""
    graph = [service_ld(url, "AI search optimization (GEO) for local businesses", p["answer"], "Generative engine optimization"), faq_ld(url, p["faq"])]
    return shell(p["slug"], p["title"], p["desc"], body, graph, "AI search optimization")

def build_ads(p):
    url = f"{SITE}/{p['slug']}"
    types = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in p["types"])
    steps = "".join(f"<li><b>{E(t)}</b>{E(d)}</li>" for t, d in p["steps"])
    body = f"""{h1(p['h1'], p['h1ac'])}
<p class="ans">{E(p['answer'])}</p>
<h2>The ads <span class="ac">we run</span></h2>
<div class="grid">{types}</div>
<h2>Ads or SEO <span class="ac">first?</span></h2>
<p>Ads bring calls fast, but they stop the day you stop paying. SEO is slower to start, then keeps bringing customers without a cost per click. Most small businesses do best with a small ads budget for calls now while <a href="/local-seo">local SEO</a> builds, and <a href="/ai-search-optimization">AI search</a> gets them named by ChatGPT too.</p>
<h2>What we <span class="ac">do</span></h2>
<ol class="steps">{steps}</ol>
{res_block(["us-remodeling-group"], "Leads from ads: <span class=\"ac\">a real client</span>")}
<h2>What it <span class="ac">costs</span></h2>
<p>The free check costs nothing. Ad management is priced after the check, based on how many campaigns you need. Your ad budget is paid straight to Google or Meta from your own account, so you always own the account and the data.</p>
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
{cta(p['k'], 'business')}"""
    graph = [service_ld(url, "Google Ads and Meta ads management for small businesses", p["answer"], "Pay-per-click advertising"), faq_ld(url, p["faq"])]
    return shell(p["slug"], p["title"], p["desc"], body, graph, "Google and Meta ads")

def _par(g): return next(i for i in INDUSTRIES if i["slug"] == g["parent"])

def also_html(g):
    """Hand-picked related guides for a guide (field "also" in content.py), so each new guide gets in-body links."""
    a = g.get("also")
    if not a: return ""
    return '<p class="also"><b>Related:</b> ' + "; ".join(f'<a href="{u}">{E(t)}</a>' for u, t in a) + ".</p>"

def build_guide(g):
    url = f"{SITE}/{g['slug']}"
    og_img = guide_img.make(g)
    # "items_raw" (optional): the same list with HTML bodies (links, <b>Fix:</b>) shown on the page; "items" still feeds the ItemList.
    items = "".join(f"<li><b>{E(t)}</b>{d}</li>" for t, d in g["items_raw"]) if g.get("items_raw") else "".join(f"<li><b>{E(t)}</b>{E(d)}</li>" for t, d in g["items"])
    groups = "".join(f'<h3>{E(n)}</h3><ul class="qs">{"".join(f"<li>{E(q)}</li>" for q in qs)}</ul>' for n, qs in g.get("groups", []))
    groups = f'<h2>The keywords, <span class="ac">by job</span></h2><div class="kw">{groups}</div><h2>How to <span class="ac">use them</span></h2>' if groups else ""
    sec = lambda k: "".join(f"<h2>{h}</h2>{b}" for h, b in g.get(k, ()))  # optional raw-HTML sections ("pre" after the answer, "post" after the list)
    body = f"""{h1(g['h1'], g['h1ac'])}
<p class="ans">{E(g['answer'])}</p>{g.get('top', '')}
{sec("pre")}
{groups}
{"" if groups else '<h2>' + g.get("list_h", 'The <span class="ac">list</span>') + '</h2>'}
<ol class="steps">{items}</ol>
{sec("post")}
{also_html(g)}
{g.get('src_html') or google_src(g.get('src', ()))}{g.get('after_src', '')}
<h2>Common <span class="ac">questions</span></h2>
{faq_html(g['faq'])}
{byline(g.get('date'))}
{(holiday_offer() + holiday_cluster(g["slug"])) if g.get("holiday") else cluster_html(g["parent"], g["slug"]) if g.get("parent") else ""}
{cta(_par(g)["k"], _par(g)["biz"]) if g.get("parent") else cta('other', 'business')}"""
    art = {"@type": "Article", "@id": url + "#article", "headline": g["title"].split(" | ")[0], "description": g["desc"],
           "author": FOUNDER, "publisher": ORG, "datePublished": g.get("date", TODAY), "dateModified": g.get("date", TODAY), "inLanguage": "en-US",
           "mainEntityOfPage": {"@id": url + "#page"}, "image": {"@type": "ImageObject", "url": SITE + og_img, "width": 1200, "height": 675}}
    graph = [art, faq_ld(url, g["faq"]),
             {"@type": "ItemList", "name": g["h1"] + " " + g["h1ac"], "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t} for i, (t, d) in enumerate(g["items"])]}]
    crumb = g["nav"] if g.get("holiday") else g["h1"].rstrip(":") if g.get("parent") else g["h1"] + " " + g["h1ac"]
    return shell(g["slug"], g["title"], g["desc"], body, graph, crumb, og_type="article", parent=g.get("parent"), og_img=og_img,
                 crumb_mid=(XH, "Christmas plan 2026") if g.get("holiday") else None)

def holiday_cluster(cur=None):
    li = "".join(f'<li><a href="/{g["slug"]}">{E(g["title"].split(" | ")[0])}</a></li>' for g in HOLIDAY_GUIDES if g["slug"] != cur)
    back = f'<li><a href="{XH}">Christmas marketing for small businesses: the full 2026 plan</a></li>' if cur else ""
    return f'<section class="clu"><h2>Christmas 2026 guides</h2><ul>{back}{li}</ul></section>'

def build_guides_hub():
    url = SITE + "/guides"
    groups = [("Christmas 2026", XH, HOLIDAY_GUIDES), ("Google Maps and local SEO", "/local-seo", GUIDES)]
    for ind in INDUSTRIES:
        gs = [g for g in CLUSTER_GUIDES if g.get("parent") == ind["slug"]]
        if gs: groups.append((ind["h1"], "/" + ind["slug"], gs))
    secs = "".join(f'<h2>{E(t)}</h2><div class="grid">' + "".join(f'<div class="card"><h3><a href="/{g["slug"]}">{E(g["title"].split(" | ")[0])}</a></h3><p>{E(g["desc"])}</p></div>' for g in gs) + "</div>" for t, u, gs in groups)
    body = f"""{h1("Free guides for", "US small business owners")}
<p class="ans">Plain-English guides to getting found on Google, Google Maps and ChatGPT, written for owners, not marketers. Pick your topic or your industry below, or <a href="/google-profile-score">score your Google profile in 2 minutes</a>. Short answers to single questions live on <a href="/blog">the blog</a>.</p>
{secs}
{cta('other', 'business')}"""
    graph = [{"@type": "CollectionPage", "@id": url + "#cp", "name": "Business Santa guides", "url": url, "hasPart": [{"@type": "Article", "headline": g["title"].split(" | ")[0], "url": SITE + "/" + g["slug"]} for g in ALLG]}]
    return shell("guides", "Free Local SEO Guides for US Small Businesses | Business Santa", "Free plain-English guides for US small business owners: Google Maps, Google Business Profile, ChatGPT and AI search, holiday marketing and industry guides.", body, graph, "Guides")

def holiday_offer():
    """Christmas 2026 offer, shown on the Christmas plan and the holiday guides until 10 Dec."""
    if TODAY > "2026-12-10": return ""
    items = ["Holiday hours set on your Google profile for Thanksgiving, Christmas and New Year",
             "Christmas offer posts and fresh photos added to your Google profile",
             "A ChatGPT check: what it says when people ask for a business like yours",
             "One-time price, no contract. Usually done in 3 to 7 days"]
    li = "".join(f"<li>{E(t)}</li>" for t in items)
    return (f'<section class="offer" id="offer" data-track="holiday-offer"><p class="ok">Christmas offer, until December 10</p>'
            f'<h2>Holiday Google tune-up <span>$149</span></h2><ul>{li}</ul>'
            f'<div class="row"><a class="btn" href="#check">Claim it with a free check</a><a class="btn wa" href="{WA_OFFER}" rel="noopener" data-wa="offer">Ask on WhatsApp</a></div><p class="ok" style="margin:14px 0 0;text-transform:none;letter-spacing:0">Know a small business that deserves it for free? <a href="/{NOMINATE['slug']}" style="color:#fff;text-decoration:underline">Nominate them for 12 Days of Business Santa</a></p></section>')

PARTNER = {"slug": "white-label-local-seo",
  "title": "White-Label Local SEO for US Agencies and Web Designers | Business Santa",
  "desc": "Your clients want Google Maps rankings, ChatGPT visibility and ads. We do the work behind your brand, you keep the client and the margin.",
  "faq": [("Will you ever contact my clients?", "No. We work behind your brand and talk only to you, unless you ask us to join a call."),
          ("Can the reports go out under my name?", "Yes. You get plain-English monthly reports you can send as your own."),
          ("How do you price partner work?", "We quote per client, so you can resell at your own price and keep a healthy margin. Ask us for a quote on your first client."),
          ("What can you take on?", "Google Business Profile and Google Maps work, local SEO, AI search visibility on ChatGPT, Perplexity and Google AI Overviews, and Google and Meta ads."),
          ("How do we start?", "Send us one client's business below. We send you a free check you can share with them, and you decide from there.")]}

NOMINATE = {"slug": "12-days-of-business-santa",
  "title": "12 Days of Business Santa: Nominate a US Small Business | Business Santa",
  "desc": "From December 1 to 12, Business Santa gives one US small business a day a free Holiday Google tune-up. Nominate a local business you love.",
  "faq": [("Who can be nominated?", "Independent US small businesses with a Google Business Profile: shops, restaurants, salons, contractors, clinics and other local services. Owners can nominate themselves too."),
          ("How are the 12 businesses picked?", "Our team picks one business a day from December 1 to 12, based on the story in the nomination and how much a tune-up would help them before Christmas. It is not a lottery and there is nothing to buy."),
          ("What does the winner get?", "A free Holiday Google tune-up: holiday hours set on their Google profile, Christmas posts and fresh photos, and a ChatGPT check of what it says about businesses like theirs."),
          ("Will you need passwords?", "No. The owner adds us as a manager on their own Google profile and can remove us any time. We never ask for passwords."),
          ("Is my email shared?", "No. We only use your details to tell you if the business you nominated is picked. The owner's contact details come from their public business listing.")]}

def build_nominate():
    p = NOMINATE; url = SITE + "/" + p["slug"]
    gets = ["Holiday hours set on Google for Christmas Eve, Christmas Day and New Year", "Christmas posts and fresh photos on their Google profile",
            "A ChatGPT check: what it says when people ask for a business like theirs", "A before and after they can share with their customers"]
    how = [("1. Nominate", "Tell us the business, the city and why you love them. Takes a minute."),
           ("2. We pick 12", "One business a day, December 1 to 12, chosen by our team."),
           ("3. We do the work", "A free Holiday Google tune-up, done with the owner's OK."),
           ("4. We celebrate them", "Each winner is featured on our Instagram, Facebook and YouTube.")]
    hc = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in how)
    li = "".join(f"<li>{E(t)}</li>" for t in gets)
    form = ('<section class="lead-f" id="nominate" data-track="nominate"><h2>Nominate a <span class="ac">small business</span></h2>'
            '<p>Your barber, the bakery on the corner, the plumber who saved your Christmas. Who deserves a little help from Santa?</p>'
            '<form id="nf" novalidate><label>Business name<input id="nfB" autocomplete="organization" required></label>'
            '<label>City and state<input id="nfC" autocomplete="address-level2" placeholder="Austin, TX" required></label>'
            '<label class="full">Why do you love them?<textarea id="nfW" rows="3" maxlength="600" placeholder="They opened during the storm and fixed our heater on Christmas Eve."></textarea></label>'
            '<label>Your name<input id="nfN" autocomplete="name" required></label><label>Your email<input id="nfE" type="email" inputmode="email" autocomplete="email" required></label>'
            '<label class="full ck"><input id="nfO" type="checkbox"> I own or run this business</label>'
            '<div class="err full" id="nfErr" role="alert"></div><button class="btn full" type="submit" id="nfS">Send my nomination</button>'
            '<p class="priv full">We only use your details to tell you if they are picked. <a href="/privacy">Privacy policy</a></p></form>'
            '<div class="done" id="nfD" role="status"><b>Thank you, nomination received!</b> Share this page so more people can nominate the businesses they love.</div></section>')
    js = r"""<script>(function(){var f=document.getElementById('nf');if(!f)return;var $=function(i){return document.getElementById(i)};
f.addEventListener('submit',function(e){e.preventDefault();var b=$('nfB').value.trim(),c=$('nfC').value.trim(),n=$('nfN').value.trim(),m=$('nfE').value.trim(),w=$('nfW').value.trim(),o=$('nfO').checked,er=$('nfErr'),btn=$('nfS');
if(!b){er.textContent='Add the business name.';$('nfB').focus();return}if(!c){er.textContent='Add the city and state.';$('nfC').focus();return}
if(!n){er.textContent='Add your name.';$('nfN').focus();return}if(!/^\S+@\S+\.\S+$/.test(m)){er.textContent='Add an email so we can tell you if they are picked.';$('nfE').focus();return}
er.textContent='';btn.disabled=true;btn.textContent='Sending...';var B=window.BST||{};
fetch('https://formsubmit.co/ajax/seo%40businesssanta.com',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({_subject:'12 Days nomination: '+b+' ('+c+')',_template:'box',_captcha:'false',_replyto:m,business_name:b,city:c,why:w,nominator:n,email:m,owner:o?'Yes, owner':'No',came_from:B.sourceText?B.sourceText():'',page:location.href})})
.then(function(r){return r.json().catch(function(){return{}}).then(function(j){if(!r.ok||String(j.success)==='false')throw 0})})
.then(function(){try{B.lead&&B.lead({content_name:'12 Days nomination',method:'Nomination form'},{email:m,city:c})}catch(x){}f.style.display='none';$('nfD').style.display='block'})
.catch(function(){btn.disabled=false;btn.textContent='Send my nomination';er.innerHTML='That did not go through. Email us at <a href="mailto:seo@businesssanta.com">seo@businesssanta.com</a>.'})})})();</script>"""
    body = f"""{h1("12 Days of Business Santa", "nominate a business you love")}
<p class="ans">From December 1 to 12, Business Santa gives one US small business a day a free Holiday Google tune-up, so holiday shoppers find them on Google Maps and ChatGPT. Nominate a local business you love, or your own.</p>
<section class="offer" data-track="12days-gift"><p class="ok">The gift, for 12 small businesses</p><h2>A free Holiday Google <span>tune-up</span></h2><ul>{li}</ul>
<div class="row"><a class="btn" href="#nominate">Nominate a business</a></div></section>
<p>Planning your own December offers? Pick two or three from our <a href="/guides/christmas-promotion-ideas-for-small-business">Christmas promotion ideas for December</a>, dated to each week up to Christmas Eve.</p>
<h2>How it <span class="ac">works</span></h2>
<div class="grid">{hc}</div>
<h2>The <span class="ac">12 days</span></h2>
<p>One small business a day, December 1 to 12. Each winner appears here on their day.</p>
<ol class="days" aria-label="The 12 days of Business Santa"><li data-day="1"><b>1</b><span>Dec 1</span><em>Gift waiting</em></li><li data-day="2"><b>2</b><span>Dec 2</span><em>Gift waiting</em></li><li data-day="3"><b>3</b><span>Dec 3</span><em>Gift waiting</em></li><li data-day="4"><b>4</b><span>Dec 4</span><em>Gift waiting</em></li><li data-day="5"><b>5</b><span>Dec 5</span><em>Gift waiting</em></li><li data-day="6"><b>6</b><span>Dec 6</span><em>Gift waiting</em></li><li data-day="7"><b>7</b><span>Dec 7</span><em>Gift waiting</em></li><li data-day="8"><b>8</b><span>Dec 8</span><em>Gift waiting</em></li><li data-day="9"><b>9</b><span>Dec 9</span><em>Gift waiting</em></li><li data-day="10"><b>10</b><span>Dec 10</span><em>Gift waiting</em></li><li data-day="11"><b>11</b><span>Dec 11</span><em>Gift waiting</em></li><li data-day="12"><b>12</b><span>Dec 12</span><em>Gift waiting</em></li></ol>
<h2>One Google fix a day, <span class="ac">for every business</span></h2>
<p>Not picked? Each of the 12 days also brings one holiday Google fix any US small business can do itself in a few minutes, posted on our Instagram, Facebook and YouTube. Here are the fixes so far:</p>
<ol class="steps"><li><b>Dec 1: set Christmas hours as Special hours.</b>Christmas Eve, Christmas Day and New Year's Day go in Special hours, not Temporarily closed. <a href="/guides/holiday-hours-on-google">How to set holiday hours on Google</a>.</li>
<li><b>Dec 2: put your Christmas deal in an Offer post.</b>A title, a start date and an end date, and Google adds a View offer button on Search and Maps. <a href="/guides/christmas-google-business-profile-posts#offer-post">How to add an Offer post</a>.</li>
<li><b>Dec 3: make sure shoppers can find you on Maps.</b>Search your business name and city on Google Maps. Not there? Google says only verified businesses show, new ones can take up to a month and edits up to 3 days. <a href="/guides/why-my-business-is-not-on-google-maps">Business not showing on Google Maps: 10 fixes</a>.</li>
<li><b>Dec 4: get ready for Google Maps to call you.</b>Since November 16, 2026, Ask Maps can look for open slots and call US beauty, pet care, auto and home repair businesses. Answer in business hours and keep your hours and booking link right. <a href="/guides/google-ask-maps-calling-your-business">Is Google Maps calling your business? 5 checks</a>.</li>
<li><b>Dec 5: a fake 1-star review before Christmas?</b>Report it in Google's Reviews Management Tool under the policy it breaks, appeal once if Google says no, and reply calmly while you wait. <a href="/guides/remove-fake-google-reviews">How to remove a fake Google review</a>.</li>
<li><b>Dec 6: set your Christmas hours on Apple Maps too.</b>iPhone users see Apple Maps. In Apple Business Connect, add Temporary hours with a start and end date, and enter only the hours you are open. <a href="/guides/holiday-hours-on-google">Holiday hours on Google and Apple Maps</a>.</li>
<li><b>Dec 7: show Google the towns you really serve.</b>Roofers, plumbers and other trades that drive to the customer can set up to 20 service areas, within about 2 hours of driving. <a href="/guides/google-business-profile-for-roofers#service-area">How to set your service area on Google</a>.</li>
<li><b>Dec 8: make the Book button land on your real calendar.</b>Salons, spas and other appointment businesses now choose which booking partners show on Google. Turn off the ones you do not use. <a href="/guides/google-business-profile-for-salons#booking-buttons">How to choose your booking buttons on Google</a>.</li>
<li><b>Dec 9: open, but Google says closed?</b>Search your business on Google Maps from a phone. If it says closed, reopen it in your profile under Edit profile, then Hours, and post a fresh Update. <a href="/guides/google-business-profile-marked-closed#wrongly-closed">What to do when Google shows you closed</a>.</li>
<li><b>Dec 10: address right, but the pin in the wrong place?</b>Customers follow the pin, not the address line. In your profile choose Edit profile, then Location, then Adjust, and drag the pin onto your door. <a href="/guides/wrong-location-on-google-maps#wrong-pin">How to move your Google Maps pin</a>. December 10 is also the last day of the <a href="{XH}#offer">$149 Holiday Google tune-up</a>.</li>
<li><b>Dec 11: last day to order for Christmas? Post it on Google.</b>Shoppers want one date. Add an Update post with your last order date (for USPS Ground Advantage, order by December 16 to ship by December 17) and your pickup hours. <a href="/guides/christmas-promotion-ideas-for-small-business#last-order-date">How to post your last order date</a>.</li>
<li><b>Dec 12: too late to ship? Offer pickup on Google.</b>After the last ship dates pass, pickup is how a gift still makes Christmas. In your Business Profile, choose Edit profile, then More, find curbside pickup if your category offers it, select Yes and Save. <a href="/guides/last-minute-christmas-marketing#pickup">How to show pickup on Google</a>.</li></ol>
{form}
<div class="mid"><p>Own a small business? Write to Santa yourself and get a free check.</p><a class="btn" href="/dear-business-santa">Send my wish</a></div>
<div class="mid"><p>Looking for ideas? See the businesses already on Business Santa's Nice List.</p><a class="btn" href="/nice-list">See the Nice List</a></div>
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
<div class="mid"><p>Not nominated, but want it before Christmas? The same tune-up is $149 until December 10.</p><a class="btn" href="{XH}#offer">See the Christmas offer</a></div>
{byline()}{js}"""
    ev = {"@type": "Event", "@id": url + "#event", "name": "12 Days of Business Santa", "description": p["desc"], "startDate": "2026-12-01", "endDate": "2026-12-12",
          "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
          "location": {"@type": "VirtualLocation", "url": url}, "organizer": ORG, "isAccessibleForFree": True}
    # 12-day reveal calendar (first added to the built page on 23 Nov 2026, ported to the source on 24 Nov 2026 so builds keep it)
    _out = shell(p["slug"], p["title"], p["desc"], body, [ev, faq_ld(url, p["faq"])], "12 Days of Business Santa", og_img="/assets/img/og-12-days.jpg")
    _t = "@media(max-width:600px){.tbl td:first-child{white-space:normal}}</style>"
    return _out.replace(_t, _t[:-len("</style>")] + DAYS_CSS + "\n</style>", 1)

DAYS_CSS = '.days{list-style:none;margin:18px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}@media(min-width:760px){.days{grid-template-columns:repeat(6,minmax(0,1fr))}}.days li{padding:14px 10px;border-radius:16px;background:#fff;box-shadow:0 0 0 1px var(--line);text-align:center;min-height:96px;display:flex;flex-direction:column;justify-content:center;gap:2px}.days li b{font:800 1.6rem/1.1 var(--fh);color:var(--ink)}.days li span{font-size:.8rem;color:var(--mut)}.days li em{font-style:normal;font-size:.78rem;color:var(--yd);font-weight:700;margin-top:4px}.days li.won{background:var(--navy);box-shadow:none}.days li.won b{color:#fff}.days li.won span{color:#cbd5e1}.days li.won em{color:var(--y)}'

WISH = {"slug": "dear-business-santa",
  "title": "Dear Business Santa: Send Your Small Business Wish | Business Santa",
  "desc": "Tell Business Santa what you wish Google, Google Maps or ChatGPT did for your small business this Christmas. A real person replies with a free check.",
  "faq": [("What happens after I send my wish?", "A real person on our team looks at how your business shows up on Google, Google Maps and ChatGPT and replies by email with a short plain-English check and your top 3 fixes. It is free and there is nothing to buy."),
          ("What kind of wish can I send?", "Anything about being found online: more calls from Google Maps, showing up when people ask ChatGPT, getting holiday hours right, a profile marked closed, missing reviews or a wrong pin on the map."),
          ("Is this the same as the 12 Days of Business Santa?", "No, but it helps. Every wish from a US small business is also considered for the 12 Days of Business Santa, when we give one business a day a free Holiday Google tune-up from December 1 to 12."),
          ("Will you need passwords?", "No. We never ask for passwords. To check your profile we only look at what the public sees."),
          ("Is my email shared?", "No. We only use your details to reply to your wish. You can ask us to delete them any time.")]}

def build_wish():
    p = WISH; url = SITE + "/" + p["slug"]
    ideas = [("More calls from Google Maps", "You want to show up in the map pack when people nearby search for what you do."),
             ("Found on ChatGPT", "You want AI assistants to name your business when people ask for one like yours."),
             ("Holiday hours that are right", "You want Google to show the right hours on Thanksgiving, Christmas Eve and New Year."),
             ("A problem fixed", "Your profile says closed, reviews went missing, or the pin is in the wrong place.")]
    ic = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in ideas)
    form = ('<section class="lead-f" id="wish" data-track="wish"><h2>Dear Business Santa, <span class="ac">I wish...</span></h2>'
            '<p>Tell us in your own words what you wish for your business this Christmas. A real person reads every wish and replies with a free check.</p>'
            '<form id="wf" novalidate><label class="full">Your wish<textarea id="wfW" rows="4" maxlength="800" placeholder="I wish more people in town found my bakery on Google Maps before Christmas." required></textarea></label>'
            '<label>Business name<input id="wfB" autocomplete="organization" required></label>'
            '<label>City and state<input id="wfC" autocomplete="address-level2" placeholder="Austin, TX" required></label>'
            '<label>Your name<input id="wfN" autocomplete="name" required></label><label>Your email<input id="wfE" type="email" inputmode="email" autocomplete="email" required></label>'
            '<label class="full">Website or Google profile link <small>(optional)</small><input id="wfS" inputmode="url" autocomplete="url"></label>'
            '<div class="err full" id="wfErr" role="alert"></div><button class="btn full" type="submit" id="wfX">Send my wish to Santa</button>'
            '<p class="priv full">We only use your details to reply to your wish. <a href="/privacy">Privacy policy</a></p></form>'
            '<div class="done" id="wfD" role="status"><b>Your wish is on its way to Santa!</b> A real person on our team will reply by email with your free check. It is also in the running for the 12 Days of Business Santa.</div></section>')
    js = r"""<script>(function(){var f=document.getElementById('wf');if(!f)return;var $=function(i){return document.getElementById(i)};
f.addEventListener('submit',function(e){e.preventDefault();var w=$('wfW').value.trim(),b=$('wfB').value.trim(),c=$('wfC').value.trim(),n=$('wfN').value.trim(),m=$('wfE').value.trim(),s=$('wfS').value.trim(),er=$('wfErr'),btn=$('wfX');
if(!w){er.textContent='Write your wish first.';$('wfW').focus();return}if(!b){er.textContent='Add the business name.';$('wfB').focus();return}if(!c){er.textContent='Add the city and state.';$('wfC').focus();return}
if(!n){er.textContent='Add your name.';$('wfN').focus();return}if(!/^\S+@\S+\.\S+$/.test(m)){er.textContent='Add an email so we can reply to your wish.';$('wfE').focus();return}
er.textContent='';btn.disabled=true;btn.textContent='Sending...';var B=window.BST||{};
fetch('https://formsubmit.co/ajax/seo%40businesssanta.com',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({_subject:'Dear Business Santa wish: '+b+' ('+c+')',_template:'box',_captcha:'false',_replyto:m,wish:w,business_name:b,city:c,name:n,email:m,website:s,came_from:B.sourceText?B.sourceText():'',page:location.href})})
.then(function(r){return r.json().catch(function(){return{}}).then(function(j){if(!r.ok||String(j.success)==='false')throw 0})})
.then(function(){try{B.lead&&B.lead({content_name:'Dear Business Santa wish',method:'Wish form'},{email:m,city:c})}catch(x){}f.style.display='none';$('wfD').style.display='block'})
.catch(function(){btn.disabled=false;btn.textContent='Send my wish to Santa';er.innerHTML='That did not go through. Email us at <a href="mailto:seo@businesssanta.com">seo@businesssanta.com</a>.'})})})();</script>"""
    body = f"""{h1("Dear Business Santa", "what do you wish for your business?")}
<p class="ans">Every US small business owner gets one wish this Christmas. Tell Business Santa what you wish Google, Google Maps or ChatGPT did for your business, and a real person on our team replies with a free check and your top 3 fixes.</p>
{form}
<h2>Wishes we <span class="ac">can help with</span></h2>
<div class="grid">{ic}</div>
<div class="mid"><p>See which US small businesses made Business Santa's Nice List this week.</p><a class="btn" href="/nice-list">See the Nice List</a></div>
<div class="mid"><p>Know another small business that deserves a free tune-up? From December 1 to 12 we give one away every day.</p><a class="btn" href="/{NOMINATE['slug']}">Nominate a business</a></div>
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
<div class="mid"><p>Want it done before Christmas? The Holiday Google tune-up is $149 until December 10.</p><a class="btn" href="{XH}#offer">See the Christmas offer</a></div>
{byline()}{js}"""
    return shell(p["slug"], p["title"], p["desc"], body, [faq_ld(url, p["faq"])], "Dear Business Santa")

NICE = {"slug": "nice-list",
  "title": "Business Santa's Nice List 2026: US Small Businesses Doing Google Right",
  "desc": "10 US small businesses whose Google profiles help customers find them, checked on Google on Nov 19, 2026: strong ratings, real reviews, hours and a website.",
  "checked": "November 19, 2026",
  "list": [("Austin's Greatest Plumbing", "Plumber", "Austin, TX", "plumber", 5.0, 355, 4),
           ("BenjaminBL Plumbing", "Plumber", "Austin, TX", "plumber", 4.9, 287, 5),
           ("We Plumb LLC", "Plumber", "Austin, TX", "plumber", 4.9, 192, 1),
           ("Seedo's Levantine Bakery", "Restaurant", "Chicago, IL", "bakery", 4.9, 228, 9),
           ("Wake N Bakery Chicago Downtown", "Coffee shop", "Chicago, IL", "bakery", 4.9, 1999, 6),
           ("D'Amato's Bakery", "Bakery", "Chicago, IL", "bakery", 4.6, 1838, 20),
           ("Amore Fiori Flowers and Gifts", "Florist", "Denver, CO", "florist", 4.9, 557, 13),
           ("Babylon Floral", "Florist", "Denver, CO", "florist", 4.9, 200, 6),
           ("Reeis Air Conditioning, Plumbing & Electrical", "HVAC contractor", "Phoenix, AZ", "hvac", 4.9, 1894, 3),
           ("Benefit Air Conditioning", "HVAC contractor", "Phoenix, AZ", "hvac", 4.9, 762, 10)],
  "faq": [("How are businesses picked for the Nice List?", "We check Google's local results for a trade in a US city and pick local businesses that show up in the top 20, have a rating of 4.6 or higher, at least 150 reviews, opening hours on their profile and a website linked. Every figure on this page is dated."),
          ("Did any business pay to be on the list?", "No. Nobody paid or asked to be listed, and none of them is a Business Santa client. The list only celebrates what they already do well."),
          ("Is there a naughty list?", "Never. Business Santa only names businesses for good reasons. If a profile needs work, we tell the owner privately in a free check."),
          ("Can I suggest a business for next week?", "Yes. Send a Dear Business Santa wish for your own business, or nominate another one for the 12 Days of Business Santa. We add new names every week until Christmas."),
          ("My business is listed and I want it removed or corrected.", "Email seo@businesssanta.com and we will update or remove it the same day.")]}

def build_nice():
    p = NICE; url = SITE + "/" + p["slug"]
    def _rv(n): return f"{n:,}"
    rows = "".join(f'<tr><td><b>{E(n)}</b></td><td>{E(t)}, {E(c)}</td><td>{r:.1f} ★</td><td>{_rv(v)}</td><td>#{pos} for “{E(q)}”</td></tr>' for n, t, c, q, r, v, pos in p["list"])
    why = [("Found where customers look", "Each one shows up in Google's top 20 local results for its trade in its own city, the list people see on Google Maps."),
           ("A strong rating", "Every business here holds 4.6 stars or more on Google, across hundreds or thousands of reviews."),
           ("Real reviews, kept coming", "Between them they have over 8,000 Google reviews, the proof new customers read before they call."),
           ("A complete profile", "Opening hours are on the profile and the website is linked, so customers can check and click before they drive over.")]
    wc = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in why)
    tips = [("Set your holiday hours now", "Add Thanksgiving, Christmas Eve, Christmas Day and New Year hours on your Google profile before the day, so Google does not guess.", "/guides/holiday-hours-on-google"),
            ("Ask every customer for a review", "Ask in person or by text right after a good job, with your direct review link. Never pay or offer anything for it.", "/guides/google-business-profile-checklist"),
            ("Link your website and keep it current", "A linked website with your hours, services and city on it helps Google and ChatGPT trust what your profile says.", "/guides/get-found-on-chatgpt-by-holiday-shoppers"),
            ("Check what customers see", "Search your trade and city on Google Maps from a phone, the way a customer does, and fix anything that looks wrong.", "/google-profile-score")]
    tc = "".join(f'<div class="card"><h3><a href="{u}">{E(t)}</a></h3><p>{E(d)}</p></div>' for t, d, u in tips)
    body = f"""{h1("Business Santa's Nice List", "US businesses doing Google right")}
<p class="ans">Business Santa's Nice List celebrates US small businesses whose Google profiles make them easy to find. Each business below showed up in Google's local results for its trade and city when we checked on {p['checked']}, with a rating of 4.6 or higher, at least 150 reviews, opening hours and a website on its profile. The list is positive only: no business is ever called naughty.</p>
<h2>The Nice List, <span class="ac">week 1</span></h2>
<div class="tbl" data-track="nice-list"><table><thead><tr><th>Business</th><th>Google category and city</th><th>Google rating</th><th>Reviews</th><th>Google local position</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="src">Source: Google local results, checked {p['checked']} for each trade in each city. Ratings, review counts and positions change every day and depend on where the search is made.</p>
<h2>Why they made <span class="ac">the list</span></h2>
<div class="grid">{wc}</div>
<div class="mid" data-track="nice-wish"><p>Want to know if your business would make the list? Send Santa your wish and get a free check.</p><a class="btn" href="/dear-business-santa">Send my wish</a></div>
<h2>What every owner <span class="ac">can copy</span></h2>
<div class="grid">{tc}</div>
<div class="mid"><p>Know a small business that deserves a free Holiday Google tune-up? From December 1 to 12 we give one away every day.</p><a class="btn" href="/{NOMINATE['slug']}">Nominate a business</a></div>
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
<div class="mid"><p>Want your own profile in this shape before Christmas? The Holiday Google tune-up is $149 until December 10.</p><a class="btn" href="{XH}#offer">See the Christmas offer</a></div>
{byline()}"""
    il = {"@type": "ItemList", "@id": url + "#list", "name": "Business Santa's Nice List, week 1 (" + p["checked"] + ")",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "LocalBusiness", "name": n, "address": {"@type": "PostalAddress", "addressLocality": c.split(", ")[0], "addressRegion": c.split(", ")[1], "addressCountry": "US"}}} for i, (n, t, c, q, r, v, pos) in enumerate(p["list"])]}
    return shell(p["slug"], p["title"], p["desc"], body, [il, faq_ld(url, p["faq"])], "Business Santa's Nice List")

SCORE = {"slug": "google-profile-score",
  "title": "Free Google Business Profile Score: Check Yours in 2 Minutes | Business Santa",
  "desc": "Answer 12 quick yes or no questions and get a score out of 100 for your Google Business Profile, plus the exact fixes to make first. Free, no sign-up.",
  "faq": [("Is this an official Google score?", "No. It is our own self check, built on what Google says matters for local ranking: relevance, distance and prominence. It shows the gaps you can fix yourself."),
          ("Do I need to sign up?", "No. You get your score and your fixes on the page right away. Leave your details only if you want a person on our team to check your profile for you."),
          ("Why does ChatGPT matter for a Google profile?", "More people now ask AI assistants for a local business. Those answers lean on the same public facts: your profile, your reviews and your website. A complete profile helps in both places."),
          ("What score is good?", "85 or more means your basics are strong. Between 60 and 84 there are gaps that cost you calls. Under 60, fix the items marked first before spending on ads."),
          ("Will my answers be saved?", "No. Your answers stay in your browser and are not sent anywhere unless you send us the free check form.")]}

def build_score():
    p = SCORE; url = SITE + "/" + p["slug"]
    types = [("plumbing", "Plumber", "Plumber", "plumber"), ("roofing", "Roofer", "Roofing contractor", "roofer"), ("hvac", "HVAC company", "HVAC contractor", "HVAC company"), ("dental", "Dentist", "Cosmetic dentist", "dentist"),
             ("law", "Law firm", "Personal injury attorney", "lawyer"), ("restaurant", "Restaurant", "Italian restaurant", "restaurant"), ("salon", "Salon or spa", "Hair salon", "salon"),
             ("store", "Store or boutique", "Gift shop", "store"), ("other", "Something else", "Bakery", "business like yours")]
    opts = "".join(f'<option value="{k}" data-cat="{E(c)}" data-one="{E(o)}">{E(n)}</option>' for k, n, c, o in types)
    qs = [(12, "Your Google profile is verified.", "Verify your profile first, so you can fully manage it and edit every detail yourself."),
          (10, "Your primary category is the most specific one, like <i class=sc-cat>Plumber</i>.", "Change your primary category to the most specific match, like <i class=sc-cat>Plumber</i>. It is the strongest relevance signal you control."),
          (8, "Every service you offer is listed on the profile.", "Add every service you offer, in the words customers use to search."),
          (6, "Your description says what you do and the areas you serve.", "Rewrite your description in plain words: what you do, who for, and the areas you serve."),
          (10, "Hours are correct, and holiday hours are set for Thanksgiving, Christmas and New Year.", "Set special hours for every holiday. Wrong hours cost visits and bring bad reviews."),
          (8, "Your business name, phone and address or area match your website exactly.", "Make your name, phone and address or service area match exactly on your website and every listing."),
          (6, "The website link goes to a working page about this business.", "Point your website link to a fast, working page about this location or service."),
          (10, "You got at least one new Google review in the last month.", "Ask happy customers for a review every week. Steady new reviews help prominence."),
          (8, "You reply to every review, good and bad.", "Reply to every review, kindly and briefly, including the bad ones."),
          (8, "You added new photos in the last 30 days.", "Add real photos every month: your work, your team, your place."),
          (6, "You published a Google post in the last 7 days.", "Publish a short post every week: an offer, an update or a recent job."),
          (8, "When you ask ChatGPT for the best <i class=sc-one>plumber</i> in your city, it names you.", "ChatGPT does not name you yet. This needs a complete profile, reviews and pages that answer what people ask.")]
    rows = "".join(f'<li data-w="{w}" data-fix="{E(f)}"><span>{q}</span><div class="yn"><button type="button" data-v="1">Yes</button><button type="button" data-v="0">No</button></div></li>' for w, q, f in qs)
    tool = (f'<section class="sct" id="score" data-track="score-tool"><label class="sct-t">My business is a<select id="scT">{opts}</select></label>'
            f'<ol class="scq" id="scQ">{rows}</ol><p class="err" id="scErr" role="alert"></p><button class="btn" type="button" id="scGo">Show my score</button>'
            '<div class="scr" id="scR" role="status" aria-live="polite"><div class="scn"><b id="scN">0</b><span>out of 100</span></div><div><h3 id="scL"></h3><p id="scM"></p></div>'
            '<ol class="scf" id="scF"></ol><div class="row"><a class="btn" href="#check">Get a free check from a person</a></div>'
            '<p class="shr">Share the tool: <a id="shF" rel="noopener" target="_blank">Facebook</a> <a id="shX" rel="noopener" target="_blank">X</a> <a id="shL" rel="noopener" target="_blank">LinkedIn</a> <button type="button" id="shC">Copy link</button></p></div></section>')
    js = r"""<script>(function(){var $=function(i){return document.getElementById(i)},Q=$('scQ'),T=$('scT');if(!Q)return;var U=location.origin+location.pathname;
function ty(){var o=T.options[T.selectedIndex];[].forEach.call(document.querySelectorAll('.sc-cat'),function(e){e.textContent=o.dataset.cat});[].forEach.call(document.querySelectorAll('.sc-one'),function(e){e.textContent=o.dataset.one});try{window.BST&&BST.type(T.value)}catch(x){}}
T.addEventListener('change',ty);try{var k=new URLSearchParams(location.search).get('type');if(k&&T.querySelector('[value="'+k+'"]')){T.value=k}}catch(x){}ty();
Q.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var li=b.closest('li');li.dataset.a=b.dataset.v;[].forEach.call(li.querySelectorAll('button'),function(x){x.classList.toggle('on',x===b)})});
$('scGo').addEventListener('click',function(){var L=Q.querySelectorAll('li'),s=0,f=[],miss=0;[].forEach.call(L,function(li){if(li.dataset.a==null){miss++;return}if(li.dataset.a==='1')s+=+li.dataset.w;else f.push([+li.dataset.w,li.dataset.fix,li])});
if(miss){$('scErr').textContent='Answer all 12 questions to see your score ('+miss+' left).';return}$('scErr').textContent='';
f.sort(function(a,b){return b[0]-a[0]});var cat=T.options[T.selectedIndex].dataset.cat;$('scF').innerHTML='';f.forEach(function(x,i){var li=document.createElement('li');li.textContent=x[1].replace(/<[^>]+>/g,'').replace('Plumber',cat);if(i<3)li.className='top';$('scF').appendChild(li)});
$('scN').textContent=s;$('scL').textContent=s>=85?'Strong basics':s>=60?'Good, with gaps that cost calls':'Big gaps. Fix these first';
$('scM').textContent=f.length?'Your fixes, most important first. The top 3 are marked.':'Every basic is in place. A person on our team can look for what is left.';
var t=encodeURIComponent('My Google Business Profile scored '+s+'/100 on the free Business Santa check. Check yours in 2 minutes:'),u=encodeURIComponent(U);
$('shF').href='https://www.facebook.com/sharer/sharer.php?u='+u;$('shX').href='https://twitter.com/intent/tweet?text='+t+'&url='+u;$('shL').href='https://www.linkedin.com/sharing/share-offsite/?url='+u;
var r=$('scR');r.classList.add('on');r.scrollIntoView({behavior:'smooth',block:'start'});try{window.BST&&BST.event('profile_score',{score:s,business_type:T.value})}catch(x){}});
$('shC').addEventListener('click',function(){var b=this;try{navigator.clipboard.writeText(U).then(function(){b.textContent='Link copied'})}catch(x){}});})();</script>"""
    body = f"""{h1("Free Google profile score", "check yours in 2 minutes")}
<p class="ans">Answer 12 yes or no questions about your Google Business Profile. You get a score out of 100 and your fixes in order, right on this page. No sign-up, and your answers are not sent anywhere.</p>
{tool}
{google_src()}
<h2>What the score <span class="ac">is based on</span></h2>
<div class="grid"><div class="card"><h3>Relevance</h3><p>Does your profile match what people search? Category, services and description carry most of it.</p></div>
<div class="card"><h3>Prominence</h3><p>How well known and active you look: reviews, replies, photos and posts.</p></div>
<div class="card"><h3>Trust</h3><p>A verified profile with correct hours and the same details everywhere.</p></div>
<div class="card"><h3>AI answers</h3><p>Whether ChatGPT names you when people ask for a business like yours.</p></div></div>
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
{byline()}
{cta('other', 'business')}{js}"""
    app = {"@type": "WebApplication", "@id": url + "#app", "name": "Google Business Profile Score", "url": url, "applicationCategory": "BusinessApplication",
           "operatingSystem": "Any", "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True,
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "provider": ORG, "description": p["desc"]}
    return shell(p["slug"], p["title"], p["desc"], body, [app, faq_ld(url, p["faq"])], "Google profile score")

def build_partners():
    p = PARTNER; url = SITE + "/" + p["slug"]
    what = [("Google Maps and Business Profile", "Categories, services, photos, posts, reviews and holiday hours, so your clients show up in the map results that get the calls."),
            ("Local SEO", "Service and city pages, technical fixes, links and content on the client's site, done every month."),
            ("AI search (GEO)", "Getting your clients named when people ask ChatGPT, Perplexity or Google AI for a business like theirs."),
            ("Google and Meta ads", "Fast leads while SEO builds, set up and managed for your clients.")]
    how = [("1. Send us one client", "Their business name, city and website. Nothing to sign."),
           ("2. Get a free check", "We send a plain-English check of how they show up on Google, Google Maps and ChatGPT, ready to share."),
           ("3. You set the price", "We quote you per client. You sell it as your own service."),
           ("4. We do the work", "Monthly work and a report you can send under your brand. You stay the client's only contact.")]
    wc = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in what)
    hc = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in how)
    body = f"""{h1("White-label local SEO", "for US agencies and web designers")}
<p class="ans">Your clients ask for Google Maps rankings, ChatGPT visibility and ads. We do the work behind your brand, you keep the client and the margin.</p>
<h2>What we do <span class="ac">under your brand</span></h2>
<div class="grid">{wc}</div>
<h2>How it <span class="ac">works</span></h2>
<div class="grid">{hc}</div>
<div class="mid"><p>You stay the face, we stay out of sight. Your client never hears our name unless you want them to.</p><a class="btn" href="#check">Send us one client</a></div>
{res_block(["us-pet-hospice", "us-hvac-durham", "us-metal-buildings", "us-remodeling-group"], head="Work we have done <span class=\"ac\">for US businesses</span>")}
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
{byline()}
{cta('other', 'client')}"""
    svc = {"@type": "Service", "@id": url + "#service", "name": "White-label local SEO for agencies", "serviceType": "White-label local SEO, AI search and ads",
           "provider": ORG, "areaServed": {"@type": "Country", "name": "United States"}, "url": url}
    return shell(p["slug"], p["title"], p["desc"], body, [svc, faq_ld(url, p["faq"])], "White-label for agencies")

def build_holiday_hub(p):
    url = SITE + XH
    rows = "".join(f"<tr><td><b>{E(d)}</b></td><td>{E(n)}</td><td>{E(w)}</td></tr>" for d, n, w in p["dates"])
    weeks = "".join(f'<div class="card"><h3>{E(t)}: {E(k)}</h3><p>{E(d)}</p></div>' for t, k, d in p["weeks"])
    gl = "".join(f'<div class="card"><h3><a href="/{g["slug"]}">{E(g["nav"])}</a></h3><p>{E(g["desc"])}</p></div>' for g in HOLIDAY_GUIDES)
    body = f"""{h1(p['h1'], p['h1ac'])}
<p class="ans">{E(p['answer'])}</p>
{holiday_offer()}
<div class="mid" data-track="wish-hub"><p>Dear Business Santa: tell us what you wish for your business this Christmas, and a real person replies with a free check.</p><a class="btn" href="/dear-business-santa">Send my wish</a></div>
<div class="mid" data-track="nice-hub"><p>Business Santa's Nice List: 10 US small businesses doing Google right this Christmas, each checked on Google on November 19, 2026.</p><a class="btn" href="/nice-list">See the Nice List</a></div>
<h2>The dates that <span class="ac">matter in 2026</span></h2>
<div class="tbl"><table><thead><tr><th>Date</th><th>Day</th><th>Have this ready</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Week by week, <span class="ac">from now to New Year</span></h2>
<div class="grid">{weeks}</div>
{p.get('top', '')}
<div class="mid"><p>Not sure what Google and ChatGPT show about you right now?</p><a class="btn" href="#check">Get my free check</a></div>
<h2>Holiday guides <span class="ac">by task</span></h2>
<div class="grid">{gl}</div>
{google_src((GOOGLE_SPECIAL,))}
{res_block(["us-pet-hospice", "us-hvac-durham"])}
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
{byline()}
{cta('other', 'business')}"""
    art = {"@type": "Article", "@id": url + "#article", "headline": p["title"].split(" | ")[0], "description": p["desc"],
           "author": FOUNDER, "publisher": ORG, "datePublished": "2026-11-14", "dateModified": "2026-11-14", "inLanguage": "en-US",
           "mainEntityOfPage": {"@id": url + "#page"}}
    graph = [art, faq_ld(url, p["faq"]),
             {"@type": "ItemList", "name": "Holiday guides", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["nav"], "url": SITE + "/" + g["slug"]} for i, g in enumerate(HOLIDAY_GUIDES)]}]
    return shell(p["slug"], p["title"], p["desc"], body, graph, "Christmas plan 2026", og_type="article")


# ---------- Client results: one hub and one page per client story (data in results.json, company names only) ----------
RES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")))
# Release order: a story is published by adding its slug here (2 a week, after the quality gate in the plan).
PUBLISHED = ["us-pet-hospice", "us-hvac-durham", "us-metal-buildings", "us-remodeling-group", "us-closets-nyc", "us-barbershop-la", "us-headshot-photographer", "us-baby-boutique", "us-vintage-signs-shop", "uae-event-tech", "eu-nativity-shop", "uk-it-support", "uk-furniture-store", "uk-dental-practice", "au-skincare-store", "au-safes-store", "uk-golf-camps", "ee-art-shop", "us-bully-breeder"]
STORIES = [RES[k] for k in PUBLISHED]
SAMPLE = "A small sample of founder Manav S's 3,000+ orders over 10+ years, rated 4.9 across 2,000+ client reviews. Every result here is dated and was checked live."

def thumb16(r):
    """Uniform 16:10 card picture for a story, so cards in a row line up with no empty space.
    The whole proof stays visible: it is fitted on the card's own navy, never cropped."""
    src = r["thumb"][0]; name = "tn-" + r["slug"] + ".webp"; dst = os.path.join(OUT, "assets/img/results", name)
    try:
        from PIL import Image
        im = Image.open(os.path.join(OUT, src.lstrip("/"))).convert("RGB")
        W, H, BG = 1200, 750, (12, 19, 33)
        yel = lambda px: px[0] > 200 and px[1] > 140 and px[2] < 90
        top = 0
        while top < 20 and yel(im.getpixel((im.width // 2, top))): top += 1
        im = im.crop((0, top, im.width, im.height))
        k = min(W / im.width, (H - 6) / im.height); nw, nh = int(im.width * k), int(im.height * k)
        c = Image.new("RGB", (W, H), BG); c.paste(im.resize((nw, nh), Image.LANCZOS), ((W - nw) // 2, 6 + (H - 6 - nh) // 2))
        c.paste((253, 185, 19), (0, 0, W, 6)); c.save(dst, quality=84)
    except Exception:
        if not os.path.exists(dst): return r["thumb"]
    return ["/assets/img/results/" + name, 1200, 750]

def res_cards(keys, sub=False):
    out = ""
    for k in keys:
        if k not in PUBLISHED: continue
        r = RES[k]; src, w, h = thumb16(r)
        out += (f'<a href="/results/{r["url"]}" data-res="{E(r["url"])}"><img src="{src}" alt="{E(r["company"])}: {E(r["hero"])}" width="{w}" height="{h}" loading="lazy" decoding="async">'
                f'<div class="t"><b>{E(r["hero"])}</b><span>{E(r["label"])} · {E(r["place"])}</span>{f'<span>{E(r["sub"])}</span>' if sub else ""}<span><i>Read the story</i></span></div></a>')
    return f'<div class="rs">{out}</div>' if out else ""

def res_block(keys, head="Real results <span class=\"ac\">for businesses like yours</span>", after=None, sub=False):
    c = res_cards(keys, sub)
    tail = after if after is not None else f'<p class="src">{E(SAMPLE)} <a href="/results">See all client results</a>.</p>'
    return f'<h2>{head}</h2><div data-track="results">{c}</div>{tail}' if c else ""

MORE_HEAD = 'More client <span class="ac">results</span>'
def build_story(r):
    slug = "results/" + r["url"]; url = f"{SITE}/{slug}"
    tiles = "".join(f"<div><b>{E(a)}</b><span>{E(b)}</span></div>" for a, b in r["stats"])
    glance = {a: b for a, b in r["glance"]}
    steps = "".join(f'<li><b>{E(n)} <span class="meta">({E(when)})</span></b>{" ".join(E(x) for x in xs)}</li>' for n, when, xs in r["phases"])
    chall = "".join(f'<div class="card"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in r["challenges"])
    results = "".join(f"<li><b>{E(a)}</b>{E(b)}</li>" for a, b in r["results"])
    shots = "".join(f'<figure class="shot"><img src="{src}" alt="{E(cap)}" width="{w}" height="{h}" loading="lazy" decoding="async"><figcaption>{E(cap)}</figcaption></figure>' for src, cap, w, h in r["images"])
    quotes = "".join(f'<blockquote class="qt">“{E(q)}”<small>{E(r["who"])}, {E(when)}</small></blockquote>' for q, when in r["quotes"])
    others = [k for k in PUBLISHED if k != r["slug"]][:2]
    rel = "".join(f'<li><a href="/{u}">{E(next((p["h1"] for p in INDUSTRIES if p["slug"] == u), {"local-seo": "Local SEO services", "ai-search-optimization": "Get recommended by ChatGPT", "google-and-meta-ads": "Google and Meta ads"}.get(u, u)))}</a></li>' for u in r["rel"])
    body = f"""{h1(r['h1a'], r['h1b'])}
<p class="meta">{E(r['company'])} · {E(r['label'])} · {E(r['place'])} · {E(glance.get('Timeline', ''))}</p>
<p class="ans">{E(r['sub'])}</p>
<div class="tiles" data-track="story-results">{tiles}</div>
<h2>The <span class="ac">problem</span></h2>
<p>{E(r['client'])}</p>
<ul>{''.join(f'<li>{E(g)}</li>' for g in r['goals'])}</ul>
<h2>What we <span class="ac">did</span></h2>
<p class="src">Services: {E(glance.get('Services', ''))}.</p>
<ol class="steps">{steps}</ol>
<h2>What stood in <span class="ac">the way</span></h2>
<div class="grid">{chall}</div>
<h2>The <span class="ac">results</span></h2>
<ol class="steps">{results}</ol>
<h2>The <span class="ac">proof</span></h2>
{shots}
<h3 style="margin-top:28px">In the client’s own words</h3>
{quotes}
<p class="src">Quotes are taken from our conversations with the client. Only spelling and punctuation are tidied; the words are the client\u2019s own. The full conversation can be shown on a live screen-share.</p>
<h2>What this means for <span class="ac">your business</span></h2>
<p>{E(r['means'])}</p>
<section class="clu"><h2>Related services</h2><ul>{rel}</ul></section>
<div class="sample">{E(SAMPLE)}</div>
{res_block(others, MORE_HEAD)}
{form_html(r['k'], r['biz'])}"""
    art = {"@type": "Article", "@id": url + "#article", "headline": r["title"].split(" | ")[0], "description": r["desc"], "author": FOUNDER, "publisher": ORG,
           "datePublished": r["published"], "dateModified": r.get("modified", r["published"]), "inLanguage": "en-US", "mainEntityOfPage": {"@id": url + "#page"},
           "about": {"@type": "Organization", "name": r["company"]}, "image": {"@type": "ImageObject", "url": SITE + r["thumb"][0], "width": r["thumb"][1], "height": r["thumb"][2]}}
    return shell(slug, r["title"], r["desc"], body, [art], r["h1a"] + " " + r["h1b"], og_type="article", og_img=r["thumb"][0], crumb_mid=("/results", "Client results"))

def build_results():
    slug = "results"; url = f"{SITE}/{slug}"
    body = f"""{h1('Real results,', 'checked live on Google')}
<p class="ans">{E(SAMPLE)}</p>
<p class="lead">Each story shows the business, the problem, what we did month by month, and the proof: a dated Google check and the client’s own words. Company names are shown; the people behind them stay private.</p>
{res_cards(PUBLISHED)}
<p class="src">New stories are added every week. Want proof for your industry? Ask on the free check and we will send the stories closest to your business.</p>
{form_html('other', 'business')}"""
    graph = [{"@type": "ItemList", "name": "Business Santa client results", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/results/{r['url']}", "name": r["title"].split(" | ")[0]} for i, r in enumerate(STORIES)]}]
    return shell(slug, "Client Results and Case Studies | Business Santa", "Real client results from Business Santa: Google rankings, traffic and leads for US and global businesses, each with dated proof and the client’s own words.", body, graph, "Client results")

# ---------- Blog (1 Dec 2026): short posts on one narrow or timely question each; every post feeds one guide. ----------
def build_post(p):
    url = f"{SITE}/{p['slug']}"
    og_img = guide_img.make(p)
    secs = "".join(f"<h2>{h}</h2>{b}" for h, b in p["secs"])
    gu, gt = p["guide"]
    body = f"""{h1(p['h1'], p['h1ac'])}
<p class="ans">{E(p['answer'])}</p>
{secs}
<div class="mid"><p>{E(gt)}</p><a class="btn" href="{gu}">Read the guide</a></div>
{google_src(p.get('src', ()))}
<h2>Common <span class="ac">questions</span></h2>
{faq_html(p['faq'])}
{byline(p['date'])}
{cta('other', 'business')}"""
    art = {"@type": "BlogPosting", "@id": url + "#article", "headline": p["title"].split(" | ")[0], "description": p["desc"],
           "author": FOUNDER, "publisher": ORG, "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "inLanguage": "en-US",
           "isPartOf": {"@id": f"{SITE}/blog#blog"}, "mainEntityOfPage": {"@id": url + "#page"},
           "image": {"@type": "ImageObject", "url": SITE + og_img, "width": 1200, "height": 675}}
    return shell(p["slug"], p["title"], p["desc"], body, [art, faq_ld(url, p["faq"])], p["nav"], og_type="article", og_img=og_img, crumb_mid=("/blog", "Blog"))

def build_blog():
    url = SITE + "/blog"
    posts = sorted(BLOG, key=lambda x: x["date"], reverse=True)
    cards = "".join(f'<div class="card"><h3><a href="/{p["slug"]}">{E(p["title"].split(" | ")[0])}</a></h3><p>{E(p["desc"])}</p><p class="src">{_mdy(p["date"])}</p></div>' for p in posts)
    body = f"""{h1("The Business Santa", "blog")}
<p class="ans">Short, practical posts for US small business owners, each answering one question about Google, Google Maps or ChatGPT. Every post links to the full guide on the topic. For the complete library, see <a href="/guides">all {len(ALLG)} guides</a>.</p>
<div class="grid">{cards}</div>
{cta('other', 'business')}"""
    graph = [{"@type": "Blog", "@id": url + "#blog", "name": "Business Santa Blog", "url": url, "publisher": ORG, "inLanguage": "en-US",
              "blogPost": [{"@type": "BlogPosting", "headline": p["title"].split(" | ")[0], "url": SITE + "/" + p["slug"], "datePublished": p["date"]} for p in posts]}]
    return shell("blog", "Business Santa Blog: Google, Maps and ChatGPT Tips for Small Businesses", "Short, practical posts for US small business owners on Google, Google Maps and ChatGPT, each linked to a full guide.", body, graph, "Blog")

def write(slug, s):
    assert "—" not in s and "–" not in s, f"dash in {slug}"
    f = os.path.join(OUT, slug + ".html"); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w").write(s)

ind, svc, gds = [], [], []
for p in INDUSTRIES: write(p["slug"], build_industry(p)); ind.append(p["slug"])
write(HUB["slug"], build_hub(HUB)); svc.append(HUB["slug"])
write(AI_PAGE["slug"], build_ai(AI_PAGE)); svc.append(AI_PAGE["slug"])
write(ADS_PAGE["slug"], build_ads(ADS_PAGE)); svc.append(ADS_PAGE["slug"])
write(HOLIDAY_HUB["slug"], build_holiday_hub(HOLIDAY_HUB)); svc.append(HOLIDAY_HUB["slug"])
write("guides", build_guides_hub()); svc.append("guides")
write(PARTNER["slug"], build_partners()); svc.append(PARTNER["slug"])
write(NOMINATE["slug"], build_nominate()); svc.append(NOMINATE["slug"])
write(WISH["slug"], build_wish()); svc.append(WISH["slug"])
write(NICE["slug"], build_nice()); svc.append(NICE["slug"])
write(SCORE["slug"], build_score()); svc.append(SCORE["slug"])
for g in ALLG: write(g["slug"], build_guide(g)); gds.append(g["slug"])
blg = ["blog"]; write("blog", build_blog())
for p in BLOG: write(p["slug"], build_post(p)); blg.append(p["slug"])
res = ["results"]; write("results", build_results())
for r in STORIES: write("results/" + r["url"], build_story(r)); res.append("results/" + r["url"])

# Sitemap: every page built above is listed automatically.
# <lastmod> is the day a page's HTML last really changed (tracked by content hash in lastmod.json),
# not the build day, so Google keeps trusting it.
import hashlib, subprocess, datetime
LM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lastmod.json")
state = json.load(open(LM)) if os.path.exists(LM) else {}
now = datetime.datetime.now(datetime.timezone.utc).date().isoformat()

def files_for(u):
    return ["home-desktop.html", "home-phone.html"] if u == "" else [u + ".html"]

def lastmod(u):
    fs = [os.path.join(OUT, f) for f in files_for(u) if os.path.exists(os.path.join(OUT, f))]
    h = hashlib.sha1(b"".join(re.sub(rb'/assets/js/app\.[0-9a-f]+\.js', b'', open(f, "rb").read()) for f in fs)).hexdigest()
    old = state.get(u)
    if old and old[0] == h: return old[1]
    d = now
    if not old:  # first time we see this page: use its last commit date if it has one
        try:
            g = subprocess.run(["git", "log", "-1", "--format=%cs", "--"] + fs, cwd=OUT, capture_output=True, text=True).stdout.strip()
            d = g or now
        except Exception: pass
    state[u] = [h, d]; return d

# One flat sitemap: Google reads every URL on the first fetch. (A sitemap index only pays off past thousands of URLs;
# its child files wait in Search Console as "Couldn't fetch" until Google gets round to them.)
rows = [(u, lastmod(u)) for u in [""] + svc + res + ind + gds + blg + ["privacy", "terms"]]
open(os.path.join(OUT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}/{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in rows) + "</urlset>\n")
for old in ("sitemap-main.xml", "sitemap-industries.xml", "sitemap-guides.xml"):
    if os.path.exists(os.path.join(OUT, old)): os.remove(os.path.join(OUT, old))
json.dump(state, open(LM, "w"), indent=1, sort_keys=True)
print("built", len(ind) + len(svc) + len(gds) + len(res) + len(blg), "pages and sitemap.xml with", len(rows), "URLs")

# Home page footers (desktop home-desktop.html and the mobile template) get the same link lists, between <!--FTNAV--> markers.
def _patch(path, inner):
    s = open(path).read()
    n = re.sub(r"<!--FTNAV-->.*?<!--/FTNAV-->", lambda m: "<!--FTNAV-->" + inner + "<!--/FTNAV-->", s, count=1, flags=re.S)
    assert "<!--FTNAV-->" in n, path
    if n != s: open(path, "w").write(n)
_HOME = os.path.normpath(os.path.join(OUT, "home-desktop.html"))
_MTPL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../m/m.tpl.html"))
_patch(_HOME, '<nav aria-label="Services"><b>Services</b>' + "".join(f'<a href="{u}">{E(t)}</a>' for u, t in SVC_LINKS)
       + '<a href="#check" data-go="check">Free check</a><a href="/google-profile-score">Free profile score</a><a href="https://seoseason.com/businesssanta?utm_source=businesssanta.com&amp;utm_medium=landing&amp;utm_campaign=footer" data-hand="1">Services and prices</a></nav>\n    '
       + _nav("By industry", IND_LINKS) + "\n    " + _nav("Guides", FOOT_GUIDES))
_patch(_MTPL, '<nav class="fti" aria-label="Services and industries">' + "".join(f'<a href="{u}">{E(t)}</a>' for u, t in SVC_LINKS[:3] + [("/google-profile-score", "Free profile score")] + IND_LINKS + [("/ai-search-optimization", "ChatGPT and AI search")]) + "</nav>"
       + '<nav class="fti" aria-label="Guides">' + "".join(f'<a href="{u}">{E(t)}</a>' for u, t in FOOT_GUIDES) + "</nav>")
print("footers updated")

# Home page "Real client results" block (desktop and phone), between <!--RESULTS--> markers.
# Filled from the newest published US stories, so each story release updates the home page too.
def _home_cards(cls):
    us = [r for r in STORIES if "US" in r["place"]]
    pick = sorted(us, key=lambda r: (r.get("published", ""), PUBLISHED.index(r["slug"]) if r.get("slug") in PUBLISHED else 0), reverse=True)[:4]
    out = []
    for r in pick:
        src, w, h = thumb16(r)
        out.append(f'<a class="{cls}c" href="/results/{r["url"]}" data-track="home-result"><img src="{src}" alt="{E(r["company"])}: {E(r["hero"])}" width="{w}" height="{h}" loading="lazy" decoding="async">'
                   f'<span><small>{E(r["label"])} &middot; {E(r["place"])}</small><b>{E(r["hero"])}</b><em>{E(r["company"])}</em></span></a>')
    return "".join(out)
_HCSS = ".{c}{{display:grid;gap:16px;margin-top:28px;grid-template-columns:{cols}}}.{c}c{{display:flex;flex-direction:column;background:#fff;border-radius:18px;overflow:hidden;text-decoration:none;color:#0f172a;box-shadow:0 10px 30px rgba(0,0,0,.18);transition:transform .2s}}.{c}c:hover{{transform:translateY(-3px)}}.{c}c img{{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;display:block;background:#0c1321}}.{c}c span{{display:flex;flex-direction:column;gap:4px;padding:14px 16px 16px;flex:1}}.{c}c em{{margin-top:auto;padding-top:6px}}.{c}c small{{font-size:.74rem;color:#64748b;line-height:1.3}}.{c}c b{{font-size:{bs};line-height:1.2;font-weight:800;color:#0f172a}}.{c}c em{{font-style:normal;font-size:.82rem;color:#8a5a00;font-weight:700}}.{c}a{{display:inline-block;margin-top:22px;font-weight:700;color:#FDB913}}"
_SAMPLE_LINE = "A small sample of founder Manav S's 3,000+ orders over 10+ years, rated 4.9 across 2,000+ client reviews. Every result is dated and was checked live."
# Roofer proof card first (insight-BS-20261126-1 step 2, Manav's yes on 24 Nov): no roofing client story exists yet,
# so the card shows our dated steps and checks only, never an invented result.
_ROOF_CARD = ('<div class="hroof" data-track="home-roofers"><span class="hroofk">For roofing companies</span>'
              '<b class="hroofh">What we check first on a roofer\'s Google profile</b>'
              '<ol><li>Primary category Roofing contractor and every roofing service named the way homeowners search</li>'
              '<li>The towns you really serve, plus after-hours and holiday hours for leak calls</li>'
              '<li>Storm and winter searches like roof leak repair and emergency roof tarping on your pages</li>'
              '<li>The call button rings and the website opens on the job they searched for</li></ol>'
              '<p>Checklist dated November 27, 2026, based on Google Business Profile Help on local ranking. '
              '<a href="/seo-for-roofers">Roofing SEO services</a> &middot; <a href="/guides/holiday-google-tune-up-for-roofers">$149 Holiday Google tune-up for roofing companies, until December 10, 2026</a></p></div>')
_ROOF_CSS = (".hroof{margin-top:24px;padding:20px 24px;border-radius:18px;background:#fff;color:#0f172a;text-align:left;box-shadow:0 10px 30px rgba(0,0,0,.18)}"
             ".hroofk{display:block;font-size:.78rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#8a5a00}"
             ".hroofh{display:block;margin:6px 0 10px;font-size:1.15rem;line-height:1.25;font-weight:800}"
             ".hroof ol{margin:0 0 10px 1.2em;padding:0;display:grid;gap:6px;font-size:.95rem;line-height:1.4}"
             ".hroof p{margin:0;font-size:.86rem;color:#475569;line-height:1.5}.hroof a{color:#8a5a00;font-weight:700}")
_desk = ('<section class="blk dk2" id="clients" data-track="client-results"><style>' + _HCSS.format(c="hres", cols="repeat(4,minmax(0,1fr))", ih=170, bs="1.12rem")
         + "@media(max-width:980px){.hres{grid-template-columns:repeat(2,minmax(0,1fr))}}.hresw{display:block!important}" + _ROOF_CSS + "</style>"
         '<div class="wrap hresw"><span class="eyb">Real client results</span><h2 class="h2">Real US businesses. <em>Real, dated results.</em></h2>'
         f'<p class="lead">{_SAMPLE_LINE}</p>{_ROOF_CARD}<div class="hres">{_home_cards("hres")}</div><a class="hresa" href="/results">See all client results &rarr;</a></div></section>')
_mob = ('<section data-track="client-results" class="sec" id="clients"><style>' + _HCSS.format(c="hrm", cols="repeat(2,minmax(0,1fr))", ih=110, bs=".98rem")
        + ".hrma{color:#8a5a00!important}" + _ROOF_CSS + "</style>"
        '<div class="w"><span class="eyb">Real client results</span><h2>Real US businesses, <em class="ac">real results</em></h2>'
        f'<p class="lead">{_SAMPLE_LINE}</p>{_ROOF_CARD}<div class="hrm">{_home_cards("hrm")}</div><a class="hrma" href="/results">See all client results &rarr;</a></div></section>')
def _patch_res(path, inner):
    s = open(path).read()
    n = re.sub(r"<!--RESULTS-->.*?<!--/RESULTS-->", lambda m: "<!--RESULTS-->" + inner + "<!--/RESULTS-->", s, count=1, flags=re.S)
    assert "<!--RESULTS-->" in n, path
    if n != s: open(path, "w").write(n)
_patch_res(_HOME, _desk); _patch_res(_MTPL, _mob)
print("home results updated")

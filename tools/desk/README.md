# Indi IT sales desk: personal lead video

`make_lead_video.py spec.json` builds a spoken, labelled video for one lead (1080x1350, H.264, AAC).

Setup in a fresh cloud session:

```
pip install --break-system-packages -q kokoro-onnx soundfile playwright
python3 -m playwright install chromium   # only if Chromium is missing
mkdir -p /tmp/tts && cd /tmp/tts
curl -sL -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
curl -sL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
```

Spec: `{lang: "en"|"es", out, label, date, foot, scenes: [...]}`; scene types `title` (kicker, title, sub, shot),
`rank` (kicker, title, rows [[pos, name, rating, reviews, note]], flag), `list` (kicker, title, items, bad), `cta`
(kicker, title, sub, cta, fine). Every scene has `say` (the spoken words). Upload the mp4 to the desk with
`POST /api/control?action=desk_media_put&t=TOKEN&ext=mp4&lead=<digits>&title=<title>` (raw body), which returns
`https://seoseason.com/m/<name>.mp4`.

## Pictures and PDFs for a lead (make_lead_doc.py)

Same look as the videos. Needs only Playwright with Chromium and pdfinfo (poppler-utils).

    python3 make_lead_doc.py spec.json

- `fmt: "png"` makes a 1080 x 1350 picture (fits WhatsApp). It stops with an error if the content is taller than 1350 px.
- `fmt: "pdf"` makes a US Letter PDF. It stops with an error past 2 pages.
- Blocks: `rank` (Google Maps rows: [pos, name, rating, reviews, note]), `list` (items, `bad: true` for problems), `text`, `cta`.
- Upload with `desk_media_put` (`ext=png` or `ext=pdf`) and attach with `addDocs`, titled with the ladder words the desk looks for:
  "Google Maps picture for <Business>", "Free check PDF for <Business>", "Video made for <Business>",
  "Your plan for <Business> as a PDF (1 page)", "Kick-off checklist for <Business>". Requests from the team: any title, then `askDone`.

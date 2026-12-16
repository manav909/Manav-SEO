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

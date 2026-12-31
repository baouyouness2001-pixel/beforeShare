# BeforeShare
**Your local-first privacy workspace for AI.**

BeforeShare is an experimental, free browser tool that helps you minimize sensitive information before sharing documents or prompts with an AI assistant. It runs entirely client-side; it requires no accounts, tokens, paid APIs, or backend.

## Features in v0.1
- Find common emails, phone numbers, payment-card-like numbers (Luhn check), IBANs, IPv4 addresses, common secret patterns, and explicitly labelled identity numbers.
- Add personal names, addresses or project names manually; review every match.
- Replace selected spans with session-scoped pseudonyms and restore them in a returned AI reply, or use permanent masks.
- Manually cover screenshot areas with opaque rectangles and export a flattened PNG.
- No telemetry, external assets, or content uploads. This application does not write text, images or the map to browser storage. The hosting service receives ordinary requests for the application itself; clipboard and downloaded files follow device settings.

## Use
Open `dist/index.html` via any static web host. Run a local preview:
```sh
python -m http.server 8000 --directory dist
```
Then open http://localhost:8000. Internet access is not needed for the tool once all its static files are available locally. For GitHub Pages, publish the `dist` folder using the provided workflow. Use **Try example** for fictional data.

## Important limitations
This is beta software, not a security boundary. Pattern matching is imperfect, cannot reliably identify arbitrary names/addresses, and may miss sensitive data or flag harmless text. Phones and identifiers vary by country. Always inspect the result and add missed values before sharing. Do not submit financial credentials, passwords, highly sensitive documents, or other people's data to an AI. Private tokens are a reversible local substitution, not encryption or anonymization; surrounding context may still reveal identities. Restoring only works with the exact tokens from the current unmodified scan. Do not share the restored text or the original file accidentally. The screenshot feature is manual: exported PNGs re-encode pixels, but cannot hide information outside the rectangles or inferred from surrounding content. Do not hide information that is required to understand a document.
No claims about automatic fact checking, AI-generated media detection or phishing safety are made in v0.1.

## Tests
```sh
node --test tests/core.test.cjs
```

## Roadmap
- Better multilingual detection and locally running ML, with independently evaluated quality.
- On-device OCR with mandatory human review.
- Accessible image masking controls and secure document handling.
- A source-checking workflow for AI answers without unsupported accuracy claims.

## Extra tools
- [`video-downloader/`](video-downloader/README.md) — a small local video downloader (Python + yt-dlp). Paste any video link (YouTube, TikTok, Instagram, Facebook, X...) and download it as a video file (best quality / 1080p / 720p / 480p) or as MP3 audio. It runs on your own machine and needs internet only for the downloads themselves. Setup guide (Darija + Arabic): [video-downloader/README.md](video-downloader/README.md).

Contributions welcome! See CONTRIBUTING.md. Code: MIT.

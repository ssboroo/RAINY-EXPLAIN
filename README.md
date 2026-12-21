# ТОГЛООД СУР · RAINY EXPLAIN

Single-teacher pilot with a Mongolian interface. Each lesson is a separate roster. Run on a private machine with Docker and a persistent volume.

```sh
umask 077
test -f .env || printf 'TEACHER_KEY=%s\n' "$(openssl rand -hex 32)" > .env
docker build -t rainy-explain .
docker run --rm --env-file .env -p 127.0.0.1:8000:8000 -v rainy-data:/srv/data rainy-explain
```

Open http://127.0.0.1:8000 and enter the value of TEACHER_KEY. Keep it private. Upload a text PDF (10 MB, first 40 pages, first 24,000 characters) or paste prose. No OCR. Review the generated answer key before inviting learners. Create a pseudonym per learner and privately distribute the separate student and parent keys. Anyone holding a key has its permissions. Print the parent report from the browser. One scored submission per activity. Exercises are self-check drafts only.

## Integrations

- [Game-Anything](https://github.com/HKUDS/Game-Anything/tree/4dcacbef446eb20dc23953ffb70c71d76c7805d0/harness/agent-api/examples/market/game) ga-kernel.js runs the quiz journey, route selection and typed choice modes. Five subject presets share mechanics. No arbitrary generated code execution.
- [Explainer Video](https://github.com/doorlessai/explainer-video/tree/54a75ec737d3f184998b5efeff1e823d6253c048/core/runtime) motion.js drives a custom animated text and orbit scene with burned-in Mongolian text. Pillow and FFmpeg produce H.264 1080p at 15 fps. The upstream template gallery is not bundled. See both MIT notices.
- [BoroDUB](https://github.com/ssboroo/BoroDUB/tree/74b04168f2e3f10501c77ac85566e9e598e19e27) is external. In an environment with its dependencies and licensed weights, set BORODUB_WORKER to the absolute engine/borodub_worker.py path, BORODUB_PYTHON to its Python executable, VOICE_MODEL to the model directory, VOICE_ENGINE to oron or vits and SPEAKER to female, male or the exact VITS ID. Paths must exist inside the runtime. The base Docker image contains no speech packages or weights. Without configuration videos are silent. A configured synthesis failure stops export.
- For AI generation set OLLAMA_MODEL to an installed Mongolian-capable model and OLLAMA_URL to a trusted local Ollama origin reachable by the app (default http://127.0.0.1:11434). The first 12,000 characters are sent to that endpoint. Without it, three or more short distinct sentences produce extractive fill-in-the-blank questions. Check correctness before use.

## Verification

On Python 3.12 with Node 18+, Poppler, FFmpeg and DejaVu Sans installed:

```sh
pip install -r requirements.txt reportlab
node --check static/app.js
node game.test.mjs
python -m unittest -v
```

Use one process. SQLite and exported videos live under DATA_DIR (default data). Back up the volume privately. Interrupted jobs are marked failed on restart. For a public deployment first add tenant accounts, key revocation, TLS, request rate and size limits, PDF sandboxing, retention/deletion controls, durable job retries, monitoring and billing. Listed prices are proposals. No payments are collected.

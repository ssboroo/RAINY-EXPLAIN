# RAINY EXPLAIN 6.0 хөгжүүлэлт

## Суулгац

[studio.yml](.github/workflows/studio.yml) нь Windows x64 дээр Python 3.11 ба Node.js 24 ашиглан ажиллана.

- `tools/offline_runtime.py` нь llama.cpp, FFmpeg, Chromium, Node.js, Python-ийг бэлтгэнэ.
- `desktop/explainer` нь [explainer-video](https://github.com/doorlessai/explainer-video) runtime, 133 стиль, preview card, Foley, `-14 LUFS` mastering, `readcheck` QA-г агуулна.
- Rainy хоолойн ONNX багцыг [voicepack.yml](.github/workflows/voicepack.yml) татна.

## Найруулга

`desktop/director_ai.py` нь Qwen3 1.7B-д зориулсан богино JSON гэрээ ашиглана. Загвар HTML бичихгүй, зөвхөн стиль болон монгол ярианы мөр буцаана. `desktop/film.py` нь `stage.js`, `cinema.js`, `physical-world.js`, `three-helpers.js` ашиглан тайз үүсгэж, монгол хоолой, хадмал, Foley-г нэгтгэнэ.

## Туршилт

```powershell
$env:PYTHONPATH = "$pwd;$pwd/desktop"
python -m unittest desktop.test_explainer desktop.test_model_manager
python desktop/verify_runtime.py
```

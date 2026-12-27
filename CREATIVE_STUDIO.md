# RAINY EXPLAIN 6.0 хөгжүүлэлт

## Суулгац

[studio.yml](.github/workflows/studio.yml) нь Windows x64 дээр Python 3.11 ба Node.js 24 ашиглан ажиллана.

- `tools/offline_runtime.py` нь `runtime` хавтсанд llama.cpp CPU, лицензүүд, FFmpeg, FFprobe, Chromium, Node.js, Python болон хөдөлгүүрүүдийг бэлтгэнэ. Qwen GGUF суулгацад багтахгүй.
- `tools/prepare_agent.py` нь Code2Video-ийн дотоод горимыг багцална.
- `desktop/installer.iss` нь програмыг суулгана.
- Rainy хоолойн ONNX багцыг [voicepack.yml](.github/workflows/voicepack.yml) татна.

## Дүрс, дуу, загвар

`desktop/creative_engine.py` нь татсан локал загвар эсвэл холбосон API-д үзэгдлүүдийг өгнө. Загваргүй үед монгол дүрмийн найруулагч ажиллана. Загвар өнгө, хөдөлгөөнийг зөвшөөрсөн жагсаалтаас JSON хэлбэрээр сонгоно.

`desktop/web/draw.js` нь кадрын дугаараас дүрс, хөдөлгөөн, шилжилт зурна. `desktop/motion_kit.py` нь spring, caption window, progress timing-ийг нэгтгэнэ.

`desktop/sonur.py` нь Rainy нэртэй Chimege Sonur хоолойгоор офлайн уншина.

## Таван хөдөлгүүр

| Хөдөлгүүр | Суулгац доторх экспорт |
| --- | --- |
| Motion Canvas 3.17.2 | 2D хөдөлгөөнт график |
| HyperFrames | HTML хэсгүүд |
| GiveMotion | Камерын хөдөлгөөн |
| Manim 0.19.0 | Геометр дүрс |
| Code2Video | Outline, storyboard, Manim |

## Эх кодоос турших

```powershell
python -m pip install -r desktop/requirements.txt
python -u tools/offline_runtime.py
python tools/prepare_agent.py
python tools/fetch_sonur.py desktop/voice
npm install --no-save --no-package-lock '@motion-canvas/core@3.17.2' '@motion-canvas/2d@3.17.2' esbuild@0.25.12
npx --no-install esbuild desktop/motion-entry.js --bundle --minify --outfile=desktop/web/motion.js
npx --no-install esbuild desktop/motion-render.js --bundle --minify --outfile=desktop/web/motion-render.js --define:import.meta.hot=false
$env:PYTHONPATH = "$pwd;$pwd/desktop"
$env:PYTHONUTF8 = "1"
python -m unittest discover -s desktop -p "test_*.py"
python desktop/test_explain.py
python desktop/verify_runtime.py
python desktop/studio.py
```

`--offline-test` нь суулгасан llama.cpp, Rainy хоолой, есөн рендер горимыг шалгана. Qwen GGUF суулгацад багтахгүй. `--self-test` нь зургаан Rainy хоолойг туршина.

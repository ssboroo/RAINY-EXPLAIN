# RAINY EXPLAIN 3.2 хөгжүүлэлт

## Суулгац

[studio.yml](.github/workflows/studio.yml) нь Windows x64 дээр Python 3.11 ба Node.js 24 ашиглан ажиллана. Интернэтээр татах ажлыг угсралтын машин гүйцэтгэнэ. Эцсийн хэрэглэгчид нэг суулгац хэрэгтэй.

- `tools/offline_runtime.py` нь `runtime` хавтсанд загвар, лицензүүд, llama.cpp CPU, FFmpeg, FFprobe, Chromium, Node.js, Python болон хөдөлгүүрүүдийг бэлтгэнэ. Загварын манифест, GGUF, llama.cpp архивыг SHA-256 утгаар шалгана.
- `tools/prepare_agent.py` нь Code2Video-ийн `637509294e936b231d220bb555cf74eeedcb9dfd` хувилбараас дотоод горимд хэрэгтэй аргуудыг ялгаж, `desktop/local_agent.py`, `lesson.py`, `local_runtime.py`-г багцална.
- `desktop/installer.iss` нь PyInstaller-аар үүсгэсэн програм, `runtime`, `voice` болон лицензүүдийг хамтад нь суулгана. Суулгасан програмын хэрэгслүүдийг EXE-ийн хавтсаас олно.
- Дууны ONNX багцыг [voicepack.yml](.github/workflows/voicepack.yml) үүсгэнэ. Өмнөх баталгаажсан багц хүчинтэй бол угсралтад дахин ашиглана.

## Дүрс, дуу, загвар

`desktop/workspace.py` түр профайлтай Chromium цонх нээнэ. Playwright хүсэлт бүрийг шалгаад зөвхөн засварлагчийн файл болон зөвшөөрсөн WAV, WebM файлыг өгнө. HyperFrames, GiveMotion нь экспортын үед түр хавтас, дотоод HTTP сервер болон тусдаа Chromium Headless Shell ашиглана. Эдгээр үйлдэлд гадаад холболт хэрэггүй.

`desktop/creative_engine.py` нь Qwen2.5 Coder 0.5B загварт нэг удаа зургаа хүртэлх үзэгдлийг өгнө. Загвар өнгө, хөдөлгөөнийг зөвшөөрсөн жагсаалтаас JSON хэлбэрээр сонгоно. Хэрэв Qwen ажиллахгүй бол засварлагч түлхүүр үгээр сонгосноо төлөвийн мөрөнд мэдэгдэнэ. Суулгасан програм Ollama руу хандахгүй. Эх кодоос ажиллуулахад загварын багц байхгүй бол хөгжүүлэгч дотоод Ollama ашиглаж болно.

`desktop/web/draw.js` нь кадрын дугаараас дүрс, хөдөлгөөн, шилжилт зурна. Үндсэн MP4, урьдчилж харах цонх, бие даасан HTML энэ дүрслэлийг ашиглана. `engine.assemble` нь 48 кГц яриаг 1600 сорьцын алхамд тааруулж, үзэгдэл бүрийн ард сонгосон 0–30 кадрын завсар нэмнэ. Таймлайн, SRT, видео ижил кадрын тоонд үндэслэнэ. Яриа, хурд, хоолой, бичлэг өөрчлөгдвөл дууг шинээр үүсгэнэ. Хөгжмийг ярианы үед автоматаар намсгана.

## Медиа ба хоолойн сорил

`desktop/media_assets.py` нь PNG тунгалаг байдлыг хадгална. Статик SVG-г офлайн Chromium дотор PNG болгон хөрвүүлнэ. Бичлэгийг зөвхөн урьдчилж үзэхэд түр WebM болгоно. MP4-д FFmpeg анхны файлыг үзэгдлийн эхнээс дуугүй давтаж, кадрын заагт давхарлана. Нэг үзэгдэлд нэг давхарга байна. HTML, ZIP-д нэмэлт давхаргыг буулгахгүй.

`Session.clip` нь хоолой, унших текст, өндөр, хурд, өнгө аяс эсвэл бичлэгийн өөрчлөлтөөр сүүлийн 96 хэсгийг түр хадгална. Тус бүрийн сонсгол, таймлайн, экспорт энэ WAV-г ашиглана. Дуудлага зассан ч эх яриа SRT-д хэвээр үлдэнэ. Дотоод загварын жинг өөрчлөхгүй. VITS хоёр хувилбарын хэмнэл, чимээгүй зай болон хэт өндөр далайцыг харьцуулна.

`desktop/test_media.py` нь байрлал, дууны түр сан, зураг, бичлэг, үзэгдэл бүрийн кадр, гарын байрлал, сонсголын цонхыг шалгана.

## Таван хөдөлгүүр

| Хөдөлгүүр | Суулгац доторх экспорт |
| --- | --- |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) 3.17.2 | `motion-render.js` 2D үзэгдлээ PlaybackManager, Stage ашиглан кадр бүрээр зурж FFmpeg рүү дамжуулна. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) 0.10.61 | Хугацаатай HTML хэсгүүд болон хөдөлгөөнт дүрсийг багцын Node.js, HyperFrames CLI ажиллуулна. |
| [GiveMotion](https://github.com/givemotion/givemotion) 0.1.9 | HTML дараалал, камерын хөдөлгөөнийг GiveMotion CLI ашиглан кадр бүрээр авна. |
| [Manim](https://github.com/ManimCommunity/manim) 0.19.0 | Багцын Python нь итгэмжлэгдсэн Scene загварт `timeline.json` өгөгдлийг уншуулна. |
| [Code2Video](https://github.com/showlab/Code2Video) | Бэлэн зохиолын outline, storyboard, section code үе шатыг ашиглана. Qwen хэсэг тус бүрд 7 дүрс, 3 хөдөлгөөнөөс сонгоно. Manim тогтмол загвараар зурна. Үүлэн API, дурын Python код, гадаад медиа хайлт ашиглахгүй. |

Таван сонголт бүгд MP4, WAV, SRT гаргана. Хувийн зургийг зөвхөн Motion Canvas болон үндсэн Canvas экспортод ашиглана. ZIP нь бичвэр, өнгө, хугацааны өгөгдөл, дахин засварлах эх загварууд болон яриа, хадмал агуулна. ZIP доторх Motion Canvas төслийг гаднаас засварлахад Node.js, npm хамаарлууд тусдаа шаардана.

## Эх кодоос турших

Дараах командыг цэвэр хуулбарын үндсэн хавтсанд Windows PowerShell-оос ажиллуулна. Хамаарлууд болон загварыг бэлтгэхэд интернэт хэрэгтэй.

```powershell
python -m pip install -r desktop/requirements.txt
python -u tools/offline_runtime.py
python tools/prepare_agent.py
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

`runtime` бэлэн бол бэлтгэх эхний урт алхам болох `tools/offline_runtime.py`-г алгасаж болно. Дууны багцгүй эх кодын хувилбарт өөрийн бичлэг сонгоно.

## Windows шалгалт

1. Суулгахын өмнө `verify_runtime.py` загварын хэшийг нягталж хоёр үзэгдэлтэй, туршилтын дуутай төсөл таван хөдөлгүүрээр гаргана. `test_editor.py` Chromium дотор загварын чагт болон хөдөлгүүр сонгох товчийг шалгана. Энэ хэсэгт файлын цонх, загварын хариу, эцсийн экспортыг орлуулж туршина.
2. Суулгацыг Windows дээр ажиллуулаад програм болон багцын хэрэгслүүдийн гадагш хандах сүлжээг түр хааж, PATH-д зөвхөн Windows-ийн системийн хавтсуудыг үлдээнэ. `--offline-test` нь суулгасан Qwen болон монгол VITS хоолойг ашиглан таван MP4 гаргана. FFprobe, FFmpeg-ээр дүрс, дуу, 30 кадр/с, хугацаа, хоёр өөр үзэгдэл, WAV, SRT-г шалгана.
3. `--self-test` нь засварлагчийн хоёр горимыг нээж, 1080p видео гарган дотоод 78 хоолойг туршина. Суулгацын архив болон туршилтын `Rainy-Studio-Preview` архивыг бүх алхам амжилттай дууссаны дараа байршуулна. Үр дүнгийн тайлан `engines/offline.json` дотор бий.

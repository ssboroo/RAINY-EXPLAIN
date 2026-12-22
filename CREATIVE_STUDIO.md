# Засварлагчийн бүтэц

## Дүрс ба дуу

`desktop/workspace.py` нь түр профайлтай Edge эсвэл Chrome цонх нээнэ. Playwright хүсэлтийг дотооддоо барьж зөвхөн засварлагчийн файл болон идэвхтэй ярианы WAV өгнө. Вэб сервер сонсох порт нээхгүй. Текст, зураг, тохиргоог код болгон ажиллуулахгүй.

`desktop/web/draw.js` нь кадрын дугаараас дүрс, хөдөлгөөн, шилжилт зурна. Түүнийг засварлагч, бие даасан HTML тоглуулагч, MP4 экспорт хамт ашиглана. Үндсэн MP4 экспорт CPU дээр ажиллаж, JPEG кадруудыг санамжид дарааллаар дамжуулан FFmpeg-ээр H.264/AAC болгоно.

`engine.assemble` нь 48 кГц яриаг 1600 сорьцын алхамтай болгож, үзэгдэл бүрийн ард 10 кадрын завсар нэмнэ. Тэр кадрын тоогоор таймлайн, SRT, видео гарна. Яриа, хурд, хоолой, бичлэгийн зам эсвэл бичлэгийн шинэчлэгдсэн хугацаа өөрчлөгдвөл дараагийн боловсруулалтад дууг шинээр үүсгэнэ. Хөгжмийг ярианы үед автоматаар намсгана.

## Хөдөлгүүрүүд

| Хэрэгсэл | Холболт | Суулгах зүйл |
| --- | --- | --- |
| Canvas, JavaScript, FFmpeg | Урьдчилж харах, MP4, HTML | Windows багц болон Edge эсвэл Chrome |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | Core-ийн easing болон Vector2 ашиглан хөдөлгөөн тооцно. ZIP дотор TypeScript ба Vite төсөл бий. | Core суулгацад багтана. Тусдаа төсөл засахад Node.js хэрэглэнэ. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Хугацаатай HTML хэсгүүд, командын мөрөөс MP4 | `hyperframes` |
| [GiveMotion](https://github.com/givemotion/givemotion) | HTML дараалал, хөдөлгөөн, командын мөрөөс MP4 | `givemotion`, Chrome болон FFmpeg |
| [Manim](https://github.com/ManimCommunity/manim) | Тогтмол Python загвар, тусдаа JSON өгөгдөл, MP4 | `manim` болон түүний хамаарлууд |
| [Code2Video](https://github.com/showlab/Code2Video) | `storyboard.json` дахь sections, lecture_lines уншина. Зохиол ба сэдвийн жагсаалт гаргана. | JSON солилцоонд агент, түлхүүр хэрэггүй. Гадаад агент дуудахгүй. |
| [Qwen2.5 Coder](https://ollama.com/library/qwen2.5-coder:0.5b) | Зургаа хүртэл үзэгдлээр өнгө, хөдөлгөөнийг JSON хэлбэрээр сонгоно. Эх бичвэр, тоог өөрчлөхгүй. | Ollama-г ажиллуулаад «Qwen татах» эсвэл `ollama pull qwen2.5-coder:0.5b` |

Гадаад командууд PATH дээр олдвол экспортод нэмэгдэнэ. Жишээ нь Node.js, Chrome, FFmpeg бэлэн орчинд `npm install -g hyperframes givemotion` командаар хоёр хэрэгсэл суулгаж болно. Засварлагчийг дахин нээнэ. Гадаад хэрэгслүүдийн хамаарал болон анхны таталт тусдаа байна.

Гадаад загварууд нь гарчиг, бичвэр, өнгө, үзэгдлийн хугацаанд тулгуурлана. Зураг, хөдөлгөөнийг Canvas дээрхтэй яг адил гаргах бол үндсэн MP4 сонгоно. CLI экспортоор гарсан дүрсийг FFmpeg яриа, хөгжимтэй нэгтгэнэ. ZIP дотор тусдаа ярианы WAV болон SRT бий.

## Эх кодоос ажиллуулах

Windows x64, Python 3.11, Node.js 22, Edge эсвэл Chrome ашиглана. Нэмэлт хөтчийн замыг RAINY_BROWSER хувьсагчаар тохируулж болно.

```powershell
python -m pip install -r desktop/requirements.txt
npm install --no-save --no-package-lock '@motion-canvas/core@3.17.2' esbuild@0.25.12
npx --no-install esbuild desktop/motion-entry.js --bundle --minify --outfile=desktop/web/motion.js
$env:PYTHONPATH = "$pwd;$pwd/desktop"
python -m unittest discover -s desktop -p "test_*.py"
python desktop/test_explain.py
python desktop/studio.py
```

Дууны багцыг эх кодод хадгалдаггүй. Багцгүй үед өөрийн бичлэг оруулах эсвэл чанга яригчийг унтрааж хөдөлгөөнөө үзнэ. Суулгацын угсралт болон суулгасан программаар яриа, MP4 турших алхмууд [studio.yml](.github/workflows/studio.yml) дотор бий. Нэмэлт хөдөлгүүрийн туршилт [renderer-checks.yml](.github/workflows/renderer-checks.yml) дотор бий.

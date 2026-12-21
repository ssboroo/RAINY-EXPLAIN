# ТОГЛООД СУР · RAINY EXPLAIN

Private multi-teacher pilot with a Mongolian interface. Lessons can share one student and parent login via explicit roster enrollment. Run on a private machine with Docker and a persistent volume.

```sh
umask 077
test -f .env || printf 'TEACHER_KEY=%s\n' "$(openssl rand -hex 32)" > .env
docker build -t rainy-explain .
docker run --rm --env-file .env -p 127.0.0.1:8000:8000 -v rainy-data:/srv/data rainy-explain
```

Open http://127.0.0.1:8000 and enter the value of TEACHER_KEY. Keep it private. Upload a text PDF (10 MB, first 40 pages, first 24,000 characters) or paste prose. Up to 12 low-text pages use Tesseract Mongolian + English OCR. Check extracted content before sharing. Review the generated answer key before inviting learners. Create a pseudonym per learner and privately distribute the separate student and parent keys. Anyone holding a key has its permissions. Print the parent report from the browser. One scored submission per activity. Students submit exercise answers once and teachers give written feedback. The parent can read it. CSV export and key rotation are available in the lesson.

## Integrations

- [Game-Anything](https://github.com/HKUDS/Game-Anything/tree/4dcacbef446eb20dc23953ffb70c71d76c7805d0/harness/agent-api/examples/market/game) ga-kernel.js tracks moves for six classroom activities, with separate practice, race and graded sessions. No arbitrary generated code execution.
- [Explainer Video](https://github.com/doorlessai/explainer-video/tree/54a75ec737d3f184998b5efeff1e823d6253c048/core/runtime) motion.js drives a custom animated text and orbit scene with burned-in Mongolian text. Pillow and FFmpeg produce H.264 1080p at 24 fps. The upstream template gallery is not bundled. See both MIT notices.
- [BoroDUB](https://github.com/ssboroo/BoroDUB/tree/74b04168f2e3f10501c77ac85566e9e598e19e27) is external. In an environment with its dependencies and licensed weights, set BORODUB_WORKER to the absolute engine/borodub_worker.py path, BORODUB_PYTHON to its Python executable, VOICE_MODEL to the model directory, VOICE_ENGINE to oron or vits and SPEAKER to female, male or the exact VITS ID. Paths must exist inside the runtime. The base Docker image contains no speech packages or weights. Docker defaults to the eSpeak NG Mongolian voice when the BoroDUB worker is unset. Native runs without ESPEAK_BIN or BoroDUB are silent. A configured synthesis failure stops export.
- For AI generation set OLLAMA_MODEL to an installed Mongolian-capable model and OLLAMA_URL to a trusted local Ollama origin reachable by the app (default http://127.0.0.1:11434). The first 12,000 characters are sent to that endpoint. Without it, three or more short distinct sentences produce extractive fill-in-the-blank questions. Check correctness before use.

## Verification

On Python 3.12 with Node 18+, Poppler, Tesseract (mon + eng), FFmpeg and DejaVu Sans installed:

```sh
pip install -r requirements.txt reportlab
node --check static/app.js
node game.test.mjs
python -m unittest -v
```

Use one process. SQLite and exported videos live under DATA_DIR (default data). Back up the volume privately. Interrupted renders are queued again on restart. Failed exports can be retried in the teacher UI. Keep this pilot private until TLS, perimeter rate limits, retention, tenant lifecycle, payment reconciliation, monitoring and capacity tests are in place.

## Windows and operations

Install Docker Desktop with Linux containers. Run `./start.ps1` in PowerShell in this directory. It generates a private .env only if missing, builds the image, and opens the site. The value after TEACHER_KEY= in .env is your administrator key. On Linux create .env as above and run `docker compose up --build -d --wait`. The Compose volume is separate from a manual docker run volume. Back up an existing installation before migrating. Never run two app processes on the same database. Stop with `docker compose down` and preserve the volume.

The administrator issues teacher keys once. Teachers have isolated libraries. Disabling a teacher blocks teacher login, while existing pupil and parent keys continue working until rotated or the lesson is deleted. All students in one lesson see pseudonyms and game scores. Use fake data for trials. Protect database backups as secrets. The root teacher retains pre-migration lessons.

## Teaching and media

- Arithmetic accepts at least three integer addition, subtraction or multiplication problems. For vocabulary enter at least three pairs such as “water — ус”, one per line. Other text uses the model or cloze exercises. With Ollama, a title alone can generate a draft. Review generated facts, distractors and the answer key.
- Interactive checkpoints pause in the web player. A downloaded MP4 plays continuously. Scene selection includes animated arithmetic, timeline, vocabulary, science and perspective graphics. Downloadable SRT captions follow narration boundaries. The custom “Усны эргэлт” title preset assumes evaporation, condensation, rain and runoff in that order. Run `python demo.py` to reproduce the example under data/demo.
- Docker builds [eSpeak NG](https://github.com/espeak-ng/espeak-ng/tree/fe4ad0aa63a91d1ba3b90bb634e6aead00cd8aba) as a separate executable. For native use set ESPEAK_BIN to an executable supporting -v mn. Keep the upstream GPL terms and corresponding source available if redistributing the binary. OCR data comes from [Tesseract](https://github.com/tesseract-ocr/tessdata_fast). For native testing install mon and eng data, then run `sh verify.sh` after installing reportlab.
- Docker includes the command-line tools. A host Ollama instance requires an address reachable inside the container. Do not expose it publicly. BoroDUB requires a separately provisioned Python environment and model.

## Optional teacher billing

Off by default. Set QPAY_ENABLED=1, QPAY_URL to the merchant HTTPS base including /v2, QPAY_USER, QPAY_PASSWORD, QPAY_CODE and PUBLIC_URL (HTTPS origin). Validate with a merchant test account first. [QPay documentation](https://developer.qpay.mn/mn/docs/merchant). A verified exact 29,900 MNT invoice gives 30 days of new lesson creation. Existing lessons stay accessible. The administrator is exempt. Student and school prices remain proposals. The current adapter supports one exact payment per invoice. No partial payments, refunds, recurring charges or automatic expired-invoice replacement. Do not enable live payments before merchant acceptance testing.

## Unified website

One URL serves the full classroom. Use the login on the home page for all roles. To teach an existing group another lesson, create the new lesson and choose the previous lesson under “Ангийг холбох”. This links the roster and keeps previous keys without sharing scores, exercises or answers between lessons. Two users with the same nickname are never merged automatically. Existing independent classes remain separate. Key rotation applies to every linked lesson. A student or parent with multiple lessons sees an overview at login.

For local AI on the same website use `./start.ps1 -AI` or `docker compose -f compose.yaml -f compose.ai.yaml up --build -d --wait` after creating .env. The first start downloads Qwen3 4B and caches it in a private volume. Only the website port is exposed. In this configuration test generation with `docker compose exec classroom python check_model.py`. The teacher should check the generated material and sequence before sharing. Starting without -AI skips the Qwen download.

## Narration and video

The server prepares spoken forms for Mongolian numbers, common units, arithmetic and abbreviations. It applies high-pass filtering, de-clicking, dynamics and loudness control before AAC encoding. The written text remains unchanged. Tests and video demos with ESPEAK_BIN use the synthetic baseline. With a BoroDUB worker set VOICE_ENGINE=vits and either an exact SPEAKER or VOICE_INDEX (default 0). The pinned upstream synthesis check is in neural_check.py. No neural weights are bundled or retrained. Review model and speaker permissions before distribution. For custom school materials check homographs, pronunciation and meaning manually.

Topic mode uses Ollama to write short narration and the classroom server to derive test items. PDF and supplied text use local extraction by default. Set OLLAMA_FULL_CARDS=1 to opt into the more resource-intensive model-generated exercises. A response that fails validation is rejected.

### Neural runtime

Review the [pinned voice model](https://huggingface.co/Bokhbat/mongolian-vits-tts/tree/61ec0fb022be472719954a2ee29949da33c32cfd), speaker permissions, dependencies and resource needs first. For a local trial, Windows users with Docker Desktop and recent Compose can run `./start.ps1 -AI -Dub`. Linux equivalent: `docker compose -f compose.yaml -f compose.ai.yaml -f compose.dub.yaml up --build --wait -d classroom`. This neural build fetches BoroDUB and the external model; requires several GB, Python packages and Docker BuildKit. It still serves a single URL. Use VOICE_INDEX in .env to select a voice from the installed speaker list. Windows defaults to the neural voice. Use ./start.ps1 -Lite to start with eSpeak NG. Linux compose without compose.dub.yaml keeps eSpeak NG. Do not redistribute trained weights as part of the classroom package.

The integrated topic UI now generates an editable draft first. A teacher must verify the text before generating media. Repetition detection is heuristic. The water cycle uses the reviewed lesson in demo.py. Generated examples may have incorrect Mongolian phrasing or facts even when the JSON structure is valid.

### Даалгавар хянах

Хичээлээ нээгээд «Асуулт, хариулт засах» товчийг дарна. Ногооноор тэмдэглэсэн талбарт зөв хариултыг бичнэ. Тоглоом, шалгалтын сонголт, дасгал, жишиг хариултыг засаж хадгалаад сурагчаа нэмнэ. Эх бичвэр болон видео өөрчлөгдөхгүй. Сурагч нэмсэн эсвэл сурагчтай анги холбосон хичээлийн даалгавар түгжигдэнэ.

Сурагч тоглоом, шалгалт эсвэл өөр хичээл рүү шилжихэд илгээгээгүй дасгалын хариулт тухайн цонхны санах ойд үлдэнэ. Хөтчөө хаах, хуудсаа дахин ачаалах, системээс гарахад ноорог арилна.

### Монгол дуу оруулга

Windows дээр `./start.ps1` ажиллуулахад BoroDUB болон монгол VITS загварыг анхны суулгалтаар татна. Гарчгаас ноорог бичүүлэх бол `./start.ps1 -AI` хэрэглэнэ. Хөнгөн хувилбарыг `./start.ps1 -Lite` тушаалаар сонгоно.

Багшийн самбарт хоолой болон унших хурдыг сонгоод «Жишээ сонсох» товчийг дарна. Хуучин хичээлээ нээгээд «Видео студи» товчоор дахин уншуулна. Видео бэлтгэх үед үзэх боломж түр хаагдана. Амжилтгүй бол өмнөх видеог хэвээр үлдээнэ. Дуу шинэчилсэн хичээлд анхны видеоноос гадна хоёр хүртэлх хувилбарын зай шаардлагатай. Шинэ дууны тохиргоо хичээл тус бүрд хадгалагдана.

### Видео студи

Бэлэн хичээлийн «Видео студи» товчийг дарж хэсгийн дугаараа сонгоно. Дүрсийг автоматаар сонгуулах эсвэл түлхүүр үг, нарны аймаг, эргэлдэх шоо гэсэн загвараас сонгож болно. Дүрсний жишээ нь тухайн хэсгийн 70 хувьд харагдах кадр. Хичээлийн анхны өгүүлбэр нь хадмалд хэвээр үлдэнэ. Гадаад нэр, товчлол, тооны дуудлагыг засахдаа «Унших бичвэр» талбарт тухайн хэсгийн өгүүлбэрийг бүтнээр нь оруулна. «Энэ хэсгийг сонсох» товчоор сонсож шалгана. Бүх хэсгийг хянаад «Видео шинэчлэх» товчийг дарж хадгална. Хадгалахаас өмнө хуудаснаас гарвал засвар арилна.

Хоолой болон унших хурд хичээлд бүхэлд нь үйлчилнэ. VITS загварын тохиргоонд байгаа тохиолдолд inference_noise_scale_dp, inference_noise_scale утгыг тус тус 0.45, 0.55-аар хязгаарлана. Эх загвар өөрчлөгдөхгүй. Урт уншлагыг үг, цэг таслалаар хэсэгчлэн уншиж, богино завсар оруулан 48 кГц дуу болгон нэгтгэнэ. Видео үзэхдээ хэсгийн цагийг дарж шууд шилжинэ.

## Багшийн бүртгэл, хяналт

«Багшаар бүртгүүлэх» хэсэгт нэрээ бичнэ. Нууц түлхүүрээ хадгалж, зөвхөн найман тэмдэгттэй бүртгэлийн дугаараа админд өгнө. Админ дугаарыг тулгаж зөвшөөрөх эсвэл татгалзах боломжтой. Хүлээгдэж буй хүсэлт долоо хоног хүчинтэй. Нэг хаягаас цагт тав хүртэлх хүсэлт хүлээж авна. Сурагч, эцэг эхийн эрхийг багш ангиасаа үүсгэнэ.

PDF сонгосны дараа «PDF бичвэрийг хянах» товчоор танигдсан эхийг засна. «Жишээ · Үрийн соёололт» хэсгийн эх болон хичээлийн төрлийг хэвээр үлдээвэл бэлтгэсэн таван хэсэг, тоглоом, шалгалт, дасгалыг ашиглана. Эхийг өөрчилбөл ердийн үүсгэгч ажиллана. Тооцооны бодлого, хувь, ургамлын өсөлт болон түлхүүр үгсийн дүрслэлийг агуулгаар сонгоно. «Видео студи» дотроос хэсэг бүрийн дүрслэлийг сольж болно.

Админы «Системийн хяналт» хэсэгт видеоны төлөв, дискний сул зай, нөөцийн тоо болон сүүлийн огноо харагдана. QPay идэвхтэй үед төлбөрийн дэлгэц нээлттэй байвал арван минут хүртэл давтан шалгана. Бодит төлбөрийг зөвхөн худалдааны байгууллагын тохиргоо, туршилт хийсний дараа нээнэ.

## Нөөцлөх, сэргээх

Сайт асахад 30 секундын дараа, цаашид цаг тутам сүүлийн хуулбарыг шалгана. 24 цаг өнгөрсөн бол шинээр нөөцөлнө. Админ хүссэн үедээ «Одоо нөөцлөх» товч дарж болно. Сүүлийн долоон баталгаажсан ZIP хадгалагдана. Compose-д тусдаа snapshots эзлэхүүн ашиглана. Нэг компьютерийн диск эвдэрвэл хоёулаа алдагдах тул нөөцөө хаалттай өөр төхөөрөмж рүү хуулна. Нөөцөнд сурагчдын түлхүүр, дүн, хичээл, идэвхтэй видео болон хадмал орно. Нууц тохиргоотой .env файлыг тусад нь хамгаална.

Нөөцийг контейнерээс хуулахдаа дараах тушаалыг ашиглана.

```sh
docker compose cp classroom:/srv/backups ./private-backups
```

Сэргээхдээ өөрийн үүсгэсэн ZIP сонгож, доорх замыг жинхэнэ нэрээр солино. Шинэ хавтас өмнө нь үүсээгүй байх ёстой. Хуучин санг дарж бичихгүй.

```sh
python maintenance.py restore private-backups/ARCHIVE.zip restored
```

Шинэ сангаа шалгахдаа тусдаа орчинд DATA_DIR-ийг restored хавтасны үнэмлэхүй замаар тохируулж, өмнөх TEACHER_KEY-гээ ашиглана. Docker ашиглавал шинэ хавтсыг /srv/data замд холбож, контейнерийн 10001 дугаартай хэрэглэгчид унших, бичих эрх өгнө. Сэргээсэн хувилбарын хичээл, дүн, видео нээгдэж байгааг шалгатал хуучин сангаа хадгална.

## Тоглоомын сан

Бичвэр эсвэл PDF оруулж «Тоглоомыг эхээс автоматаар сонгох» тохиргоог ашиглана. Үгийн хос, гарчиг, бодлого, он, түлхүүр үгээр тохирох төрлийг сонгоно. Тохирох шинж тэмдэг олдохгүй бол хугацаатай сорил сонгогдоно. Багш төрлийг гараар сонгож болно. Хичээлийн асуулт, сонголтуудыг ашиглан тоглоомын үе бүрийг үүсгэнэ. Сурагч урихаас өмнө «Багшийн туршилт» товчоор тоглож үзнэ.

| Төрөл | Үйлдэл |
|---|---|
| Тооны арлууд | Сумтай товч ба Enter ашиглаж эсвэл шууд дарж зөв хариутай арал руу үсэрнэ. |
| Үсгийн эвлүүлэг | Үсгийн хавтангаар үг бүтээнэ. Мөн гараас бичих, сонголт харах боломжтой. |
| Цаг хугацааны аялал | Газрын зургаас өртөөгөө дурын дарааллаар сонгоно. |
| Үгийн хос | Зүүн талын утгыг баруун талын үгтэй тааруулна. |
| Сорилын цаг | Сонголтыг хасаж, буцааж сэргээнэ. Нэг асуултын 30 секунд нь дасгалын зорилт. |
| Туршилтын өрөө | Усны төлөв эсвэл сорьцын хувийг өөрчилж ажиглалтаа тэмдэглээд асуултад хариулна. |

Оноотой аяллын хариулт бүр серверт хадгалагдана. Хадгалсан сонголтыг өөрчлөхгүй. Бүх үеийг дуусгаад «Оноогоо бүртгэх» товчийг нэг удаа дарна. Зөв хариулт бүр 10 оноотой. Бүгд зөв бол гурван од, 65 хувиас дээш буюу тэнцүү бол хоёр од, бусад эерэг оноонд нэг од өгнө. Дараа нь дүнгээ өөрчлөхгүйгээр давтах, хичээлийн зургаар есөн хэсэгтэй эвлүүлэг тоглох, ижил зураг олох боломжтой.

### Ангийн уралдаан

Багш хичээлд сурагч нэмээд 1, 2 эсвэл 5 минутын хугацаа сонгон эхлүүлнэ. Сурагч тухайн хичээлдээ нэвтэрч «Уралдах» товч дарна. Бүгд нэг серверт холбогдоно. Серверийн цагаар хугацааг тооцож, ойролцоогоор гурван секунд тутам самбарыг шинэчилнэ. Зөв хариултын тоогоор эрэмбэлнэ. Тэнцвэл илүү олон асуултад хариулсан, дараа нь сүүлийн хариултаа эрт илгээсэн сурагч түрүүлнэ. Уралдаан ижил даалгаврыг ашигладаг учраас давтлагаар ашиглахад тохиромжтой. Шинэ уралдаан эхлэхэд өмнөх уралдааны самбар солигдоно. Сурагчийн албан ёсны дүн хэвээр үлдэнэ.

### Туршилт, тараах жишээ

Хамаарлууд болон Playwright Chromium суулгасан орчинд `python arcade_browser.py` ажиллуулахад тусдаа түр сан үүсгэн зургаан тоглоом, ахиц, зураг, хоёр сурагчийн уралдааныг шалгана. Энэ туршилтад видео кодлох ажлыг алгасна. `sh verify.sh` нь сервер, тоглоомын дүрэм, дүрс болон дууны шалгалтыг ажиллуулна.

`python offline_demo.py RAINY-Games.html` тушаалаар интернэтгүй тоглох жишээ гаргана. Бэлтгэсэн асуулт, хариу, зургийг дотроо агуулсан тул зөвхөн дадлагад ашиглана. Бодит ангийн өгөгдөл, нэвтрэх түлхүүр орохгүй.

### Хичээлээс шинэ тоглоом зохиох

Windows дээр Docker Desktop ажиллаж байх үед төслийн хавтсанд PowerShell нээгээд `./start.ps1 -AI` ажиллуулна. Дууны том загвар татахгүйгээр турших бол `./start.ps1 -AI -Lite` хэрэглэнэ. Эхний суулгалтаар Game-Anything, Chromium болон Qwen3 4B татагдана.

1. Багшийн эрхээр хичээлээ нээгээд доод хэсгийн «Хичээлийн тусгай тоглоом» руу очно.
2. Хүсвэл санаагаа бичээд «Тоглоом зохиох» дарна. «Уур, үүл, борооны хувирлыг харуул» гэх мэтээр бичиж болно.
3. Нооргийг тоглож, хичээлийн агуулга зөв эсэхийг шалгана. «Шинээр зохиох» нь өмнөх нийтэлсэн тоглоомыг солихгүй.
4. «Сурагчдад нээх» дарсны дараа сурагч тухайн хичээлээ дахин нээж тоглоно. Дадлагын оноо дүнд орохгүй. «Сурагчдаас нуух» нь ангид нэвтрэх эрхийг өөрчлөхгүй.
5. «HTML татах» дарвал тоглоом нэг файлд хадгалагдана. Татсан хуулбар интернэтгүй ажиллана. Хуваалцсан хуулбарыг сайтаас буцааж нуух боломжгүй.

[Game-Anything native](https://github.com/HKUDS/Game-Anything/tree/c0eec31ecdd1fc754245c0d2a94dd61375971474) төслийг тусдаа түр хавтсанд үүсгэнэ. Загварт зөвхөн хичээлийн гарчиг, тайлбарын хэсэг, багшийн санааг өгнө. Загвар дөрвөн нөөц, 4–6 үйлдэл, зарцуулалт, гарц, зорилгыг зохионо. Сервер хожих хамгийн богино замыг хайж, тухайн замаас гурваар олон нүүдэл олгоно. Загварын бичсэн кодыг ажиллуулахгүй. Энэ хувилбар нөөц хувиргах бодлогод зориулагдсан.

`ga verify --profile portfolio --level basic` багц болон хөтөч дээрх хожил, дахин эхлүүлэлтийг шалгана. Хичээлийн үнэн зөвийг багш хянана. Шалгалт унавал өмнөх хувилбар хадгалагдана. Тоглоомын дүрэм, нийтэлсэн хувилбар хичээлийн өгөгдлийн санд хадгалагдана. Түр төслийг устгана.

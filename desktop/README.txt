RAINY EXPLAIN 4.2 • Windows 10/11 x64

Rainy-Explain-4.2-Offline-Setup-x64.exe файлыг ажиллуулна. Интернэтгүй үед ч бүрэн суулгана.
Хөтөч, Qwen, монгол дуу болон таван хөдөлгүүр, гурван шинэ горим хамт сууна. Программын runtime, voice хавтсыг бүү зөөгөөрэй.
Хуучин горимд RAINY-Video-Studio.exe --classic командаар орно. Дууны voice хавтсыг EXE-тэй хамт байлгана.

1. «Шинэ» дээр дарж гарчиг, яриагаа оруулна. 1–60 үзэгдэл, нэг үзэгдэлд 155 хүртэл тэмдэгт багтана.
2. Зүүн талын үзэгдлийг чирж дарааллыг өөрчилнө. Баруун талд гарчиг, яриа, өнгө, шилжилтийг засна.
3. «Медиа» хэсгээс зураг, өөрийн яриа, «Дуу» хэсгээс хоолой, хурд, арын хөгжмийг сонгоно.
4. «Яриа тааруулах» товчоор үзэгдлийн хугацааг яриагаар тооцно. Зай авах товчоор тоглуулж, түр зогсооно.
5. «Экспорт» хэсэгт MP4, ярианы WAV, SRT хадмал, дуугүй HTML эсвэл эх төслийн ZIP сонгоно.
6. Ctrl+S товчоор .rainy хадгалж, Ctrl+O товчоор нээнэ. Зураг, бичлэг, хөгжмийн эх файлуудыг бүү зөөгөөрэй.
7. «Шинэ» цонхонд Qwen-ээр өнгө, хөдөлгөөн сонгуулах тохиргоо анхнаасаа идэвхтэй. Чагтыг авбал түлхүүр үгээр сонгоно.
   Qwen2.5 Coder 0.5B (397 808 000 байт) нь CPU дээр ажиллана. Загвар татах, Ollama суулгах, API түлхүүр авах шаардлагагүй.
8. «Хиймэл оюун» хэсгээс Motion Canvas, HyperFrames, GiveMotion, Manim, Code2Video хөдөлгүүрийн нэр дээр дарж MP4 хадгална.
   «Экспорт» цэснээс мөн сонгож болно. Гарчиг, хугацаа, өнгө, яриа, хөгжмийг ашиглаж WAV, SRT хамт хадгална.
   Өөрийн зурагтай бол үндсэн MP4 эсвэл Motion Canvas сонгоно. Бусад хөдөлгүүр өөрийн дүрслэлтэй.
   Code2Video нь зохиолыг хэвээр үлдээж, Qwen-ээр хэсэг бүрийн хөдөлгөөн, дүрсийг сонгуулж Manim-аар зурна.

9. Ctrl+I дарж зураг, богино видео эсвэл GIF давхарлана. «Медиа → Дүрс» дотроос 25 тэмдэг сонгоно.
   Үзэгдэлд нэг давхарга тавина. Байрлал, хэмжээ, тодролыг тохируулна. Бичлэг дуугүй давтагдана.
   Давхарга бүх MP4-д харагдана. HTML, ZIP-д орохгүй. Скрипт, гадаад холбоосгүй статик SVG сонгоно.
10. «Дуу» хэсэгт өнгө аяс, өндөр, хурд, завсрыг тохируулна. Үзэгдэл бүрд өөр хоолой сонгож болно.
    Дуудлага засахдаа өгүүлбэрийг бүтнээр нь оруулна. Хадмал хэвээр үлдэнэ. Ctrl+Enter дарж сонсоно.
11. F1 дарж 22 товчлолыг харна. Shift болон сумтай товчоор үзэгдэл солино. Ctrl+E дарж экспорт нээнэ.

16:9 1920×1080, 9:16 1080×1920, 1:1 1080×1080. 30 кадр/сек, H.264, AAC. WAV нь 48 кГц, 16 бит.
Өөрийн бичлэг сонгоход хэсэг бүрд 80 секундээс богино WAV, MP3, M4A, OGG эсвэл FLAC файл хэрэгтэй.
Есүй, Бат нь онлайн сонголт. Зөвшөөрсний дараа тайлбарын текст Microsoft руу илгээгдэнэ.
Дүрслэл нь хөдөлгөөнт тайлбар зураг болон таны оруулсан зургууд. Бэлэн киноны яриаг орчуулахгүй.

Mongolian VITS TTS by Bokhbat, Apache 2.0, converted to ONNX. See voice/NOTICE.txt and voice/LICENSE.txt.
ONNX Runtime (MIT), NumPy (BSD). eSpeak NG is the basic offline voice.
Source and notices
https://github.com/ssboroo/RAINY-EXPLAIN/tree/main/desktop
eSpeak NG, GPL-3.0-or-later, separate executable, unmodified upstream
https://github.com/espeak-ng/espeak-ng/tree/fe4ad0aa63a91d1ba3b90bb634e6aead00cd8aba
FFmpeg 7.1 with libx264, GPL, via imageio-ffmpeg 0.6.0
https://github.com/imageio/imageio-ffmpeg/tree/v0.6.0
https://ffmpeg.org/releases/ffmpeg-7.1.tar.xz
https://www.videolan.org/developers/x264.html
Python, Pillow, PyInstaller and edge-tts retain their respective licenses.


Tabler Icons — https://github.com/tabler/tabler-icons, MIT. See Tabler-LICENSE.txt.

Motion Canvas Core and 2D — Motion-Canvas-LICENSE.txt and Motion-Canvas-2D-LICENSE.txt
Qwen2.5 Coder and llama.cpp — runtime/ai/Qwen-LICENSE.txt and runtime/ai/llama-LICENSE.txt
Node.js, HyperFrames and GiveMotion — runtime/js/Node-LICENSE.txt, HyperFrames-LICENSE.txt and node_modules/givemotion/LICENSE
Chromium — runtime/Chromium-LICENSE.txt and third-party notices in the browser and shell folders
Manim Community and dependencies — runtime/python/Lib/site-packages
Code2Video (adapted local outline, storyboard and section generator) — runtime/code2video/LICENSE and UPSTREAM.txt
Playwright for Python (Apache-2.0) — https://github.com/microsoft/playwright-python

AI · 2D, AI · 3D, AI · 2D + 3D горимуудыг «Хиймэл оюун» цэснээс сонгоно.
Cinetic Studio v3 motion.py — Leonxlnx/cinetic 3f7836b6b7b49f09c4b9768d8930b1ca8004164b, MIT, Cinetic-LICENSE.txt
Three.js 0.180.0 — Three-LICENSE.txt
HyperFrames motion runtime 0.10.63 — Apache-2.0

Засварлагч Qt-ийн өөрийн цонхонд нээгдэнэ. Дүрслэлийн хөдөлгүүрүүд арын горимд Chromium ашиглана. Нээхэд алдаа гарвал %LOCALAPPDATA%/RainyExplain/startup.log файлыг шалгана.

1. Үзэгдлээ сонгож «AI найруулга» дээр дарвал зөвхөн тэр хэсгийн хөдөлгөөн, өнгө өөрчлөгдөнө.
2. «3D загвар» жагсаалтаас сонгох эсвэл «3D биет засах» хэсэгт тайлбар бичиж Qwen-ээр эд анги зохиолгоно. Байрлал, хэмжээ, өнгө, эргэлтийг шалгаж «Хэрэглээд үзэх» дээр дарна. Гараар 192 хүртэлх эд анги нэгтгэж болно. GLB товч сонгосон биетийг тусдаа файл болгоно.
3. 3D загвар AI · 3D болон AI · 2D + 3D горимд харагдана. Бусад хөдөлгүүр өөрийн загвар ашиглана. Туршилтын тоглуулагч нь хэмжээг гурав дахин багасгаж, түр файл үүсгэдэг. Эцсийн видео анхны хэмжээгээр гарна.
4. AI нь геометр эд ангиар биет зохионо. Хэлбэрийн нарийвчлал тайлбар, загварын сонголтоос хамаарна. Qt for Python / PySide6 6.9.3 (LGPLv3) болон Qt WebEngine нь тусдаа сангаар суулгагдана. https://www.qt.io/licensing/open-source-lgpl-obligations

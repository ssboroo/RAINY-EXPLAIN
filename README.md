# RAINY EXPLAIN 6.0 Commercial

Windows 10/11 x64 дээр монгол яриатай Explainer Video бүтээнэ. Нэг суулгацад **Rainy** хоолой, llama.cpp, Chromium, Python, Node.js, FFmpeg болон **133 Explainer Video стиль** багтана. Локал Qwen3 загварыг «Локал AI татах» хэсгээс сонгож татна. Өгөгдмөл санал болгох загвар нь **Qwen3 1.7B**.

## Суулгах

1. GitHub-д нэвтэрч [RAINY EXPLAIN угсралтууд](https://github.com/ssboroo/RAINY-EXPLAIN/actions/workflows/studio.yml)-аас 6.0 хувилбарын амжилттай ажлыг нээнэ.
2. **Artifacts** хэсгээс туршилтын `RAINY-Explain-6.0-Test-Win64` эсвэл борлуулалтын `RAINY-Explain-6.0-Commercial-Win64` багцыг татаж задална.
3. `Rainy-Explain-6.0-Commercial-Setup-x64.exe` файлыг ажиллуулна. Идэвхжүүлсний дараа EXE-ийн дэргэдэх `runtime`, `voice` хавтас хэрэгтэй.

Суулгацад Qwen GGUF багтахгүй. Татсан файлын бүрэн бүтэн байдлыг шалгах бол PowerShell-д `Get-FileHash .\Rainy-Explain-6.0-Commercial-Setup-x64.exe` ажиллуулж гарсан SHA-256 утгыг `SHA256.txt`-тай тулгана.

## 6.0 · Арилжааны хувилбар

- Лиценз, QPay төлбөр, Telegram мэдэгдэл [commercial/README.md](commercial/README.md) болон [billing/README.md](billing/README.md)-д бий.
- Үндсэн хоолой нь **Rainy · Байгалийн Эмэгтэй (Neural)** ба **Rainy · Байгалийн Эрэгтэй (Neural)**. Интернэтгүй үед **Rainy · Хоолой 1–6** руу шилжинэ.
- Qwen3 1.7B, 0.6B, 4B эсвэл холбосон API нь монгол санааг ойлгоод 133 стилээс нэгийг сонгож, монгол яриа болон Explainer Video тайзыг бүтээнэ.

## Студи

- 133 стилийг 8 ангиллаар шүүж, хайж, картаар сонгоно.
- **AI өөрөө сонгох** эсвэл аль ч стилийг нэг товшилтоор сольж, 16:9 болон 9:16-аар дахин үзнэ.
- Экспортын хажууд түлхүүр дүрсээр лиценз авна. Эхний 1 хоног үнэгүй.
- Видео хөдөлгүүр: [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) (MIT). Foley, `-14 LUFS`, `readcheck` QA багтана.

## Эхний видеогоо гаргах

1. Монгол санаагаа бичнэ.
2. Стиль сонгох эсвэл AI-д үлдээнэ.
3. Rainy хоолойгоо сонгоно.
4. **Экспорт** дарж 1080p MP4 хадгална.

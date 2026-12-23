# RAINY EXPLAIN 5.0 | Арилжааны багц

© 2026 Boroo Boldkhuu · apple.ssboroo@gmail.com

[EULA.mn.txt](EULA.mn.txt) нь хянуулах гэрээний төсөл. Зөвхөн эрх эзэмшигчийн зөвшөөрсөн арилжааны багцад хэрэглэнэ. Өмнө гаргасан хувилбар болон бусдын лицензийг өөрчлөхгүй. Нэг хэрэглэгчийн 5.0 эрхийг хугацаагүй гэж санал болгосон. Худалдан авалтын баримтаар эрхээ нотолно. Идэвхжүүлэх сервер, түлхүүрийн шалгалт байхгүй.

## Windows дээр гаргах дараалал

1. Зохиогч, хамтран бүтээгч, хөрөнгө, загвар болон борлуулах эрхийг баримтжуулж, гэрээг хуульчаар хянуул. Хэрэглэгчид өгөх ThirdParty.txt файлыг бэлтгэ. Түгээх файл бүрийн нэр, хувилбар, эрх эзэмшигч, лиценз, өөрчлөлт, эх авах арга, холбоосыг бич. Ялангуяа eSpeak NG, бодит FFmpeg build-ийн тохиргоо, Qt/PySide6, WebEngine, бүх дам хамаарал, Qwen, VITS дуу, дүрс болон фонтын эрхийг нягтал. Шаардлагатай лиценз, тохирох эх код, угсрах зааврыг бэлдэж, солих эрх болон татах холбоосуудыг турш. Inno Setup-ийн ашиглах нөхцөлийг шалга. Автомат шалгалт зөвхөн сонгосон файлууд байгааг шалгана.
2. Эрх эзэмшигчийн баталгаажсан Code Signing сертификатыг Windows Current User → Personal (My) санд токен эсвэл дэмжигдсэн үйлчилгээтэй холбоно. Хувийн түлхүүр, PIN, PFX-ийг репозиторт бүү оруул. Тухайн сертификатын нийтлэгчийн нэрийг нягтал. Windows SDK SignTool, Inno Setup 6 ISCC болон Python 3.11+ хэрэгтэй.
3. Итгэмжлэгдсэн цэвэр Windows машин дээр [.github/workflows/studio.yml](../.github/workflows/studio.yml) дэх build ажлын dist болон studio.ico бэлэн болох хүртэлх алхмуудыг гүйцэтгэ. dist/voice ба лицензүүдийг багтаа. Хамаарлын эх, хувилбар, хэшийг шалга. Нийтийн CI-д түлхүүр бүү байршуул. Дараахыг төслийн үндсэн хавтсаас ажиллуул.

```powershell
python -m unittest discover -s commercial -v
Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Select Subject,Thumbprint,NotAfter
python commercial/build.py --thumbprint YOUR_40_HEX_THUMBPRINT --notices C:\review\ThirdParty.txt --reviewed
```

4. Зөвхөн хяналт дууссаны дараа --reviewed ашигла. Программ болон Setup-д SHA256 Authenticode, RFC 3161 цагийн тэмдэг хэрэглэнэ. SHA1 thumbprint нь сертификат сонгоход л хэрэглэгдэнэ. Устгагч тусдаа гарын үсэггүй. commercial-output өмнө нь байгаа бол архивла. Шинэ багцыг цэвэр Windows 10/11 дээр суулгаж, нийтлэгч, гэрээ зөвшөөрөх болон татгалзах, офлайн экспорт, устгал, өмнөх хувилбараас шинэчлэхийг шалга. Автоматаар нийтлэхгүй.

[SignTool](https://learn.microsoft.com/windows/win32/seccrypto/signtool) · [Qt LGPL](https://www.qt.io/licensing/open-source-lgpl-obligations) · [FFmpeg](https://ffmpeg.org/legal.html)

MENING HAMYONIM - KOMPYUTER (DESKTOP) ILOVASI

Bu papka PWA ilovasini (../pwa/index.html) Windows, macOS va Linux uchun alohida oynali dasturga aylantiradi (Electron).
Ilova o'z oynasida ochiladi, ish stolida (Desktop) va Pusk menyusida yorlig'i bo'ladi, internet brauzer kerak emas.

1) TAYYOR O'RNATUVCHINI OLISH (eng oson)
   GitHub -> Actions -> "desktop" ishini oching (yoki qo'lda "Run workflow" bosing).
   Ish tugagach "Artifacts" bo'limidan yuklab oling:
     MeningHamyonim-...-win-x64.exe        Windows o'rnatuvchisi (Desktop yorlig'ini o'zi yaratadi)
     MeningHamyonim-...-win-x64-portable   o'rnatmasdan ishlaydigan bitta .exe
     ...-mac-*.dmg, ...-linux-*.AppImage   macOS va Linux uchun
   Imzosiz dastur bo'lgani uchun Windows "SmartScreen" ogohlantirishi chiqishi mumkin: "Подробнее / More info" -> "Run anyway".

2) O'ZINGIZ YIG'ISH (Node.js 20+ kerak)
   cd desktop
   npm install
   npm start              # sinab ko'rish (oyna ochiladi)
   npm run dist:win       # Windows: dist/ ichida o'rnatuvchi .exe va portable .exe
   npm run dist:mac       # faqat Mac kompyuterda
   npm run dist:linux     # AppImage
   Har bir buyruq avval ../pwa/index.html ni www/ ga nusxalaydi va uning SHA-256 hashini chiqaradi.
   Uni ../SHA256SUMS dagi hash bilan solishtiring.
   Ikonkani qayta yaratish: npm run icon (playwright kerak).

3) XAVFSIZLIK
   - Ilova fayllari app://hamyon/ ichki manzilidan beriladi: internetdan kod yuklanmaydi, index.html dagi CSP o'zgarishsiz ishlaydi.
   - Sahifaga Node.js imkoniyatlari berilmagan (contextIsolation, sandbox). Boshqa saytga o'tish taqiqlangan,
     tashqi havolalar odatiy brauzerda ochiladi. Ruxsatlardan faqat kamera (QR skaner) beriladi, mikrofon yo'q.
   - Hamyon ma'lumotlari shu ilovaning o'z papkasida saqlanadi (Windows: %APPDATA%\Mening Hamyonim).
     Brauzerdagi PWA bilan umumiy emas: ko'chirish uchun "Zaxira faylini yuklab olish" -> "Hamyon kiritish".
   - Barmoq izi/Windows Hello (WebAuthn) qurilmaga qarab ishlamasligi mumkin; PIN va so'zlar bilan kirish ishlaydi.

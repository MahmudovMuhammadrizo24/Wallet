// build/icon.png (1024x1024) ni PWA logotipidan yaratadi. Kerak: npm i -D playwright (yoki global playwright).
const { chromium } = require('playwright');
const path = require('path');
const out = path.join(__dirname, '..', 'build', 'icon.png');
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="100%" height="100%"><rect x="4" y="4" width="112" height="112" rx="28" fill="#0b63b8"/><path d="M30 44 L74 28 a7 7 0 0 1 9.5 6.5 V44" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><rect x="26" y="42" width="68" height="46" rx="12" fill="#fff"/><circle cx="78" cy="65" r="9" fill="#ffc72c"/><circle cx="78" cy="65" r="3" fill="#0a3f7a"/></svg>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1024, height: 1024 }, deviceScaleFactor: 1 });
  await p.setContent(`<body style="margin:0;background:transparent">${svg}</body>`);
  await p.screenshot({ path: out, omitBackground: true });
  await b.close();
  console.log('Yaratildi:', out);
})();

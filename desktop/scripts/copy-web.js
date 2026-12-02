// ../pwa dagi ilova fayllarini www/ papkasiga nusxalaydi (desktop ilova shu nusxani ochadi).
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const src = path.join(__dirname, '..', '..', 'pwa');
const dst = path.join(__dirname, '..', 'www');
fs.rmSync(dst, { recursive: true, force: true });
fs.mkdirSync(dst, { recursive: true });
for (const f of ['index.html', 'manifest.webmanifest']) {
  fs.copyFileSync(path.join(src, f), path.join(dst, f));
}
for (const f of fs.readdirSync(src)) {
  if (f.endsWith('.png')) fs.copyFileSync(path.join(src, f), path.join(dst, f));
}
const h = crypto.createHash('sha256').update(fs.readFileSync(path.join(dst, 'index.html'))).digest('hex');
console.log('www/ tayyor. index.html SHA-256:', h);

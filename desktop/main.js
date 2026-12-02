'use strict';
// Mening Hamyonim - kompyuter (desktop) ilovasi.
// PWA (www/index.html) ni alohida oynada ochadi. Fayllar app://hamyon/ xavfsiz manzilidan beriladi,
// shuning uchun localStorage, IndexedDB va WebCrypto xuddi https saytdagidek ishlaydi,
// ma'lumotlar esa brauzerdan alohida, faqat shu ilova papkasida saqlanadi.
const { app, BrowserWindow, protocol, net, shell, session, Menu } = require('electron');
const path = require('path');
const { pathToFileURL } = require('url');

const SCHEME = 'app';
const HOST = 'hamyon';
const ORIGIN = `${SCHEME}://${HOST}`;
const WWW = path.join(__dirname, 'www');

protocol.registerSchemesAsPrivileged([
  { scheme: SCHEME, privileges: { standard: true, secure: true, supportFetchAPI: true, corsEnabled: false, stream: true } }
]);

// Bitta nusxa: ilova ikkinchi marta ochilsa, mavjud oyna oldinga chiqadi.
if (!app.requestSingleInstanceLock()) {
  app.quit();
}

let win = null;

function serveFiles() {
  protocol.handle(SCHEME, (req) => {
    const u = new URL(req.url);
    if (u.host !== HOST) return new Response('Not found', { status: 404 });
    let rel = decodeURIComponent(u.pathname);
    if (rel === '/' || rel === '') rel = '/index.html';
    const file = path.normalize(path.join(WWW, rel));
    // Papkadan tashqaridagi fayllarni berishni taqiqlash.
    if (!file.startsWith(WWW + path.sep)) return new Response('Forbidden', { status: 403 });
    return net.fetch(pathToFileURL(file).toString()).then((res) => {
      const h = new Headers(res.headers);
      h.set('X-Content-Type-Options', 'nosniff');
      h.set('Referrer-Policy', 'no-referrer');
      return new Response(res.body, { status: res.status, headers: h });
    }).catch(() => new Response('Not found', { status: 404 }));
  });
}

function isExternalHttp(url) {
  try { const u = new URL(url); return u.protocol === 'https:' || u.protocol === 'http:'; } catch { return false; }
}

function createWindow() {
  win = new BrowserWindow({
    width: 460,
    height: 860,
    minWidth: 360,
    minHeight: 560,
    title: 'Mening Hamyonim',
    backgroundColor: '#eef5fd',
    icon: path.join(__dirname, 'build', 'icon.png'),
    autoHideMenuBar: true,
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
      spellcheck: false,
      devTools: !app.isPackaged
    }
  });
  win.once('ready-to-show', () => win.show());

  // Tashqi havolalar (masalan, blok-explorer) odatiy brauzerda ochiladi, ilova ichida emas.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (isExternalHttp(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e, url) => {
    if (url.startsWith(ORIGIN + '/')) return;
    e.preventDefault();
    if (isExternalHttp(url)) shell.openExternal(url);
  });
  win.webContents.on('will-attach-webview', (e) => e.preventDefault());

  win.loadURL(`${ORIGIN}/index.html`);
  win.on('closed', () => { win = null; });
}

app.on('second-instance', () => {
  if (win) { if (win.isMinimized()) win.restore(); win.focus(); }
});

app.whenReady().then(() => {
  serveFiles();
  // Ruxsatlar: faqat kamera (QR kodni skanerlash) va buferga nusxalash. Qolganlari rad etiladi.
  const allowed = new Set(['media', 'clipboard-sanitized-write']);
  session.defaultSession.setPermissionRequestHandler((wc, perm, cb, details) => {
    if (perm === 'media') {
      const types = (details && details.mediaTypes) || [];
      return cb(!types.includes('audio') && (details.requestingUrl || '').startsWith(ORIGIN + '/'));
    }
    cb(allowed.has(perm));
  });
  session.defaultSession.setPermissionCheckHandler((wc, perm, origin) => allowed.has(perm) && (origin || '').startsWith(ORIGIN));

  if (process.platform !== 'darwin') Menu.setApplicationMenu(null);
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});

app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });

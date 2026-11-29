#!/usr/bin/env python3
"""v42 -> v43: xatolarni tuzatish va qulayroq UI.
- hash-wasm (Argon2) 4.12.0 -> 4.13.0 (tools/argon2.umd.min.js yangilanadi).
- Aktiv sahifasidagi balans endi yangilanishdan keyin o'zgaradi ("..." da qotib qolmaydi) va yashirish tugmasiga bo'ysunadi.
- Mining sahifasi Sozlamalar ichida: pastki menyuda Sozlamalar belgilanadi, "Orqaga" Sozlamalarga qaytaradi.
- Qo'lda miqdor: "12abc" kabi noto'g'ri qiymat endi rad etiladi (avval 12 deb saqlanardi).
- Diagrammalar: narx/balans hali olinmagan bo'lsa to'g'ri xabar; davr tugmalari bosilganda grafik yopilib qolmaydi.
- So'z qutilari: tor ekranda 2 ustun, raqam va so'z ustma-ust tushmaydi.
- Xavfsizlik sahifasidagi Face ID kartasiga sarlavha; aktiv sahifasidagi ortiqcha "Orqaga" tugmasi olib tashlandi.
Foydalanish: python3 tools/build43.py <v42 papka> <chiqish papka>"""
import re, hashlib, base64, os, sys, json
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(SRC, 'index.html'), encoding='utf-8').read()
def sub(old, new, label, count=1):
    global html
    n = html.count(old)
    if n != count: sys.exit(f'EDIT FAILED [{label}]: expected {count}, found {n}')
    html = html.replace(old, new)

# 0) hash-wasm Argon2: eski kutubxona matnini yangisiga almashtirish
NEW_ARGON = open(os.path.join(HERE, 'argon2.umd.min.js'), encoding='utf-8').read().strip()
a0 = html.index('<script>/*!\n * hash-wasm') + len('<script>'); a1 = html.index('\n;var WL=', a0)
html = html[:a0] + NEW_ARGON + html[a1:]

# 1) CSS: so'z qutilari
sub(".w span{position:absolute;left:10px;top:50%;transform:translateY(-50%);color:var(--mut);font-size:12px;pointer-events:none}\n.w input{padding:10px 20px 10px 26px;font-size:16px}",
    ".w span{position:absolute;left:8px;top:50%;transform:translateY(-50%);color:var(--mut);font-size:12px;pointer-events:none;min-width:16px;text-align:right}\n.w input{padding:10px 22px 10px 30px;font-size:16px;text-overflow:ellipsis}\n@media (max-width:440px){.words{grid-template-columns:repeat(2,1fr)}}", 'css-words')

# 2) Face ID kartasiga sarlavha
sub('<section class="card" id="bio-card">\n    <p class="mut" id="bio-state"></p>',
    '<section class="card" id="bio-card" aria-labelledby="bio-h">\n    <h2 id="bio-h">Face ID / barmoq izi</h2>\n    <p class="mut" id="bio-state"></p>', 'bio-h')

# 3) Aktiv sahifasidagi ortiqcha "Orqaga" (yuqoridagi orqaga tugmasi bor)
sub('\n    <div class="btns mt14"><button type="button" class="sec" id="recv-close">Orqaga</button></div>\n  </section>', '\n  </section>', 'recv-close-html')
sub("  $('#recv-close').onclick = () => goBack();\n", '', 'recv-close-js')

# 4) Mining: Sozlamalar bo'limiga tegishli
sub("mining: 'nav-wallet', prices", "mining: 'nav-set', prices", 'navof-mining')
sub("security: 'settings', mining: 'home'", "security: 'settings', mining: 'settings'", 'parent-mining')

# 5) Aktiv sahifasi balansi: updateView'da ham chiziladi
sub("""      const b0 = balances[it.id], p0 = prices[cgOf(it)];
      $('#recv-bal').textContent = typeof b0 === 'number' ? mask(fmtAmt(b0)) + ' ' + sy : '...';
      $('#recv-usd').textContent = typeof b0 === 'number' && p0 ? '≈ ' + mask(fmtUsd(b0 * p0.usd)) : '';
      $('#da-send')""", """      paintRecvHero();
      $('#da-send')""", 'recv-hero')
sub("""/* ---------- Ko'rinish ---------- */
const nameOf""", """/* ---------- Ko'rinish ---------- */
/* Aktiv sahifasi sarlavhasidagi balans: yangilash tugagach va yashirish bosilganda qayta chiziladi */
function paintRecvHero() {
  const el = $('#recv-bal'), us = $('#recv-usd'); if (!el || !PANEL || !PANEL.it) return;
  const it = PANEL.it, sy = symOf(it), b0 = balances[it.id], p0 = prices[cgOf(it)];
  el.textContent = typeof b0 === 'number' ? mask(fmtAmt(b0)) + ' ' + sy : b0 === null ? '—' : '...';
  if (us) us.textContent = typeof b0 === 'number' && p0 ? '≈ ' + mask(fmtUsd(b0 * p0.usd)) : '';
}
const nameOf""", 'recv-hero-fn')
sub("""  $('#legend').innerHTML = hidden ? '' : entries.map(([s, v], i) => `<span><i style="background:${PALETTE[i % PALETTE.length]}"></i>${esc(s)} ${(v / total * 100).toFixed(1)}%</span>`).join('');
}""", """  $('#legend').innerHTML = hidden ? '' : entries.map(([s, v], i) => `<span><i style="background:${PALETTE[i % PALETTE.length]}"></i>${esc(s)} ${(v / total * 100).toFixed(1)}%</span>`).join('');
  paintRecvHero();
}""", 'recv-hero-call')

# 6) Qo'lda kiritilgan miqdorni qat'iy tekshirish
sub("""/* Kunlik yuborish limiti:""", """/* Foydalanuvchi kiritgan son: faqat 123 yoki 123.45 (vergul ham bo'ladi). "12abc" -> NaN */
const numIn = v => { const s = String(v == null ? '' : v).trim().replace(',', '.'); return /^\\d+(\\.\\d+)?$/.test(s) ? Number(s) : NaN; };
/* Kunlik yuborish limiti:""", 'numIn')
sub("const n = parseFloat($('#amount').value.replace(',', '.'));", "const n = numIn($('#amount').value);", 'add-amount')
sub("const n = parseFloat(String(v).replace(',', '.')); if (!(n >= 0))", "const n = numIn(v); if (!(n >= 0))", 'edit-amount')

# 7) Diagrammalar
CX_EMPTY = "Narx yoki balans hali olinmadi. Yuqoridagi yangilash tugmasini bosing, so'ng qayta urinib ko'ring."
sub("""(data && data.items.length ? "Aktivlaringiz yo'q, shuning uchun diagramma chizib bo'lmaydi." : "Aktivlaringiz""",
    """(data && data.items.length ? \"""" + CX_EMPTY + """\" : "Aktivlaringiz""", 'cx-empty')
sub("""function cxRowClick(e) {
  const li = e.target.closest('.cx-row'); if (!li) return;""", """function cxRowClick(e) {
  if (e.target.closest('.cx-detail')) return;
  const li = e.target.closest('.cx-row'); if (!li) return;""", 'cx-click')

# tarjimalar va versiya
D = json.load(open(os.path.join(HERE, 'i18n', 'dict.json'), encoding='utf-8'))
NEW = {
    'Face ID / barmoq izi': {'en': 'Face ID / fingerprint', 'ru': 'Face ID / отпечаток пальца', 'tr': 'Face ID / parmak izi', 'ar': 'Face ID / بصمة الإصبع', 'zh': '面容 ID / 指纹'},
    CX_EMPTY: {'en': 'Prices or balances have not loaded yet. Tap the refresh button at the top, then try again.',
               'ru': 'Цены или балансы ещё не получены. Нажмите кнопку обновления вверху и попробуйте снова.',
               'tr': 'Fiyatlar veya bakiyeler henüz alınmadı. Üstteki yenile düğmesine basın, sonra tekrar deneyin.',
               'ar': 'لم يتم تحميل الأسعار أو الأرصدة بعد. اضغط زر التحديث في الأعلى ثم حاول مرة أخرى.',
               'zh': '价格或余额尚未加载。请点击顶部的刷新按钮，然后重试。'},
}
VER = {'en': 'My wallet · version 43', 'ru': 'Мой кошелёк · версия 43', 'tr': 'Cüzdanım · sürüm 43', 'ar': 'محفظتي · الإصدار 43', 'zh': '我的钱包 · 版本 43'}
for l in D:
    nd = {}
    for k, v in D[l].items():
        if k == 'Mening hamyonim · versiya 36': nd['Mening hamyonim · versiya 43'] = VER[l]; continue
        nd[k.replace('Versiya 36.', 'Versiya 43.')] = v.replace('{N}', '43')
    for k, tr in NEW.items(): nd[k] = tr[l]
    D[l] = nd
I18S = '{' + ','.join(json.dumps(l) + ':' + json.dumps(json.dumps(D[l], ensure_ascii=False, separators=(',', ':')), ensure_ascii=False).replace('</', '<\\/') for l in D) + '}'
a = html.index('const I18S = '); b = html.index(';\nconst I18N = {};', a)
html = html[:a] + 'const I18S = ' + I18S + html[b:]
sub("Mening hamyonim · versiya 42", "Mening hamyonim · versiya 43", 'ver1')
sub("Versiya 42. Ilova", "Versiya 43. Ilova", 'ver2')

scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, re.S)
hs = ["'sha256-" + base64.b64encode(hashlib.sha256(s.encode('utf-8')).digest()).decode() + "'" for s in scripts]
mm = re.search(r"script-src 'wasm-unsafe-eval'((?: 'sha256-[^']+')+)", html)
assert mm and len(hs) == len(mm.group(1).split())
html = html.replace(mm.group(0), "script-src 'wasm-unsafe-eval' " + ' '.join(hs))
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
print('OK', len(html))

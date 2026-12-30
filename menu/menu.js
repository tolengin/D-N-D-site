/* Ana menü ve yükleme ekranı (2026-12-30). Loş handan karlı ormana bakan pencere: cam buğulu başlar ("Başlamak için tıkla" camda yazılıdır,
   fareyle silinir); tıklayınca mum yanar, buğu mumdan başlayarak çekilir, solda menü gelir. Ormanda geyik otlar, çerçevedeki kara kızılgerdan
   konar; ikisi de tıklanınca kaçar. Görseller masa/menu/ (araclar/menu/siteye_koy.py). Bu dosya oyunu tanımaz: ne yapılacağını index.html'deki
   BÖLÜM 11d "a" nesnesiyle söyler. window.KMENU.kur(kök, a) → { ac, kapat, yukle, acik } */
(() => {
  const V = window.MENU_VERI, YOL = 'masa/menu/';
  if (!V) return;
  const Y = V.yer, rast = (a, b) => a + Math.random() * (b - a), kis = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ALEV = '<svg viewBox="0 0 12 20" aria-hidden="true"><path d="M6.6 0C7.4 4.2 11.6 7.4 11.6 12.9A5.6 5.8 0 0 1 .4 13C.4 9.8 2.2 8.6 2.7 5.6 3.9 6.6 4.5 7.7 4.6 9 6.2 6.8 7 3.6 6.6 0z"/></svg>';
  // Okul ve iş ağları için aktarıcı bilgisi: katılırken de masa kurarken de yazılabilir. Kayıtlı şifre buraya geri yazılmaz.
  const AKTAR = `<details class="mn-aktar"><summary>Okul ya da iş ağından bağlanamıyorsan</summary>
          <p class="mn-aktarVar">Aktarıcı bu tarayıcıda kayıtlı. <button type="button" class="mn-aktarSil">Kaydı sil</button></p>
          <p class="mn-aktarNe"></p>
          <label class="mn-kutucuk">Aktarıcı kullanıcı adı<input name="au" autocomplete="off" spellcheck="false"></label>
          <label class="mn-kutucuk">Aktarıcı şifresi<input name="ap" type="password" autocomplete="new-password" spellcheck="false"></label></details>`;
  const SEC = (ad, k, l) => `<div class="mn-satir"><span>${ad}</span><div class="mn-sec3" data-ay="${k}" role="group" aria-label="${ad}">${l.map(([v, y]) => `<button data-v="${v}">${y}</button>`).join('')}</div></div>`;
  const KALITE_NOT = ['Kasan bilgisayarlar için: 3D görüntü bulanıklaşır, savaşta gölge olmaz. Yazılar keskin kalır.', 'Görüntü biraz yumuşar, ekran kartı daha az yorulur.', 'En keskin görüntü ve gölgeler.'];
  const KALIP = `
    <div class="mn-sahne">
      <div class="mn-ayna"></div><div class="mn-ayna mn-yanik"></div><img alt="" class="mn-soguk"><img alt="" class="mn-yanik">
      <canvas class="mn-cHayvan" width="1920" height="1080" aria-hidden="true"></canvas><canvas class="mn-cKar" width="1600" height="900" aria-hidden="true"></canvas>
      <div class="mn-titrek"></div><div class="mn-karart"></div><canvas class="mn-cBugu" width="1600" height="900" aria-hidden="true"></canvas>
      <button class="mn-basla"><span class="mn-oku"></span></button>
    </div>
    <div class="mn-golge" style="pointer-events:none"></div>
    <div class="mn-kutu">
      <h1 class="mn-ad">Kervansaray</h1>
      <nav class="mn-yuz mn-menu" aria-label="Ana menü"></nav>
      <form class="mn-yuz mn-katil" aria-label="Masaya katıl"><h2>Masaya katıl</h2>
        <label class="mn-kutucuk">Adın<input name="ad" maxlength="30" autocomplete="off" placeholder="Masada böyle görünürsün"></label>
        <label class="mn-kutucuk">Masa kodu<input name="kod" class="kod" maxlength="9" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="ABC-123"></label>
        ${AKTAR}<p class="mn-hata" role="alert"></p>
        <div class="mn-alt"><button class="mn-yap">Katıl</button><button type="button" class="mn-geri">Geri</button></div></form>
      <form class="mn-yuz mn-kur" aria-label="Masa kur"><h2>Masa kur</h2>
        <p class="mn-p">DM sen olursun. Çıkan kodu arkadaşlarına gönderirsin, onlar da "Masaya katıl" ile gelir.</p>
        <label class="mn-kutucuk">Adın<input name="ad" maxlength="30" autocomplete="off" placeholder="Masada böyle görünürsün"></label>
        ${AKTAR}<p class="mn-hata" role="alert"></p>
        <div class="mn-alt"><button class="mn-yap">Masayı kur</button><button type="button" class="mn-geri">Geri</button></div></form>
      <section class="mn-yuz mn-ayar" aria-label="Ayarlar"><h2>Ayarlar</h2>
        <div class="mn-sekme" role="group" aria-label="Ayar türü"><button data-s="ses">Ses</button><button data-s="goruntu">Görüntü</button></div>
        <div class="mn-grup" data-s="ses">
          ${[['ana', 'Ana ses'], ['muzik', 'Müzik'], ['ortam', 'Hanın sesi'], ['efekt', 'Efektler']].map(([k, ad]) => `<label class="mn-satir"><span>${ad}</span><input type="range" min="0" max="100" data-ses="${k}"><output></output></label>`).join('')}
        </div>
        <div class="mn-grup" data-s="goruntu">
          ${SEC('Grafik kalitesi', 'kalite', [[0, 'Düşük'], [1, 'Orta'], [2, 'Yüksek']])}<p class="mn-not" aria-live="polite"></p>
          <label class="mn-satir"><span>Arayüz boyutu</span><input type="range" min="60" max="130" step="5" data-hud><output></output></label>
          ${SEC('Menü yazısı', 'boy', [[.9, 'Küçük'], [1, 'Orta'], [1.12, 'Büyük']])}
          ${SEC('Kar', 'kar', [[1, 'Yağsın'], [0, 'Dursun']])}
        </div>
        <button class="mn-geri">Geri</button></section>
      <section class="mn-yuz mn-yapim" aria-label="Yapımcılar"><h2>Yapımcılar</h2><div class="mn-kayan" tabindex="0"></div><button class="mn-geri">Geri</button></section>
    </div>
    <div class="mn-yuk" aria-live="polite"><div><p class="mn-kim"></p><p class="mn-ipucu"></p><div class="mn-cizgi"><i></i></div><p class="mn-adim"></p></div></div>`;

  /* camların yeri: Blender'daki pencere ölçüleri */
  const cam = (() => {
    const G = .8, Z0 = 1, ZK = 2.08, ZT = 3, L = Y.solalt, o = (Y.sagalt[0] - L[0]) / 1.6, oy = (L[1] - Y.tepe[1]) / 2, X = x => Y.kayit[0] + x * o, Z = z => L[1] - (z - Z0) * oy, ZO = 1.54, p = [];
    for (const [a, b] of [[ZO + .02, ZK - .034], [Z0 + .075, ZO - .02]]) for (const [c, d] of [[-G + .06, -.032], [.032, G - .06]]) p.push([X(c), Z(b), X(d) - X(c), Z(a) - Z(b)]);
    const g = G - .06, h = ZT - .075 - ZK, r = (g * g + h * h) / (2 * g), c = r - g, son = Math.atan2(h, c), k = [];
    for (let i = 0; i <= 16; i++) { const t = son * i / 16; k.push([-c + r * Math.cos(t), ZK + Math.max(.034, r * Math.sin(t))]); }
    const u = e => [[e * .032, ZK + .034], ...k.filter(q => q[0] > .032).map(q => [e * q[0], q[1]]), [e * .032, ZT - .1]].map(q => [X(q[0]), Z(q[1])]);
    return { p, kemer: [u(1), u(-1)], tepe: Z(ZT) };
  })();
  const yol = (W, H) => { const q = new Path2D(); cam.p.forEach(a => q.rect(a[0] * W, a[1] * H, a[2] * W, a[3] * H)); cam.kemer.forEach(k => { k.forEach((a, i) => q[i ? 'lineTo' : 'moveTo'](a[0] * W, a[1] * H)); q.closePath(); }); return q; };

  function kur(s, a) {
    s.innerHTML = KALIP; s.classList.add('mn');
    const $ = q => s.querySelector(q), $$ = q => [...s.querySelectorAll(q)], y16 = yol(1600, 900), y19 = yol(1920, 1080), azalt = a.azalt;
    const sicak = $('img.mn-yanik'), soguk = $('.mn-soguk'), on = new Image(), buguR = new Image();
    let calis = false, hazir = null, yagsin = a.tercih('kar', 1), saat = [];
    s.style.setProperty('--mx', Y.mum[0] * 100 + '%'); s.style.setProperty('--my', Y.mum[1] * 100 + '%');

    /* buğu: bulanık manzara + süt beyazı; yazı ve fare onu siler, tıklayınca mumdan başlayarak çekilir */
    const bg = $('.mn-cBugu'), bx = bg.getContext('2d'), taban = document.createElement('canvas'), tx = taban.getContext('2d'); taban.width = 1600; taban.height = 900;
    const N = [320, 180], alan = new Float32Array(N[0] * N[1]), mk = document.createElement('canvas'); [mk.width, mk.height] = N; const mx = mk.getContext('2d'), mi = mx.createImageData(...N);
    {
      const g = [...Array(9)].map(() => Array.from({ length: 14 }, Math.random)), yum = t => t * t * (3 - 2 * t); let i = 0;
      for (let y = 0; y < N[1]; y++) for (let x = 0; x < N[0]; x++) {
        const u = x / N[0] * 12.9, v = y / N[1] * 7.9, c = u | 0, b = v | 0, p = yum(u - c), r = yum(v - b), n = (g[b][c] * (1 - p) + g[b][c + 1] * p) * (1 - r) + (g[b + 1][c] * (1 - p) + g[b + 1][c + 1] * p) * r;
        alan[i++] = Math.hypot((x / N[0] - Y.mum[0]) * 1.78, y / N[1] - Y.mum[1]) * .86 + n * .22;
      }
    }
    function buguKur(yazi) {
      const x = tx; x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, 1600, 900); x.save(); x.clip(y16); x.drawImage(buguR, 0, 0, 1600, 900); x.fillStyle = 'rgba(158,174,176,.6)'; x.fillRect(0, 0, 1600, 900);
      cam.p.forEach(q => { const g = x.createLinearGradient(0, q[1] * 900, 0, (q[1] + q[3]) * 900); g.addColorStop(0, 'rgba(205,214,224,0)'); g.addColorStop(1, 'rgba(205,214,224,.22)'); x.fillStyle = g; x.fillRect(q[0] * 1600, q[1] * 900, q[2] * 1600, q[3] * 900); });
      x.globalCompositeOperation = 'destination-out'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(0,0,0,.93)'; x.filter = 'blur(.8px)'; x.font = '600 50px Eczar';
      yazi.forEach((t, i) => x.fillText(t, (cam.p[i][0] + cam.p[i][2] / 2) * 1600, (cam.p[i][1] + cam.p[i][3] * .5) * 900));
      for (const [q, dx, dy, l] of [[cam.p[0], .3, .62, 58], [cam.p[0], .71, .6, 92], [cam.p[1], .6, .62, 74]]) {      // yazıdan süzülen damlalar
        const X = (q[0] + q[2] * dx) * 1600, T = (q[1] + q[3] * dy) * 900, g = x.createLinearGradient(0, T, 0, T + l);
        g.addColorStop(0, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,.95)'); x.fillStyle = g; x.fillRect(X - 1.3, T, 2.6, l); x.beginPath(); x.ellipse(X, T + l, 2.8, 4.2, 0, 0, 7); x.fill();
      }
      x.restore(); x.globalCompositeOperation = 'source-over'; bx.globalCompositeOperation = 'copy'; bx.drawImage(taban, 0, 0);
    }
    function buguCek() {
      const t0 = performance.now();
      (function f(z) {
        const q = azalt() ? 1 : kis((z - t0) / 3400), esik = (1 - (1 - q) ** 1.7) * 1.55 - .12;
        if (q >= 1) { bx.clearRect(0, 0, 1600, 900); return; }
        for (let i = 0; i < alan.length; i++) mi.data[i * 4 + 3] = 255 * kis((alan[i] - esik) / .13);
        mx.putImageData(mi, 0, 0); bx.globalCompositeOperation = 'copy'; bx.drawImage(taban, 0, 0); bx.globalCompositeOperation = 'destination-in'; bx.drawImage(mk, 0, 0, 1600, 900);
        requestAnimationFrame(f);
      })(t0);
    }
    let iz = null; const basla = $('.mn-basla');
    basla.onpointermove = e => {
      const r = basla.getBoundingClientRect(), p = [(e.clientX - r.left) / r.width * 1600, (e.clientY - r.top) / r.height * 900];
      if (iz) for (const x of [bx, tx]) { x.save(); x.globalCompositeOperation = 'destination-out'; x.strokeStyle = 'rgba(0,0,0,.55)'; x.lineWidth = 40; x.lineCap = 'round'; x.filter = 'blur(5px)'; x.beginPath(); x.moveTo(...iz); x.lineTo(...p); x.stroke(); x.restore(); }
      iz = p;
    };
    basla.onpointerleave = () => { iz = null; };

    /* kar */
    const kx = $('.mn-cKar').getContext('2d'), kx0 = cam.p[0][0] * 1600, ken = (cam.p[1][0] + cam.p[1][2]) * 1600 - kx0, ky0 = cam.tepe * 900, kboy = (cam.p[2][1] + cam.p[2][3]) * 900 - ky0;
    const tane = Array.from({ length: 230 }, () => { const d = Math.random() ** 1.7; return { x: Math.random() * ken, y: Math.random() * kboy, r: .5 + d * 2.2, v: 12 + d * 36, f: Math.random() * 7, a: .25 + d * .5 }; });
    function karCiz(z, dt) {
      const x = kx; x.clearRect(0, 0, 1600, 900); if (!yagsin) return;
      x.save(); x.clip(y16); x.fillStyle = '#e6edf0';
      for (const k of tane) { k.y += k.v * dt; k.x += (Math.sin(z / 1700 + k.f) * 7 + 5) * dt; if (k.y > kboy) { k.y = -4; k.x = Math.random() * ken; } if (k.x > ken) k.x -= ken; x.globalAlpha = k.a; x.beginPath(); x.ellipse(kx0 + k.x, ky0 + k.y, k.r, k.r * 1.25, .3, 0, 7); x.fill(); }
      x.restore();
    }

    /* hayvanlar: kare kare çizim; bir hareket bitince "akil" sıradakini seçer */
    const hx = $('.mn-cHayvan').getContext('2d'), hayvanlar = {};
    function hayvan(ad, akil) {
      const v = V.hayvan[ad], b = document.createElement('button'), h = { ad, v, b, akil, k: null, t: 0, tur: 1, geri: 0, gorun: 0, res: {} }; hayvanlar[ad] = h;
      for (const k in v) h.res[k] = new Image();
      b.className = 'mn-hayvan'; b.hidden = true; b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); b.onclick = () => h.kac(); $('.mn-sahne').append(b);
      const r = (v.bak || v.otla).rect; b.style.cssText = `left:${r[0] * 100}%;top:${r[1] * 100}%;width:${r[2] * 100}%;height:${r[3] * 100}%`;
      h.oyna = (k, geri = 0, tur = 1) => Object.assign(h, { k, geri, tur, t: 0 });
      h.kac = () => {
        if (!h.k || h.k === 'kac' || h.sonra) return;
        b.hidden = true;
        if (ad === 'geyik' && h.k !== 'bak') { const n = v.kaldir.frames, t = h.k !== 'kaldir' ? 0 : h.geri ? Math.max(0, n - h.t) : h.t; h.oyna('kaldir'); h.t = t; h.sonra = 1; }   // otlarken önce başını kaldırır, sonra kaçar
        else h.oyna('kac');
      };
      h.gel = () => { clearTimeout(h.z); h.gorun = ad === 'kus' ? 1 : 0; h.oyna(v.gel ? 'gel' : 'otla', 0, v.gel ? 1 : 2); };
      h.git = () => { h.k = null; h.sonra = 0; b.hidden = true; };
      h.don = sn => { clearTimeout(h.z); h.z = setTimeout(h.gel, sn * 1000); };
    }
    hayvan('geyik', h => {
      if (h.sonra) { h.sonra = 0; h.oyna('kac'); } else if (h.k === 'kac') { h.git(); h.don(rast(25, 45)); } else if (h.k === 'otla') h.oyna('kaldir');
      else if (h.k === 'kaldir') h.geri ? h.oyna('otla', 0, Math.round(rast(2, 4))) : h.oyna('bak', 0, Math.round(rast(1, 3))); else h.oyna('kaldir', 1);
    });
    hayvan('kus', h => {
      if (h.k === 'kac') { h.git(); h.don(rast(15, 30)); } else if (h.k === 'dur') h.oyna('bak', 0, rast(2, 3.5)); else if (h.k === 'bak' && !h.geri) h.oyna('bak', 1); else h.oyna('dur', 0, Math.round(rast(1, 3)));
    });
    function hayvanCiz(dt) {
      hx.clearRect(0, 0, 1920, 1080); hx.save(); hx.clip(y19);
      for (const ad of ['geyik', 'kus']) {
        const h = hayvanlar[ad]; if (!h.k) continue;
        let c = h.v[h.k]; h.t += dt * c.fps * (h.sonra ? 2.6 : 1);
        if (h.t >= c.frames * h.tur) { h.akil(h); if (!h.k) continue; c = h.v[h.k]; }
        h.gorun = Math.min(1, h.gorun + dt / 3.5);
        let f = c.loop ? Math.floor(h.t) % c.frames : Math.min(c.frames - 1, h.t | 0); if (h.geri) f = c.frames - 1 - f;
        const i = h.res[h.k]; if (!i.complete || !i.naturalWidth) continue;
        const w = i.naturalWidth / c.cols, g = i.naturalHeight / c.rows, [x, y, d, e] = c.rect;
        hx.globalAlpha = h.gorun * (ad === 'geyik' && h.k === 'kac' ? kis((c.frames - 1 - h.t) / 10) : 1);      // geyik koşarken sise karışır
        hx.drawImage(i, f % c.cols * w, (f / c.cols | 0) * g, w, g, x * 1920, y * 1080, d * 1920, e * 1080);
        // doğrama, camdaki kar ve buz geyiğin önünde kalır; kuş sonra çizilir, çünkü çerçevedeki karın üstüne konar
        if (ad === 'geyik' && on.naturalWidth) { hx.globalAlpha = 1; hx.globalCompositeOperation = 'destination-out'; hx.drawImage(on, 0, 0, 1920, 1080); hx.globalCompositeOperation = 'source-over'; }
        h.b.hidden = h.k === 'kac' || h.k === 'gel' || !!h.sonra;
      }
      hx.restore();
    }
    let onceki = 0;
    function dongu(z) { if (!calis) return; if (a.kalite() === 0 && z - onceki < 38) { requestAnimationFrame(dongu); return; }   /* düşük kalitede saniyede en çok ~25 kare */ const dt = kis((z - onceki) / 1000, 0, .1); onceki = z; if (!document.hidden) { if (!azalt()) karCiz(z, dt); hayvanCiz(dt); } requestAnimationFrame(dongu); }

    /* yüzler */
    const acik = () => !s.hidden && !s.classList.contains('bitti');
    function yuz(k) {
      s.dataset.yuz = k;
      if (k === 'menu') satirlar();
      if (k === 'ayar') { sekme(s.dataset.sekme || 'ses'); surgu(); $$('.mn-sec3').forEach(g => basili(g, ayarAl(g.dataset.ay))); }
      if (k === 'yapim' && !$('.mn-kayan').childElementCount) $('.mn-kayan').innerHTML = a.yapimcilar();
      if (k === 'katil' || k === 'kur') { const f = $('.mn-' + k); f.ad.value = a.ad(); if (f.kod) f.kod.value = a.kod(); f.querySelector('.mn-hata').textContent = ''; aktarYaz(f); }
      const b = $({ menu: '.mn-menu .sec', katil: '.mn-katil input', kur: '.mn-kur input', ayar: '.mn-ayar input', yapim: '.mn-kayan' }[k]);
      setTimeout(() => b && b.focus({ preventScroll: true, focusVisible: false }), 60);
    }
    const ayarAl = k => (k === 'kalite' ? a.kalite() : a.tercih(k, 1));
    function surgu() {                                                 // sürgülerin yeri, dolu kısmı ve yüzdesi
      $$('.mn-ayar input[type=range]').forEach(i => {
        i.value = Math.round((i.dataset.ses ? a.sesAl(i.dataset.ses) : a.hud()) * 100);
        i.style.setProperty('--v', (i.value - i.min) / (i.max - i.min)); i.nextElementSibling.textContent = '%' + i.value; i.setAttribute('aria-valuetext', 'yüzde ' + i.value);
      });
      $('.mn-not').textContent = KALITE_NOT[a.kalite()];
    }
    function sekme(k) { s.dataset.sekme = k; $$('.mn-sekme button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.s === k))); $$('.mn-grup').forEach(g => { g.hidden = g.dataset.s !== k; }); }
    const basili = (g, v) => g.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.v === +v)));
    const isaret = b => $$('.mn-menu button').forEach(q => q.classList.toggle('sec', q === b));
    function satirlar() {
      const nav = $('.mn-menu'), once = nav.querySelector('.sec')?.dataset.k;
      nav.innerHTML = a.satirlar().map(q => `<button data-k="${q.k}" class="${q.sinif || ''}">${ALEV}<span></span>${q.alt ? '<small></small>' : ''}</button>`).join('');
      a.satirlar().forEach((q, i) => { const b = nav.children[i]; b.children[1].textContent = q.ad; if (q.alt) b.children[2].textContent = q.alt; b.onmouseenter = b.onfocus = () => isaret(b); b.onclick = () => sec(q.k); });
      isaret(nav.querySelector(`[data-k="${once}"]`) || nav.firstElementChild);
    }
    const sec = k => (['ayar', 'yapim', 'katil', 'kur'].includes(k) ? yuz(k) : a.sec(k));
    $$('.mn-geri').forEach(b => { b.onclick = () => yuz('menu'); });
    function aktarYaz(f) {
      const var_ = a.aktarVar(); f.au.value = f.ap.value = ''; f.querySelector('.mn-aktar').open = false; f.querySelector('.mn-aktarVar').hidden = !var_;
      f.querySelector('.mn-aktarNe').textContent = f.kod ? 'Bilgiyi DM verir. DM\'in davet linkiyle geldiysen yazman gerekmez.' : 'Bir kez yaz: davet linkin bilgiyi arkadaşlarına taşır. Linki yalnızca özelden gönder.';
    }
    for (const k of ['katil', 'kur']) {
      const f = $('.mn-' + k), hata = (h, el) => { f.querySelector('.mn-hata').textContent = h; el.focus(); };
      f.onsubmit = e => {
        e.preventDefault(); const u = f.au.value.trim(), p = f.ap.value.trim();
        if (!u !== !p) { f.querySelector('.mn-aktar').open = true; hata('Aktarıcının kullanıcı adı ve şifresi birlikte yazılmalı.', u ? f.ap : f.au); return; }
        const h = a.sec(k, { ad: f.ad.value, kod: f.kod ? f.kod.value : '', aktar: u ? { u, p } : null }); if (h) hata(h, f.kod);
      };
      f.querySelector('.mn-aktarSil').onclick = () => { a.aktarSil(); aktarYaz(f); };
    }
    $$('.mn-ayar input[type=range]').forEach(i => { i.oninput = () => { if (i.dataset.ses) a.sesKoy(i.dataset.ses, +i.value / 100); else a.hudKoy(+i.value / 100); surgu(); }; });
    $$('.mn-sekme button').forEach(b => { b.onclick = () => sekme(b.dataset.s); });
    $$('.mn-sec3').forEach(g => { g.onclick = e => { const b = e.target.closest('button'); if (!b) return; const k = g.dataset.ay, v = +b.dataset.v; basili(g, v); if (k === 'kalite') { a.kaliteKoy(v); surgu(); return; } a.tercihKoy(k, v); if (k === 'kar') yagsin = v; else s.style.setProperty('--boy', v); }; });
    s.addEventListener('click', e => { if (!basladi && !basla.contains(e.target) && basla.onclick) basla.onclick(); });   // sahnenin dışında kalan karanlığa basınca da başlar
    document.addEventListener('keydown', e => {                        // belgede dinlenir: boş bir yere basılınca odak menüden çıksa da klavye çalışsın
      if (!acik() || !s.classList.contains('acik') || s.classList.contains('yukle')) return;
      if (e.key === 'Escape' && s.dataset.yuz !== 'menu') { e.stopPropagation(); yuz('menu'); return; }
      const d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (!d || s.dataset.yuz !== 'menu') return;
      e.preventDefault(); const l = $$('.mn-menu button'); l[(l.findIndex(b => b.classList.contains('sec')) + d + l.length) % l.length].focus();
    }, true);

    /* akış */
    let disari = [], kapan = 0, basladi = false;
    const kilitle = v => { if (v) { disari = [...document.body.children].filter(el => el !== s && !el.inert && el.tagName !== 'SCRIPT'); disari.forEach(el => { el.inert = true; }); } else { disari.forEach(el => { el.inert = false; }); disari = []; } };   // menü açıkken klavye arkadaki sayfaya geçmesin
    function indir() {                                                 // görseller ancak menü açılınca iner
      if (hazir) return hazir;
      soguk.src = YOL + 'pencere-sonuk.webp'; sicak.src = YOL + 'pencere.webp'; on.src = YOL + 'on.webp'; buguR.src = YOL + 'bugu.webp';
      for (const h of Object.values(hayvanlar)) for (const k in h.v) h.res[k].src = YOL + h.v[k].file;
      return (hazir = Promise.all([soguk.decode(), buguR.decode(), document.fonts.load('600 50px Eczar', 'Başlamak için tıkla')]).catch(() => {}));
    }
    async function ac({ bugu = true, yazi = ['Başlamak', 'için tıkla'], tikla = null } = {}) {
      clearTimeout(kapan); basladi = false; s.className = 'mn'; s.hidden = false; s.dataset.yuz = 'menu'; s.style.setProperty('--boy', a.tercih('boy', 1)); $('.mn-oku').textContent = yazi.join(' '); kilitle(true);
      basla.onclick = () => baslat(tikla);
      await indir(); if (s.hidden) return;
      s.classList.add('var');                                            // resimler indi: sahne koyuluktan yumuşakça belirir
      if (!calis) { calis = true; onceki = performance.now(); if (azalt()) karCiz(0, 0); requestAnimationFrame(dongu); }
      for (const h of Object.values(hayvanlar)) { clearTimeout(h.z); h.git(); } hayvanlar.geyik.gel();
      if (bugu) { buguKur(yazi); basla.focus({ preventScroll: true, focusVisible: false }); } else { basladi = true; bx.clearRect(0, 0, 1600, 900); s.classList.add('acik'); yuz('menu'); hayvanlar.kus.don(7); }
    }
    function baslat(tikla) {
      if (basladi) return;                                               // çift tıklama iki kez başlatmasın
      basladi = true; a.basladi();
      if (tikla) { buguCek(); saat = [setTimeout(tikla, azalt() ? 0 : 900)]; return; }      // davet linki: menüye uğramaz
      satirlar(); s.classList.add('acik'); buguCek(); saat = [setTimeout(() => { if (s.dataset.yuz === 'menu') yuz('menu'); }, azalt() ? 0 : 1200)]; hayvanlar.kus.don(7);
    }
    function kapat() { s.classList.add('bitti'); kilitle(false); kapan = setTimeout(() => { s.hidden = true; calis = false; saat.forEach(clearTimeout); for (const h of Object.values(hayvanlar)) { clearTimeout(h.z); h.git(); } }, azalt() ? 0 : 900); }
    /* Yükleme ekranı: çizgi a.ilerleme()'nin söylediği gerçek aşamaya gider; aşama uzun sürerse durmuş sanılmasın diye içinde yavaşça ilerler.
       En az 2,4 sn durur ki ipucu okunabilsin. */
    async function yukle(kim, ipucu, is) {
      if (s.classList.contains('yukle')) return;
      $('.mn-kim').textContent = kim; $('.mn-ipucu').textContent = ipucu; s.classList.add('yukle'); hayvanlar.kus.kac(); if (document.activeElement) document.activeElement.blur();
      const cizgi = $('.mn-cizgi i'), adim = $('.mn-adim'), t0 = performance.now(); let p = 0; cizgi.style.transform = 'scaleX(0)';
      await new Promise(son => {
        const tik = setInterval(() => {
          const gecen = performance.now() - t0, i = a.ilerleme(), sinir = Math.min(i.pay, gecen / 2400);
          p = Math.max(p, p + (sinir - p) * .16, Math.min(i.sonraki - .03, p + .0006));
          if (i.pay >= 1 && gecen > 2400 || gecen > 40000) { clearInterval(tik); p = 1; setTimeout(son, 180); }
          cizgi.style.transform = `scaleX(${p.toFixed(4)})`; const ad = i.pay < 1 || p > .92 ? i.ad : 'Masa hazırlanıyor'; if (adim.textContent !== ad) adim.textContent = ad;
        }, 40);
      });
      await a.ciz(); is(); kapat();
    }
    return { ac, kapat, yukle, acik, hayvanlar };
  }
  window.KMENU = { kur };
})();

/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — KARAKTER EKRANININ 3D KARAKTERİ (2026-12-30)
   Savaş alanındaki askerin aynısı, yakından: duruşu ve elindekiler savas/iskelet.js'ten. Oyunu tanımaz; ne göstereceğini ekran.js söyler.
     const g = KARAKTER_3D(THREE, canvas, { ac(ad) → gltf, kalite() → { carp, savas, ornek, golge, fps }, azalt() → bool, kutu() → { x, y, w, h }, kare() })
     g.goster({ ad, sinif, tut: { durus, sag, sol }, boy }) → söz: true iskeletli (elindeki değişir), false hazır model (değişmez)
     g.el('sag' | 'sol' | 'gogus') → [x, y] tuvalde · g.cevir(radyan) · g.calis(ac) · g.boyut() · g.kapat()
   kutu: karakterin sığacağı yer (tuvalin sol üstünden, piksel). kare: her çizimden sonra (bağ çizgileri için).
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
const BOY = 1.85, ACIK = 27 * Math.PI / 180, UZAK = 5.3, ORTA = 0.82;   // kamera: bakış açısı, uzaklık, baktığı yükseklik
kok.KARAKTER_3D = (T, tuval, sec) => {
  const G = new T.WebGLRenderer({ canvas: tuval, antialias: sec.kalite().ornek > 0, alpha: true });
  G.toneMapping = T.ACESFilmicToneMapping; G.shadowMap.type = T.PCFSoftShadowMap;
  const S = new T.Scene(), K = new T.PerspectiveCamera(27, 1, 0.1, 60), V = new T.Vector3(), Y = new T.Vector3(0, 1, 0);
  // Işık: solda mum (sıcak), arkada pencere (soğuk); ayağının altında yalnızca gölge
  const mum = new T.DirectionalLight('#ffd09a', 3.3), pencere = new T.DirectionalLight('#9dbbe6', 3), yer = new T.Mesh(new T.CircleGeometry(1.5, 48), new T.ShadowMaterial({ opacity: 0.32 }));
  mum.position.set(-3, 3.4, 4.2); pencere.position.set(3.4, 3.2, -4); mum.shadow.bias = -0.0004; mum.shadow.normalBias = 0.02;
  Object.assign(mum.shadow.camera, { left: -2, right: 2, top: 2.6, bottom: -1 });
  yer.rotation.x = -Math.PI / 2; yer.receiveShadow = true;
  const tut = new T.Group(); S.add(new T.HemisphereLight('#a9bdd0', '#2a2018', 1.05), mum, pencere, yer, tut);
  const uP = { value: new T.Color('#fff') }, dosya = {}, kalip = new Map();
  let I = null, mal = null, ben = null, yaw = 0.28, tepe = BOY, W = 0, H = 0, t = 0, once = 0, raf = 0, calisiyor = false, kirli = true, sira = 0, kapandi = false;
  const oku = ad => (dosya[ad] = dosya[ad] || sec.ac(ad).then(g => g.scene, e => { delete dosya[ad]; throw e; }));
  function malzeme() {                                                // savaştaki askerin malzemesi (metal ve parlayan parçalar aTur ile ayrılır)
    if (mal) return mal;
    mal = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.74, emissive: '#fff', emissiveIntensity: 0.12 });
    mal.onBeforeCompile = s => { s.uniforms.uParla = uP; s.vertexShader = I.MALZ.v(s.vertexShader);
      s.fragmentShader = I.MALZ.f(s.fragmentShader).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=vColor.rgb;'); };
    return mal;
  }
  function birak() { if (!ben) return; tut.remove(ben.nesne); ben.at(); ben = null; }
  function hazirModel(sahne) {                                        // kendi modeli henüz olmayan sınıf: elindekiler gövdeye yapışık, duruşu sabit
    const g = sahne.clone(true), sil = [];
    g.traverse(o => { if (!o.isMesh) return; const e = o.material, m = new T.MeshStandardMaterial({ map: e.map, color: e.map ? '#fff' : e.color, roughness: 0.7, emissive: '#fff', emissiveMap: e.map, emissiveIntensity: e.map ? 0.12 : 0 }); o.material = m; o.castShadow = o.receiveShadow = true; sil.push(m); });
    g.scale.setScalar(BOY); return { nesne: g, tepe: BOY, at: () => sil.forEach(m => m.dispose()) };
  }
  function iskeletli(asker, silah, p) {
    I = I || kok.ISKELET(T);
    const ad = [p.ad, p.tut.durus, p.tut.sag, p.tut.sol].join('|'); let k = kalip.get(ad);
    if (!k) { k = I.kalip(asker, silah, p.sinif, p.tut); kalip.set(ad, k); }
    for (const [a, x] of kalip) { if (kalip.size <= 8) break; if (a !== ad && !(ben && ben.k === x)) { x.geo.dispose(); kalip.delete(a); } }
    const b = I.kur(k, malzeme(), 1.3); uP.value.copy(I.parla(p.sinif));
    b.nesne.scale.setScalar(BOY); b.ag.castShadow = b.ag.receiveShadow = true;
    return { nesne: b.nesne, b, k, tepe: Math.min(1.25, Math.max(1, p.boy || 1)) * BOY, at: b.at };
  }
  async function goster(p) {
    const no = ++sira;
    if (!p) { birak(); kirli = true; return null; }
    const asker = await oku(p.ad); let kem = false; asker.traverse(o => { if (o.isSkinnedMesh) kem = true; });
    const silah = kem ? await oku('silahlar').catch(e => { console.warn('Silahlar açılamadı, elleri boş duracak:', e); return null; }) : null;
    if (no !== sira || kapandi) return null;
    const yeni = kem ? iskeletli(asker, silah, p) : hazirModel(asker);
    birak(); ben = yeni; tut.add(ben.nesne); tepe = ben.tepe; kirli = true;
    return kem;
  }
  function boyut() {
    const w = tuval.clientWidth, h = tuval.clientHeight, q = sec.kalite(); if (!w || !h) return;
    W = w; H = h; G.setPixelRatio(Math.min(kok.devicePixelRatio || 1, q.savas) * q.carp); G.setSize(W, H, false);
    if (G.shadowMap.enabled !== q.golge > 0 && mal) mal.needsUpdate = true;
    G.shadowMap.enabled = mum.castShadow = q.golge > 0; if (q.golge) mum.shadow.mapSize.set(1024, 1024);
    kirli = true;
  }
  // Karakter kutunun içine tam sığar: şapkası uzunsa (büyücü) kamera geri çekilir
  function kamera() {
    const k = sec.kutu(), o = tepe / BOY, u = UZAK * o, h = Math.max(80, Math.min(k.h, k.w * 2.1)), yari = Math.tan(ACIK / 2) * H / h;
    K.fov = Math.atan(yari) * 360 / Math.PI; K.aspect = W / H;
    K.setViewOffset(W, H, W / 2 - (k.x + k.w / 2), H / 2 - (k.y + k.h / 2), W, H);
    K.position.set(0, 1.12 * o, u); K.lookAt(0, ORTA * o + 0.02, 0); K.updateMatrixWorld();
  }
  function ciz() {
    if (tuval.clientWidth !== W || tuval.clientHeight !== H) boyut();
    if (!W || !H) return;
    kamera(); tut.rotation.y = yaw; tut.updateMatrixWorld();
    if (ben && ben.b) ben.b.kare(t, { x: 0, z: 0, yaw, boy: BOY, sira: false, guc: sec.azalt() ? 0 : 1, kisi: 'savasci', saldiri: null, darbe: null, kacin: null, olum: null, kalk: null, yuru: null, don: null });
    G.render(S, K); if (sec.kare) sec.kare();
  }
  function dongu(n) {
    raf = 0; if (!calisiyor || kapandi) return; raf = kok.requestAnimationFrame(dongu);
    const dur = !ben || !ben.b || sec.azalt();                       // kıpırdayan bir şey yoksa yalnızca değişince çizilir
    if (dur ? !kirli : n - once < 1000 / sec.kalite().fps - 2) return;
    t += Math.min(0.1, (n - once) / 1000); once = n; kirli = false; ciz();
  }
  function el(q) {
    if (!ben || !ben.b || !W) return null;
    if (q === 'gogus') V.set(0, 1.22, 0.16).applyAxisAngle(Y, yaw); else ben.b.yer(q, V);
    V.project(K); return [(V.x + 1) / 2 * W, (1 - V.y) / 2 * H];
  }
  return { goster, el, boyut, ciz, kirlet: () => { kirli = true; }, cevir: r => { yaw += r; kirli = true; }, kopuk: () => G.getContext().isContextLost(),
    calis: ac => { calisiyor = !!ac && !kapandi; kirli = true; once = 0; if (calisiyor && !raf) raf = kok.requestAnimationFrame(dongu); },
    kapat: () => { if (kapandi) return; kapandi = true; calisiyor = false; kok.cancelAnimationFrame(raf); birak(); kalip.forEach(k => k.geo.dispose()); if (mal) mal.dispose(); yer.geometry.dispose(); yer.material.dispose(); G.dispose(); } };
};
})(typeof window !== 'undefined' ? window : globalThis);

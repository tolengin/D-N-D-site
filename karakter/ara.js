/* ═══════════════════════════════════════════════════════════════════
   KERVANSARAY — YETENEKLER PENCERESİ VE CÜMLEYLE ARAMA (2026-12-30): "Ne yapmak istiyorsun?"
   Oyuncu yetenek adı bilmeden kendi cümlesini yazar ("yalanını anlamak"), hangi zarı atacağı çıkar. Yazılan cümle ekrandan çıkmaz.
     YETENEK.ara(cümle, liste) → en çok 3 zar anahtarı, en uygunu önce. liste: [{ z: 'skill:insight', en, tr, ab, hint }] (index.html, zrTanim)
     YETENEK.notlar(anahtarlar) → sık karışan çiftin tek satırlık ayrımı
     YETENEK.html(v), YETENEK.govde(v) → pencere (masada, renderMe) ve arama kutusunun altı
   Denemesi araclar/test/ara_test.js. Yeni sözcük eklenince oraya da bir cümle eklenir.
   ═══════════════════════════════════════════════════════════════════ */
(kok => {
'use strict';
/* Sözcüğün kökü yeter: "tirman" → tırmanmak, tırmanıyorum. Sonunda = varsa tam o sözcük, * varsa ağır basar, ~ varsa tek başına az şey söyler. Yazım: katla()'dan geçmiş hâl. */
const SOZ = {
  'skill:acrobatics': 'denge takla siyril yuvarlan kaygan cambaz ip= ipte= ipin= perende dus= duserken dusmeden kivrak buz= buzda kay= kayarak* kayip dar= akrobat kacin kivril ciftetakla sarkac salla oktan* oklardan* kacin kopru* kutuk* kutug*',
  'skill:animalHandling': 'hayvan* kopek* kopeg* kurt= kurdu* at= ata= ati= atim binek* eyer evcil ehli sakinles yatistir bin= binmek ayi= ayiyi katir esek deve sahin* kus= kusu kedi* sur= besle* oksa* sahiplen eger= egere* egeri* atimi* atini urkutmeden* ahir',
  'skill:arcana': 'buyu sihir run= runu runler tilsim portal duzlem parsomen lanet* asa= asanin mistik iksir* sihirbaz ruhani parsomeni* element* cagir buyulu* buyuyu* cember sihri',
  'skill:athletics': 'tirman* yuz= yuzmek* yuzerek* yuzuyor* atla zipla sicra gures it= itmek itiyor iterek tutun kir= kirmak* kiriyor kirarak kiralim zorla duvar kapi= kapiyi bogus kos= kosmak kosarak kosuyor kopar* halat ipten* akinti* omuz tekme parcala* devir* yikmak* yik= yikip surukle* asil= asilmak ziplay kacmak kovala* yetis* pencere tasiyarak barikat nehir* nehri* yere= yatir* ittir* cukur hendek*',
  'skill:deception': 'yalan soyle uydur* blof* kandir* kilik* numara sahte* aldat* rol= inandir* oyala dagit* oyala* gibi* hile taklit* bahane* gizle= saklamak kilig* rolune* tuzaga= yaniltmak* yanilt* yem= kimlig tanit* elcisiyim* kendimi yanlis* numarasi* davran* masum',
  'skill:history': 'gecmis eski tarih krallik efsane hanedan savas kral= krali arma= armasi mezar* yazit* anit* aile= ailesi kalinti* harabe* olay bayrak* imparator* kahraman biliyorum taniyor sehir sehri dilde kasaba soylu= soylular sikke',
  'skill:insight': 'yalan* yakala* niyet* guven samimi* suphe* durust* sez= sezmek sezgi dogru= dogruyu gercek hissed icinden sakliyor= dusunuyor gergin* korkuyor* sinirli* duygu* sakliyor* amac* ciddi* kast hakli guvenil* sahiden dogruluk inanmali* inanayim* inan= anla~ gerceg* soyledig* soyluyor~ kuruyor',
  'skill:intimidation': 'tehdit* korkut* sindir* gozdagi bagir sert urkut* zorla= konustur* gozunu= dov= dovmek dovecegim* boyun= silah* kukre* zorbalik* hesap= caydir* susmasini tehdid* boynuna* dayamak',
  'skill:investigation': 'ipucu* ara= aramak ariyor arastir* incele* tuzak* gecit gizli cozmek kitap delil* bulmaca* bul= bulmak sifre cekmece* karistir* cesed* ceset* kanit* mekanizma* ipuclar* yokla* kontrol= dusur= bozmak= hesapla* gizem* kopya oda= odayi odada not= notu incele* coz= bilmece* kitabi kitaplar sifreyi* sifresi* mektup cinayet* raflar',
  'skill:medicine': 'yara* kanama* hastalik* teshis bayil iyiles sar= sarmak sariyor zehir olmus nabiz* nabz* tedavi* pansuman oldu= kemik* kemig* zehr* zehir* ayaga* ayilt* uyandir* ilk= yardim= olmus* olum= nefesi ates= sagalt* kurtar* dirilt* hasta* ilac* merhem* acisini* kalp= kalbini kani= kanini kanama atesini* olduguna oldug= oldugunu* yanig',
  'skill:nature': 'bitki* mantar* hava= havayi* arazi iklim orman ot= otu otlar agac doga cicek canavar* yaratik* firtina* yagmur* kar= yagacak* bulut* mevsim* tas= maden* zehirli meyve* yenir* yaprak* cins= turu= hayvanin gokyuzu*',
  'skill:perception': 'fark= farket duy= duymak duyuyor gor= gormek goruyor dinle* nobet* bak= bakmak bakiyor bakin ses= sesi= sesler gozetle* etraf cevre izleyen pusuyu* kokla koku= say= saymak saymaya kokuyu kokusu* koklamak* isig* uzak ufuk* ufku goz= goremiyor* birisi* kimse= gelen= yaklasan* tehlike* gurultu* kulak* kac= karanlikta',
  'skill:performance': 'sarki* dans* muzik* sahne* hikaye* eglendir* cal= calmak= oyna enstruman* siir* lavta davul* soyle= anlatmak= masal* gosteri* tiyatro* taklidi* alkis* moral* costur* nutuk* konusma= fikra* seyirci* lut=',
  'skill:persuasion': 'razi* pazarlik* rica* yalvar* anlas* indirim* ikna ozur baris* arabulu* fiyat* ucuz* yardim= yardimini iste= istemek ricada teklif* konusarak* yatis= sakin= ortak* guvenini* gonlunu* gonul* uzlas* davet* borc* konus= konusmak nezaket* sefaat* izin= izni ayart* rusvet* yalvar istemek* bedava* hanci',
  'skill:religion': 'tanri tapinak ayin tarikat kutsal rahip dua= duayi dini sembol inanc mezhep* seytan* melek* olumsuz* hortlak* cenaze* dualar* ilahi peygamber* sunak* inanis* lanetli= hayalet* kutsa* ruhu= huzur',
  'skill:sleightHand': 'cal= calmak caliyor asir* yankesici* cep cebin* cebinden* kilit* kilid* maymuncuk* avuc* cebe hirsiz* yerlestir* kese= kesesini bicag* bicak yuzug* cebim* kart= kartlar* hile= masa= almak= sandig* sandik bozmak* ceb= el= elinden* eline= kilit= degistir* koy= koymak kelepce* zar= dugum* cozup* anahtar* cantasindan* mektub* kadeh* sarab* cebini* gizlice~',
  'skill:stealth': 'saklan* gizlice* gizlen* sessiz* siz= sizmak* siziyor pusu= sinsi* parmak= gorunmeden* gorulmeden* fark= arkasindan* yaklas* yanindan* gecmek= kac= sivis* sezdirmeden* farkettirmeden* golge* karanlik* izimi= kamufl* iceri= suzul* cit= takip= kalabalig* karis suzulup cikarmadan* edilmeden* ilerle',
  'skill:survival': 'iz= izi izle= izleri* izini* avlan* kaybol kamp* yon= yonu* yiyecek* ates= surmek suruyor barinak* takip* yol= yolu yolumuz* barin* yakmak* pusula* su= suyu balik= balik* tuzak= harita* kesif* hayatta doga= soguk= firtinada* gunbatimi dag= magara= col= geyik* tavsan* izine* izin= kuzey* guney* temiz',
  'ability:str': 'kaldir* buk= bukmek* tasi= tasimak* cek= cekmek agir= agirligi*',
  'ability:int': 'ezber* mantik* hesap=',
  'ability:con': 'nefes* dayan* uykusuz* ayakta= icki direnmek* yorgun* soguga* aclig* acliga* sicaga* icmek* katlan* uyumadan* uyanik* yarisi= kalmak~',
};
const KARIS = [                                                        // sık karışan çiftler ve tek satırlık ayrımı
  ['skill:athletics', 'skill:acrobatics', 'Gücünle yapıyorsan <b>Athletics</b>, dengeyle ve çeviklikle yapıyorsan <b>Acrobatics</b>.'],
  ['skill:perception', 'skill:investigation', 'Gözünle, kulağınla fark ediyorsan <b>Perception</b>, ipuçlarını kafanda birleştiriyorsan <b>Investigation</b>.'],
  ['skill:insight', 'skill:perception', 'Bir kişinin niyetini okuyorsan <b>Insight</b>, çevrende bir şeyi görüp duyuyorsan <b>Perception</b>.'],
  ['skill:deception', 'skill:insight', 'Yalanı sen söylüyorsan <b>Deception</b>, karşındakinin yalanını yakalıyorsan <b>Insight</b>.'],
  ['skill:persuasion', 'skill:deception', 'Doğruyla razı ediyorsan <b>Persuasion</b>, yalanla kandırıyorsan <b>Deception</b>.'],
  ['skill:persuasion', 'skill:intimidation', 'Güzellikle razı ediyorsan <b>Persuasion</b>, korkutarak yaptırıyorsan <b>Intimidation</b>.'],
  ['skill:stealth', 'skill:sleightHand', 'Kendini saklıyorsan <b>Stealth</b>, elindeki bir şeyi gizlice alıp koyuyorsan <b>Sleight of Hand</b>.'],
  ['skill:stealth', 'skill:perception', 'Fark edilmemeye çalışıyorsan <b>Stealth</b>, sen fark etmeye çalışıyorsan <b>Perception</b>.'],
  ['skill:nature', 'skill:survival', 'Doğayı tanıyıp biliyorsan <b>Nature</b>, içinde yol bulup yaşıyorsan <b>Survival</b>.'],
];
const KURT = ['kurtarma', 'kurtarmasi', 'kurtaris', 'kurtarisi', 'save', 'saving', 'throw'];   // tam sözcük: "onu kurtarmak" kurtarma zarı değil
// "Tırman" → "tirman"; çift harf teke iner ("yallan", "Passive"): klavye hatası aramayı bozmasın
const katla = t => String(t || '').toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i').replace(/(.)\1+/g, '$1');
const sozler = q => katla(q).split(/[^a-z0-9]+/).filter(w => w.length > 1);

let son = null, SOZL = null;                                           // sözlük bir kez kurulur (liste değişmez)
function sozluk(liste) {
  if (son === liste) return SOZL;
  son = liste;
  return (SOZL = liste.filter(t => !t.z.startsWith('save:')).map(t => [t.z, [
    ...(SOZ[t.z] || '').split(' ').filter(Boolean).map(w => [katla(w.replace(/[=*~]/g, '')), w.endsWith('='), w.endsWith('*') ? 3 : w.endsWith('~') ? 1 : 2]),
    ...sozler(`${t.en} ${t.tr} ${t.z.startsWith('ability:') ? t.ab : ''}`).filter(w => w !== 'of' && w !== 'bilgisi').map(w => [w, w.length < 5, 6]),
  ]]));
}
const puanla = (w, [k, tam, g], yarim) => (w === k ? g + 0.5 : !tam && k.length > 2 && w.startsWith(k) ? g : yarim && w.length > 2 && k.startsWith(w) ? g * 0.8 : 0);
function ara(q, liste) {
  const ks = sozler(q); if (!ks.length) return [];
  if (ks.some(w => KURT.includes(w))) {                 // "dex kurtarma", "wisdom save"
    return liste.filter(t => t.z.startsWith('save:') && sozler(`${t.ab} ${t.en} ${t.tr}`).some(a => !KURT.includes(a) && ks.some(w => w.length > 2 && a.startsWith(w)))).slice(0, 3).map(t => t.z);
  }
  const p = sozluk(liste).map(([z, l]) => [z, ks.reduce((n, w, i) => n + Math.max(0, ...l.map(s => puanla(w, s, i === ks.length - 1))), 0)]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]);
  return p.filter(x => x[1] >= p[0][1] * 0.65).slice(0, 3).map(x => x[0]);
}
const notlar = zs => KARIS.filter(c => zs.includes(c[0]) && zs.includes(c[1])).slice(0, 1).map(c => c[2]);

/* ───────── Pencere ─────────
   v: { q, hepsi: [{ z, en, tr, ab, hint, b: '+5', p: 0|1|2 }], pb: '+2', dz: 'normal'|'adv'|'dis', ilk } ; p: 1 yetkin, 2 uzman */
const h = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const ORNEK = ['yalanını anlamak', 'kapıyı kırmak', 'iz sürmek', 'gizlice geçmek'], IPUCU = 'Bir zarın üstüne gel, ne işe yaradığı burada yazar.';
const anlat = t => (t ? `<b lang="en">${h(t.en)}</b>, ${h(t.tr)}: ${h(t.hint)}` : IPUCU);
const IM = '<i class="yt-im" aria-hidden="true"></i>';                 // iyi olduğun zarın işareti: dolu baklava (çok iyi: iki tane)
const im = t => (t.p ? `<span class="yt-ims">${IM.repeat(t.p)}</span>` : '');
const soz = t => (t.p ? (t.p > 1 ? ', çok iyi olduğun' : ', iyi olduğun') : '');
const dug = (t, ic, cls = '') => `<button data-act="yet-at" data-z="${t.z}"${cls || t.p ? ` class="${[cls, t.p ? 'iy' : ''].filter(Boolean).join(' ')}"` : ''} aria-label="${h(t.en)}, ${h(t.tr)}${soz(t)}: ${t.b}, zar at">${ic}</button>`;
const KZ_NOT = 'Bunu sen seçmezsin, başına bir şey gelince atarsın: alevden sıyrılmak, zehre dayanmak, büyüye direnmek. DM hangisini atacağını söyler.';
function govde(v) {
  const bul = z => v.hepsi.find(t => t.z === z), harf = sozler(v.q).join('').length;
  if (harf > 1) {
    const zs = ara(v.q, v.hepsi), l = zs.map(bul), n = notlar(zs)[0];
    if (l.length) return `<h3>${l.length > 1 ? 'Bunlardan biri' : 'Bunu at'}</h3><div class="yt-son">${l.map(t => dug(t, `<span><b lang="en">${im(t)}${h(t.en)}</b><small>${h(t.tr)}. ${h(t.hint)}</small></span><strong>${t.b}</strong>`)).join('')}</div>${n ? `<p class="yt-ack">${n}</p>` : ''}`;
    if (harf > 3) return '<p class="yt-yok">Bunu bulamadım. Ne yapmak istediğini DM\'ine söyle, hangi zarı atacağını o seçer.</p>';
  }
  // İki ayrı bölüm (2026-12-30, kullanıcı: "hepsi birbirine benziyor, kurtarma zarları normal görevmiş gibi"): solda senin denediğin işler, sağda başına gelenler
  const ab = v.hepsi.filter(t => t.z.startsWith('ability:')), ki = t => t.z.split(':')[1];
  const kol = a => { const l = v.hepsi.filter(t => t.z.startsWith('skill:') && t.ab === a.ab); return `<div class="yt-kol">${dug(a, `<span><b>${a.ab.toUpperCase()}</b><small>${h(a.tr)}</small></span><strong>${a.b}</strong>`, 'yt-ab')}${l.map(t => dug(t, `<span><b lang="en">${im(t)}${h(t.en)}</b><small>${h(t.tr)}</small></span><strong>${t.b}</strong>`)).join('') || '<p>Becerisi yok. Uzun koşmak, nefes tutmak gibi dayanma işleri.</p>'}</div>`; };
  const mod = (k, ad) => `<button role="radio" data-act="dice-mode" data-mode="${k}" aria-checked="${(v.dz || 'normal') === k}">${ad}</button>`;
  return `<p class="yt-orn">Örnek: ${ORNEK.map(o => `<button data-act="yet-orn" data-o="${o}">${o}</button>`).join('')}</p>
    <div class="yt-iki"><section class="yt-is" aria-labelledby="ytIsB"><h3 id="ytIsB">Bir iş denemek</h3><p>Üstte yetenek, altında o yeteneğin becerileri. İşine uyan beceri varsa onu at, yoksa üsttekini.</p><div class="yt-a6">${ab.map(kol).join('')}</div></section>
    <section class="yt-kz" aria-labelledby="ytKzB"><h3 id="ytKzB">${kalkan}Kurtarma zarı</h3><p>${KZ_NOT}</p><div class="yt-k6">${ab.map(a => bul('save:' + ki(a))).filter(Boolean).map(t => dug(t, `<span><b>${im(t)}${t.ab.toUpperCase()}</b><small>${h(t.tr.replace(/ kurtarması$/, ''))}</small></span><strong>${t.b}</strong>`)).join('')}</div></section></div>
    <div class="yt-alt"><p class="yt-acik">${IM}iyi olduğun zar${v.pb ? `, ${v.pb} eklenmiş hâli` : ''}</p><p class="yt-ack" id="yetAck">${IPUCU}</p>
    <div class="yt-dz" role="radiogroup" aria-label="Sonraki zar">${mod('dis', 'Dezavantaj')}${mod('normal', 'Normal')}${mod('adv', 'Avantaj')}</div><button class="yt-tep" data-act="yet-tepsi">Elinle zar at</button></div>`;
}
const kalkan = '<svg class="ic" aria-hidden="true"><use href="#i-kalkan"/></svg>';
const html = v => `<section class="cb-pan yt${v.ilk ? ' ilk' : ''}" id="yetPen" aria-label="Bütün zarlar"><div class="yt-ust"><input id="yetSoz" type="search" placeholder="Ne yapmak istiyorsun?" aria-label="Ne yapmak istiyorsun?" value="${h(v.q)}" autocomplete="off" spellcheck="false" maxlength="80"><button data-act="yet-kapat" class="yt-kapa" title="Kapat (Esc)" aria-label="Zarları kapat"><svg class="ic" aria-hidden="true"><use href="#i-x"/></svg></button></div><div id="yetGov" aria-live="polite">${govde(v)}</div></section>`;

kok.YETENEK = { ara, notlar, html, govde, anlat, katla };
})(typeof window === 'undefined' ? globalThis : window);

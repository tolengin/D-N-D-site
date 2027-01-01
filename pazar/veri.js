/* KERVANSARAY — PAZARIN KURALLARI (window.PVERI). Satıcı çeşitleri, hazır mallar, hangi malın hangi resmi, satıcının sözleri, fiyat ve pazarlık hesabı.
   Oyunu ve ağı tanımaz; index.html BÖLÜM 10g ile pazar/ekran.js okur. Paralar bakır (cp) cinsinden. Denemesi: araclar/test/pazar_test.js */
(() => {
const sik = (x, a, b) => Math.min(b, Math.max(a, x)), tam = v => { const n = parseInt(v, 10); return Number.isFinite(n) ? n : 0; };

/* ───────── Satıcılar: her çeşidin bir erkeği (e), bir kadını (k) var. raf: tezgâhın üstü (en çok 12), liste: "Ufak tefek", gizli: DM tanıtana kadar oyuncuya hiç gitmez ───────── */
const RAF_EN = 12;
const TUR = {
  pazar: { ad: 'Tüccar', yeni: 'Her şeyden biraz', dukkan: 'Karma tezgâh', ic: 'kese', kese: 20000, e: ['Tüccar Mirza', 'mirza'], k: ['Tüccar Gülbahar', 'pazar-k'],
    raf: ['Leather Armor', 'Chain Shirt', 'Shield', 'Longsword', 'Shortbow', 'Light Crossbow', 'Potion of Healing', 'Antitoxin', 'Dagger', 'Quarterstaff', 'Lantern, Hooded', "Clothes, Traveler's"],
    liste: ['Rope', 'Torch', 'Rations', 'Waterskin', 'Bedroll', 'Backpack', 'Oil', 'Tinderbox', 'Arrows', 'Bolts', 'Crowbar', 'Grappling Hook', 'Tent', "Healer's Kit", "Thieves' Tools", 'Caltrops', 'Mirror', 'Map', 'Candle', 'Blanket'], gizli: ['Potion of Healing (greater)'],
    selam: ['Hoş geldin yolcu. Elini sürmekten çekinme, bakmak bedava.', 'Uzak yoldan geldim, yüküm ağır. Biraz hafiflet beni.', 'Ne ararsan var. Yoksa da haftaya bulurum.'] },
  silah: { ad: 'Silahçı', yeni: 'Kılıç, balta, yay', dukkan: 'Silahçı', ic: 'uzunkilic', kese: 50000, e: ['Demirhan Usta', 'silah-e'], k: ['Aybüke Usta', 'silah-k'],
    raf: ['Longsword', 'Shortsword', 'Rapier', 'Scimitar', 'Greatsword', 'Battleaxe', 'Greataxe', 'Warhammer', 'Halberd', 'Spear', 'Longbow', 'Light Crossbow'],
    liste: ['Dagger', 'Handaxe', 'Mace', 'Morningstar', 'Flail', 'Maul', 'Trident', 'War Pick', 'Javelin', 'Shortbow', 'Hand Crossbow', 'Heavy Crossbow', 'Quarterstaff', 'Whip', 'Sling', 'Arrows', 'Bolts', 'Bullets, Sling', 'Quiver'], gizli: ['Weapon, +1'],
    selam: ['Ocak sıcak, çelik soğuk. Hangisine geldin?', 'Kabzayı tut, tart. Eline oturmayanı satmam sana.', 'Vitrin için kılıç yapmam. Bunların hepsi keser.'] },
  zirh: { ad: 'Zırhçı', yeni: 'Zırh ve kalkan', dukkan: 'Zırhçı', ic: 'plaka', kese: 50000, e: ['Kaya Usta', 'zirh-e'], k: ['Selcen Usta', 'zirh-k'],
    raf: ['Padded Armor', 'Leather Armor', 'Studded Leather Armor', 'Hide Armor', 'Chain Shirt', 'Scale Mail', 'Breastplate', 'Half Plate Armor', 'Chain Mail', 'Splint Armor', 'Plate Armor', 'Shield'],
    liste: ['Ring Mail', "Clothes, Traveler's", 'Robe', 'Chain', 'Lock'], gizli: ['Shield, +1'],
    selam: ['Dur, omzunu bir ölçeyim. Söz vermiyorum, bakıyorum.', 'Ağır diye şikâyet eden, sonra teşekküre gelir.', 'Bende iki çeşit müşteri var: zırh alanlar ve keşke alsaydım diyenler.'] },
  iksir: { ad: 'İksirci', yeni: 'İksir, ot, merhem', dukkan: 'İksirci', ic: 'iksir', kese: 40000, e: ['Lokman Dede', 'iksir-e'], k: ['Nergis Ana', 'iksir-k'],
    raf: ['Potion of Healing', 'Potion of Healing (greater)', 'Antitoxin', "Healer's Kit", 'Holy Water', 'Acid', "Alchemist's Fire", 'Potion of Climbing', 'Potion of Animal Friendship', 'Oil', 'Herbalism Kit', 'Perfume'],
    liste: ['Vial', 'Flask', 'Bottle, Glass', 'Component Pouch', "Alchemist's Supplies", 'Candle'], gizli: ['Potion of Healing (superior)'],
    selam: ['Otları dün topladım, daha kokuları üstünde.', 'Neren ağrıyor? Söyle de yanlış şişeyi verme bana dedirtme.', 'Şişeleri sallama yavrum, bazıları alıngandır.'] },
  kutuphane: { ad: 'Kitapçı', yeni: 'Kitap, harita, parşömen', dukkan: 'Kitapçı', ic: 'kitap', kese: 30000, e: ['Kâtip Behram', 'kitap-e'], k: ['Kâtibe Mihri', 'kitap-k'],
    raf: ['Book', 'Book: Chronicle of the Old Kingdoms', 'Book: Foundations of the Arcane', 'Book: Beasts and Herbs of the Wild', 'Book: Gods and Temples', 'Spellbook', 'Spell Scroll (Cantrip)', 'Spell Scroll (Level 1)', 'Map', 'Ink', 'Parchment', 'Magnifying Glass'],
    liste: ['Paper', 'Ink Pen', 'Case, Map or Scroll', 'Candle', 'Lamp'], gizli: ['Manual of Bodily Health', 'Manual of Gainful Exercise', 'Manual of Quickness of Action', 'Tome of Clear Thought', 'Tome of Understanding', 'Tome of Leadership and Influence'],
    selam: ['Ellerin temiz mi? O zaman buyur, istediğini aç.', 'Kitap ödünç vermem. Son verdiğim ejderha ininde kaldı.', 'Aradığının adını bilmiyorsan konusunu söyle.'] },
  buyu: { ad: 'Büyülü eşya', yeni: 'Yüzük, asa, pelerin', dukkan: 'Büyülü eşyalar', ic: 'kristal', kese: 500000, e: ['Şahbaz', 'buyu-e'], k: ['Perizat', 'buyu-k'],
    raf: ['Ring of Protection', 'Cloak of Protection', 'Bag of Holding', 'Wand of Magic Missiles', 'Boots of Elvenkind', 'Goggles of Night', 'Amulet of Health', 'Headband of Intellect', 'Pearl of Power', 'Gauntlets of Ogre Power', 'Broom of Flying', 'Weapon, +1'],
    liste: ['Arcane Focus (crystal)', 'Arcane Focus (orb)', 'Arcane Focus (wand)', 'Potion of Healing (greater)', 'Component Pouch'], gizli: ['Flame Tongue', 'Cloak of Elvenkind'],
    selam: ['Dokunmadan önce sor. Bazıları da sana dokunur.', 'Bunların hiçbiri ucuz değil. Hiçbiri sıradan da değil.', 'Her eşyanın bir sahibi vardır. Bakalım bugün kimi seçecekler.'] },
};
const turu = t => (Object.prototype.hasOwnProperty.call(TUR, t) ? TUR[t] : TUR.pazar);

/* ───────── Resimler: masa/pazar/e-<ad>.webp. Önce malın adı, sonra ikonunun adı; ikisi de yoksa ekran ikonun kendisini koyar ───────── */
const AD_RES = {
  'Potion of Healing (greater)': 'iksir', 'Potion of Healing (superior)': 'iksir_altin', 'Potion of Healing (supreme)': 'iksir_altin', 'Potion of Healing': 'iksir', Acid: 'asit', "Alchemist's Fire": 'ates', 'Molotov Cocktail': 'ates',
  'Potion of Climbing': 'iksir_gumus', 'Potion of Animal Friendship': 'iksir_yesil', Antitoxin: 'panzehir', 'Holy Water': 'kutsalsu', Perfume: 'iksir_mor', 'Poison, Basic': 'asit', Vial: 'sise', Oil: 'yag', 'Oil of Slipperiness': 'yag',
  'Bolts': 'okluk', 'Herbalism Kit': 'otlar', "Alchemist's Supplies": 'havan', "Healer's Kit": 'sifaci', 'Grappling Hook': 'kanca', "Climber's Kit": 'kanca', 'Component Pouch': 'bilye', Pouch: 'bilye', Sack: 'canta', 'Bag of Holding': 'canta',
  'Clothes, Fine': 'giysi', "Clothes, Traveler's": 'pelerin', Costume: 'giysi', 'Spell Scroll (Cantrip)': 'parsomen', 'Spell Scroll (Level 1)': 'tomar', 'Druidic Focus (yew wand)': 'degnek', 'Arcane Focus (staff)': 'asa_kristal',
  'Ring of Protection': 'yuzuk', 'Headband of Intellect': 'tac', 'Goggles of Night': 'gozluk', 'Eyes of the Eagle': 'gozluk', 'Broom of Flying': 'supurge', 'Lantern of Revealing': 'fener', 'Boots of Elvenkind': 'cizme', 'Boots of Speed': 'cizme',
  'Gauntlets of Ogre Power': 'eldiven', 'Bracers of Defense': 'eldiven', 'Bracers of Archery': 'eldiven', 'Weapon, +1': 'kilic', 'Shield, +1': 'kalkan_uzun', 'Shield, +2': 'kalkan_uzun', 'Shield, +3': 'kalkan_uzun', 'Sentinel Shield': 'kalkan_uzun', 'Arrow-Catching Shield': 'kalkan_uzun', 'Flame Tongue': 'buyukkilic',
  'Pearl of Power': 'kure', 'Book: Chronicle of the Old Kingdoms': 'kitap_kirmizi', 'Book: Foundations of the Arcane': 'kitap_mavi', 'Book: Beasts and Herbs of the Wild': 'kitap', 'Book: Gods and Temples': 'kitap_kirmizi', Lute: 'lavta', 'Cheese (wedge)': 'peynir',
};
const IC_RES = {
  sopa: 'buyuksopa', hancer: 'hancer', buyuksopa: 'buyuksopa', elbalta: 'balta', cirit: 'cirit', cekic: 'cekic', topuz: 'topuz', asa: 'sopa', orak: 'orak', mizrak: 'mizrak', dart: 'dart', arbalet: 'arbalet', kisayay: 'yay', sapan: 'sapan',
  savasbalta: 'balta', doven: 'doven', glaive: 'glaive', buyukbalta: 'buyukbalta', buyukkilic: 'buyukkilic', teber: 'teber', kargi: 'mizrak', uzunkilic: 'kilic', gurz: 'gurz', civilitopuz: 'civilitopuz', uzunmizrak: 'mizrak', mec: 'mec', pala: 'pala', kisakilic: 'kisakilic',
  ucdisli: 'ucdisli', savascekic: 'savascekic', kazma: 'kazma', kamci: 'kamci', elarbalet: 'elarbalet', agirarbalet: 'agirarbalet', uzunyay: 'uzunyay',
  kapitone: 'kapitone', deri: 'deri_zirh', percinli: 'percinli', post: 'post', zincirgomlek: 'zincirgomlek', pullu: 'pullu', gogusluk: 'gogusluk', yarimplaka: 'yarimplaka', halkali: 'halkali', zincirzirh: 'zincir_zirh', lamali: 'lamali', plaka: 'plaka', kalkan: 'kalkan_yuvarlak',
  iksir: 'iksir_mavi', sivi: 'iksir_gumus', sirtcanta: 'canta', bilye: 'bilye', tulum: 'yatak', can: 'can', makara: 'kanca', kitap: 'kitap', sise: 'sise', kova: 'kova', diken: 'diken', mum: 'mum', sadak: 'okluk', tup: 'tup', zincir: 'zincir', sandik: 'sandik', kanca: 'kanca',
  giysi: 'giysi', kese: 'bilye', levye: 'levye', sifaci: 'sifaci', murekkep: 'murekkep', testi: 'yag', merdiven: 'merdiven', kandil: 'fener', fener: 'fener', kilit: 'kilit', buyutec: 'buyutec', kelepce: 'kelepce', harita: 'harita', ayna: 'ayna', parsomen: 'kagit', tencere: 'tencere',
  kumanya: 'azik', cuppe: 'pelerin', halat: 'ip', kurek: 'kurek', tomar: 'tomar', buyukitabi: 'buyukitabi', durbun: 'durbun', cadir: 'cadir', cakmak: 'cakmak', mesale: 'mesale', sutulumu: 'matara', ok: 'okluk', mermi: 'bilye',
  kristal: 'kristal', kure: 'kure', degnek: 'degnek', asaodak: 'asa_dal', okseotu: 'otlar', kutsal: 'kolye', paket: 'canta', alet: 'alet', maymuncuk: 'maymuncuk', calgi: 'lavta', ekmek: 'ekmek', yemek: 'yemek', fici: 'fici', sepet: 'sepet', kupa: 'kupa', kapan: 'kapan', ag: 'ag', sirik: 'sirik', koc: 'koc', duduk: 'duduk', kazik: 'kazik', igne: 'igne', zar: 'zar', ufluc: 'ufluc', tufek: 'tufek', tabanca: 'tabanca', eyer: 'eyer',
  ksaglik: 'kitap_kirmizi', kguc: 'kitap_kirmizi', kceviklik: 'kitap_mavi', kzeka: 'buyukitabi', kanlayis: 'buyukitabi', konder: 'buyukitabi', ktarih: 'kitap_kirmizi', kbuyu: 'kitap_mavi', kdoga: 'kitap', kdin: 'kitap_kirmizi',
};
const resim = e => (e && (AD_RES[e.k] || (/^Ring of /.test(e.k) ? 'yuzuk' : '') || IC_RES[e.ic])) || '';
/* Raftaki boyu (sahnenin yüzdesi): kılıç şişeden uzun dursun. Yazılmayan 7 */
const BOY = {};
[[9.5, 'kilic yay uzunyay mizrak teber glaive ucdisli cirit buyukkilic buyukbalta gurz sopa asa_kristal asa_dal supurge mec kurek levye sirik tufek ufluc'], [9, 'balta topuz savascekic civilitopuz doven kazma kisakilic pala buyuksopa deri_zirh zincir_zirh kapitone percinli post zincirgomlek pullu gogusluk yarimplaka halkali lamali plaka pelerin'],
  [8, 'arbalet agirarbalet kalkan_yuvarlak kalkan_uzun cadir merdiven canta lavta tac tomar ekmek diken fici sepet ag kapan koc yemek tabanca'], [6.6, 'hancer elarbalet cekic orak dart kamci fener sandik kova tencere alet eyer kolye cizme kupa kazik peynir'], [5.9, 'iksir iksir_mavi iksir_yesil iksir_mor iksir_altin iksir_gumus asit ates kutsalsu yag sise panzehir sifaci otlar havan kitap kitap_mavi kitap_kirmizi buyukitabi tomar parsomen harita murekkep kagit kristal kure degnek tac eldiven gozluk buyutec durbun ayna giysi'],
  [4.9, 'yuzuk kilit bilye diken mum cakmak can sapan duduk igne zar']].forEach(([b, l]) => l.split(' ').forEach(a => { BOY[a] = b; }));
const boy = r => BOY[r] || 7;

/* ───────── Satıcının mal için sözü: önce malın kendisi, sonra türü ───────── */
const SOZ = {
  'Leather Armor': 'Kervanın öncüleri bunu giyer. Rüzgâr gibi hafiftir.', 'Chain Mail': 'Her halkasını saydım, bir tane bile eksik değil.', Shield: 'Ceviz ağacı, demir göbek. Kurt dişi görmüş, delinmemiş.', 'Plate Armor': 'Bunu giyen kapıdan yan geçer ama eve döner.', 'Padded Armor': 'Terletir. Öldürmez.', 'Hide Armor': 'Kokusu bir haftada geçer. İki hafta diyenler de var.', Breastplate: 'Kalbini korur, kollarını serbest bırakır.', 'Studded Leather Armor': 'Perçinlerini tek tek ben çaktım.', 'Scale Mail': 'Balık gibi pullu, ama yüzemezsin, baştan söyleyeyim.',
  Longsword: 'Çeliği doğudan, sapı buradan. İkisi iyi anlaştı.', Shortsword: 'Dar koridorda uzun kılıçla dövüşene acırım.', Rapier: 'İnce iş görür. Sen de inceysen anlaşırsınız.', Scimitar: 'Bileğin çabuksa bu seni yarı yolda bırakmaz.', Greatsword: 'İki elin boşsa ve sırtın sağlamsa buyur.', Battleaxe: 'Kapı da açar, tartışma da kapatır.', Greataxe: 'Kaldırabilirsen senindir. Parasını verirsen tabii.', Warhammer: 'Zırha kılıç, kabuğa çekiç.', Halberd: 'Adam sana varmadan sen ona varırsın.', Spear: 'Dünyanın en eski silahı. Hâlâ satıyorsa bir bildiği var.', Longbow: 'Kirişi geçen kış yeniledim, sesi hâlâ genç.', Shortbow: 'Yavaş gerersen hiç ses etmez.', 'Light Crossbow': 'Kolu yorulan okçuya hep bunu veririm.', Dagger: 'Küçük diye bakma, en çok bunu sorarlar.', Quarterstaff: 'Yolda baston, darda silah.',
  'Potion of Healing': 'Tadı kötüdür, onu baştan söyleyeyim. İşe yarar.', 'Potion of Healing (greater)': 'Öbürünün ağabeyi. Yarası derin olana.', Antitoxin: 'Bataklıktan geçeceksen bunsuz gitme.', "Healer's Kit": 'Sargısı temiz, iğnesi keskin. Duası senden.', "Alchemist's Fire": 'Cebinde taşıma. Heybenin dibinde de taşıma.', Acid: 'Kapağını açık unutursan masanı da satarım sana.', Oil: 'Kandile de gider, kapı menteşesine de.',
  Rope: 'İpsiz yola çıkan geri dönmez.', Torch: 'Al, bol bol al. Karanlık bedava, ışık değil.', 'Lantern, Hooded': 'Kapağını kapat, kimse yerini bilmez.', Rations: 'Ekmeği bu sabah aldım.', Waterskin: 'Çölden geçen bunu unutmaz.', Bedroll: 'Sırtın sabah bana dua eder.', Arrows: 'Hepsinin tüyü taze.', "Thieves' Tools": 'Ben kilit yaptırana satarım. Gerisini sormam.', "Clothes, Traveler's": 'Dağda gece uzundur. Yanına al.', Map: 'Yollar değişir, dağlar değişmez.', Tent: 'İki kişilik. Üçüncüsü horlamıyorsa o da sığar.', Mirror: 'Köşenin arkasına bakmak için alırlar. Öyle derler.', Crowbar: 'Kapıyı çalmayanlar için.',
  'Ring of Protection': 'Parmağına tak, belki bir kılıç yanından geçer.', 'Bag of Holding': 'İçine düşürdüğünü unutma. Birinin eşeği hâlâ orada.', 'Broom of Flying': 'Süpürmek için alan olmadı daha.', 'Weapon, +1': 'Bunu herkese göstermem.', Spellbook: 'Boş. İçini sen dolduracaksın.', 'Spell Scroll (Level 1)': 'Mührü ben kırmadım, sen de okumadan kırma.',
};
const SOZ_KAT = {
  silah: ['Bunu senin gibi biri için ayırmıştım.', 'Ağzını dün biledim.', 'Eline al, dengesine bak.'], zirh: ['Darbeyi o alır, sen değil.', 'Kayışlarını yeniledim.', 'Üstünde dur, sonra konuşalım.'], macera: ['Küçük iş görür sanırsın, bir gece canını kurtarır.', 'Yolcunun heybesinde bunun yeri hazırdır.', 'Eskiyene kadar kullanırsın.'],
  cephane: ['Fazla alan pişman olmadı.', 'Biter. Hep biter.'], odak: ['Büyüden anlamam ama bu elimi karıncalandırıyor.', 'Bunu tutan bir daha bırakmak istemiyor.'], kitap: ['Sayfaları tam, ben saydım.', 'Yavaş oku. Acele edeni sevmez.'], paket: ['Hepsi içinde. Bir daha dönüp ararsan ben buradayım.', 'Tek tek alsan daha pahalıya gelir.'],
  alet: ['Ustasının elinde altın eder.', 'Takım tamam, eksiği yok.'], yiyecek: ['Taze. Benim yediğimden.', 'Aç karnına pazarlık edilmez.'], binek: ['Huyu iyidir, inadı da var.', 'Yolu bilir, sen uyusan da götürür.'], buyu: ['Bunun hikâyesi uzun. Fiyatı da.', 'Her gün elime geçmez böylesi.', 'Uzun uzun bakma, o da sana bakar.'],
};
const say = s => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
const soz = e => (e ? SOZ[e.k] || (l => l[say(e.k) % l.length])(SOZ_KAT[e.kat] || SOZ_KAT.macera) : '');
const selam = (d, gun) => { const l = turu(d.tur).selam; return l[(say(d.id) + tam(gun)) % l.length]; };
const TAVIR = { hosnut: { ad: 'Hoşnut', carp: .95, zd: -2 }, normal: { ad: 'Her zamanki', carp: 1, zd: 0 }, kirgin: { ad: 'Kırgın', carp: 1.1, zd: 2 } };
const KIZDI = 1.1;                                                    // tutmayan pazarlık: o gün, o satıcıda, o oyuncuya

/* ───────── Fiyat ───────── */
const yuvarla = cp => { const n = Math.max(0, cp); return n >= 100 ? Math.round(n / 10) * 10 : n > 0 ? Math.max(1, Math.round(n)) : 0; };
const etiket = (d, cp, kizdi) => yuvarla(cp * sik(tam(d.yuzde) || 100, 50, 200) / 100 * (TAVIR[d.tavir] || TAVIR.normal).carp * (kizdi ? KIZDI : 1));

/* ───────── Pazarlık (kullanıcının kuralı, 2026-12-31): her satıcıyla oyunun gününde bir zar. ZD'yi geçtiğin her puan indirimi büyütür (tam tutarsa %5,
   1 geçersen %10, sonra her puan 5 daha, en çok %50); doğal 20'de fiyatı oyuncu söyler: %70'e kadar iner (10 altınlık mal 3'e). Tutmazsa ya da doğal 1: o gün onda bir pahalı.
   Aynı yüzde kendi malını satarken eline geçeni büyütür. Oyuncu bu sınıra kadar istediği fiyatı yazar. Hak bir hesapta kullanılır. ───────── */
const ZD = [[0, 'Pazarlık yok'], [10, 'Kolay, 10'], [12, 'Orta, 12'], [15, 'Zor, 15'], [18, 'Çetin, 18']];
const zdHesap = d => (tam(d.zd) > 0 ? sik(tam(d.zd) + (TAVIR[d.tavir] || TAVIR.normal).zd, 2, 30) : 0);
function pazarlik(at, top, zd) {                                      // at: d20'nin kendisi, top: bonuslu toplam → { ok, yuz }
  if (at === 20) return { ok: true, yuz: 70 };
  if (at === 1 || top < zd) return { ok: false, yuz: 0 };
  return { ok: true, yuz: Math.min(50, 5 + 5 * (top - zd)) };
}
/* Hesap: al = aldıklarının etiketi, ver = verdiklerinin değeri (ikisi de cp). net > 0: oyuncu öder. En iyi: indirimin sonuna kadar gidilirse */
function hesap(al, ver, yuz) {
  const net = al - ver, en = Math.ceil(al * (100 - yuz) / 100) - Math.floor(ver * (100 + yuz) / 100);
  return { al, ver, net, en: Math.min(net, en) };
}

/* ───────── Yeni tezgâh ───────── */
function kur(tur, cins, esya) {                                       // esya: katalog (ESYA). Kimlik ve ad çağırandan
  const T = turu(tur), o = {}, koy = (k, x) => { const e = esya[k]; if (e && !o[k]) o[k] = Object.assign({ cp: tam(e.cp), stok: null }, x); };
  const az = k => { const e = esya[k]; return !e ? 1 : e.cp >= 50000 || e.kat === 'buyu' ? 1 : e.cp >= 5000 ? 2 : 4; };
  T.raf.forEach(k => koy(k, { stok: az(k), raf: 1 })); T.liste.forEach(k => koy(k, {})); T.gizli.forEach(k => koy(k, { stok: 1, giz: 1 }));
  return { tur, cins: cins === 'k' ? 'k' : 'e', kisi: '', tavir: 'normal', yuzde: 100, zd: 12, kese: T.kese, esya: o };
}
/* Eski kayıt ya da dosyadan gelen: eksik alanlar dolar, tanınmayan düşer. Mal listesine dokunmaz, yalnızca rafı boşsa ilk on ikiyi rafa çıkarır */
function duzelt(d, esya) {
  const T = turu(d.tur); if (d.cins !== 'e' && d.cins !== 'k') d.cins = 'e'; if (!Object.prototype.hasOwnProperty.call(TAVIR, d.tavir)) d.tavir = 'normal';
  d.kisi = String(d.kisi || '').slice(0, 40); d.yuzde = d.yuzde === undefined ? 100 : sik(tam(d.yuzde), 50, 200); d.zd = d.zd === undefined ? 12 : sik(tam(d.zd), 0, 30); d.kese = d.kese === undefined ? T.kese : d.kese === null ? null : sik(tam(d.kese), 0, 1e9);
  if (!d.zar || typeof d.zar !== 'object' || Array.isArray(d.zar)) d.zar = {};
  const l = Object.keys(d.esya || {}); if (!d.dizili) { d.dizili = 1; if (l.length && !l.some(k => d.esya[k].raf)) l.map((k, i) => [k, T.raf.includes(k) ? 0 : ['silah', 'zirh', 'buyu', 'kitap'].includes((esya[k] || {}).kat) ? 1 : 2, i]).sort((a, b) => a[1] - b[1] || a[2] - b[2]).slice(0, RAF_EN).forEach(([k]) => { d.esya[k].raf = 1; }); }
  return d;
}
const rafDolu = d => Object.values(d.esya).filter(x => x.raf).length >= RAF_EN;
const yuzu = d => turu(d.tur)[d.cins === 'k' ? 'k' : 'e'][1], adi = d => d.kisi || turu(d.tur)[d.cins === 'k' ? 'k' : 'e'][0];

window.PVERI = { RAF_EN, TUR, turu, resim, boy, soz, selam, TAVIR, KIZDI, etiket, ZD, zdHesap, pazarlik, hesap, kur, duzelt, rafDolu, yuzu, adi, sik, tam };
})();

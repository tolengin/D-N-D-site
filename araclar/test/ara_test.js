// "Ne yapmak istiyorsun?" araması: oyuncunun cümlesi doğru zarı buluyor mu.   node araclar/test/ara_test.js
'use strict';
const fs = require('fs'), path = require('path'), KOK = path.join(__dirname, '../..'); require(path.join(KOK, 'karakter/ara.js'));
const s = fs.readFileSync(path.join(KOK, 'index.html'), 'utf8'), al = (a, b, ek = '') => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw Error('bulunamadı: ' + a); return s.slice(i, j) + ek; };
const L = new Function(al('const ABIL =', '\n];', '\n];') + al('const SKILLS =', '\n];', '\n];') + 'const SKILL=Object.fromEntries(SKILLS.map(x=>[x.k,x]));' + al('const KURT_IPUCU', 'const zrBonus') + ';return ZAR_HEPSI.map(zrTanim)')();
let gecti = 0, kaldi = 0; const ok = (ad, v, ek) => { if (v) gecti++; else { kaldi++; console.log('KALDI ', ad, JSON.stringify(ek)); } }, bul = q => YETENEK.ara(q, L).map(z => z.replace('skill:', ''));
// İlk çıkan bu olmalı
const ILK = {
  acrobatics: ['ipte yürümek', 'dengemi korumak', 'takla atıp kaçmak', 'buzda kaymadan yürümek', 'aralarından sıyrılmak'],
  animalHandling: ['kurdu sakinleştirmek', 'atı yatıştırmak', 'köpeği susturmak', 'ata binmek', 'ayıyı sakinleştir'],
  arcana: ['bu rünü okumak', 'büyüyü tanımak', 'portal nasıl çalışıyor', 'laneti anlamaya çalışıyorum'],
  athletics: ['kapıyı kırmak', 'duvara tırmanmak', 'nehri yüzerek geçmek', 'uçurumdan atlamak', 'onu itmek', 'adamı tutup güreşmek', 'tırmanıyorum', 'kapıyı omuzla kırıyorum'],
  deception: ['yalan söylemek', 'muhafızı kandırmak', 'kılık değiştirmek', 'blöf yapmak', 'sahte belge göstermek', 'kendimi soylu diye inandırmak'],
  history: ['bu krallığın tarihini hatırlamak', 'eski savaşı biliyor muyum', 'efsaneyi hatırla', 'bayraktaki arması kimin'],
  insight: ['yalanını anlamak', 'bana yalan mı söylüyor', 'niyetini anlamak', 'ona güvenebilir miyim', 'doğruyu mu söylüyor', 'ne düşünüyor', 'samimi mi', 'yalan söylediğini anlamak'],
  intimidation: ['adamı tehdit etmek', 'onu korkutmak', 'bağırıp sindirmek', 'esiri konuşturmak'],
  investigation: ['ipucu aramak', 'tuzak var mı', 'odayı incelemek', 'bulmacayı çözmek', 'kitapları araştırmak', 'şifreyi çözmek'],
  medicine: ['yarasını sarmak', 'nabzına bakmak', 'kanamayı durdurmak', 'hastalığını teşhis etmek', 'onu tedavi etmek'],
  nature: ['bu bitki zehirli mi', 'mantar yenir mi', 'havayı tahmin etmek', 'bu çiçek ne'],
  perception: ['etrafa bakmak', 'kapıyı dinlemek', 'nöbet tutmak', 'bir ses duyuyor muyum', 'pusuyu fark etmek', 'bizi izleyen var mı', 'etrafı gözetlemek'],
  performance: ['şarkı söylemek', 'hikâye anlatmak', 'dans etmek', 'lavta çalmak', 'halkı eğlendirmek'],
  persuasion: ['fiyatı düşürmek', 'pazarlık yapmak', 'onu ikna etmek', 'yardım istemek için rica', 'özür dilemek', 'indirim istemek', 'barış yapmak'],
  religion: ['kutsal sembolü tanımak', 'hangi tanrı', 'ayini bilmek', 'tapınak hakkında bilgi'],
  sleightHand: ['kilidi açmak', 'cebinden anahtarı almak', 'kesesini çalmak', 'anahtarı aşırmak', 'maymuncukla açmak', 'avucuma saklamak'],
  stealth: ['gizlice geçmek', 'saklanmak', 'sessizce yürümek', 'görünmeden sızmak', 'gölgede gizleniyorum', 'pusu kurmak'],
  survival: ['iz sürmek', 'izini takip etmek', 'kamp kurmak', 'ormanda yönümü bulmak', 'avlanmak', 'yiyecek bulmak'],
  'ability:str': ['kayayı kaldırmak', 'demiri bükmek', 'strength', 'str'], 'ability:con': ['nefesimi tutmak', 'ateşe dayanmak', 'dayanıklılık'], 'ability:dex': ['dex', 'çeviklik'],
  'save:dex': ['dex kurtarma', 'çeviklik kurtarması', 'dexterity save'], 'save:wis': ['wisdom saving throw', 'bilgelik kurtarma'],
};
for (const [z, l] of Object.entries(ILK)) for (const q of l) { const r = bul(q); ok(`"${q}" → ${z}`, r[0] === z, r); }
// Sonradan, sözlüğe bakmadan yazılmış cümleler: doğrusu çıkanların arasında olmalı
const LISTE = {
  acrobatics: ['merdivenden kayarak inmek', 'dar köprüden geçmek', 'uçurumun kenarında dengede durmak', 'oklardan kaçmak', 'asma köprüyü geçmek', 'atın üstünden takla atmak', 'kütüğün üstünde yürümek'],
  athletics: ['çatıdan çatıya atlamak', 'zincirleri koparmak', 'ağaca tırmanmak', 'halatla inmek', 'nehirden karşıya geçmek', 'masanın üstünden zıplayıp inmek', 'duvardan aşağı inmek', 'kapıyı tekmelemek', 'düşmanı yere yatırmak', 'akıntıya karşı yüzmek', 'kalenin duvarını tırmanmak', 'sandalyeyi kapıya vurup kırmak', 'boğulan çocuğu yüzerek kurtarmak', 'ipe tutunmak'],
  stealth: ['kayanın arkasına saklanmak', 'arkasından yaklaşmak', 'nöbetçinin yanından geçmek', 'içeri sızmak', 'uyuyan ejderhanın yanından geçmek', 'parmak ucunda yürümek', 'kalabalığa karışmak', 'ağacın arkasına gizlenmek', 'fark edilmeden çıkmak', 'ses çıkarmadan ilerlemek'],
  persuasion: ['tüccarla pazarlık', 'kralı ikna etmek', 'gardiyanı ayartmak', 'gardiyana rüşvet vermek', 'prensesten yardım istemek', 'hancıdan bedava oda istemek', 'iki tarafı barıştırmak'],
  perception: ['kapının arkasında ne var duymak', 'kaç kişi olduklarını saymak', 'uzaktaki ışığı görmek', 'kokuyu almak', 'suikastçıyı fark etmek', 'kapıya kulak vermek', 'karanlıkta bir şey görüyor muyum', 'arkamızdan gelen var mı', 'çalılardan gelen sesi dinlemek', 'kulenin tepesinde kim var görmek'],
  survival: ['ayak izlerini takip etmek', 'ateş yakmak', 'yolumuzu bulmak', 'barınak yapmak', 'geyik avlamak', 'ayak izine bakmak', 'balık tutmak', 'kuzeyi bulmak', 'temiz su bulmak'],
  investigation: ['gizli kapı aramak', 'gizli geçit bulmak', 'cesedi incelemek', 'çekmeceleri karıştırmak', 'kapıdaki sembolü çözmek', 'bu kitabı okuyup bilgi bulmak', 'heykeli incelemek', 'duvarda gizli düğme aramak', 'zeminde tuzak aramak', 'bilmeceyi çözmek', 'mektuptaki şifreyi kırmak', 'cinayeti çözmek', 'rafları aramak'],
  animalHandling: ['atımı sakinleştirmek', 'kurt sürüsünü uzaklaştırmak', 'eğere tutunmak', 'ahırdaki atı ürkütmeden çıkarmak', 'aç köpeğe et vermek'],
  intimidation: ['atı ürkütmek', 'askerleri korkutup kaçırmak', 'kılıcımı gösterip gözünü korkutmak', 'zorla konuşturmak', 'onu ölümle tehdit etmek', 'masaya yumruk vurup bağırmak', 'haydutları korkutmak', 'kılıcımı boynuna dayamak', 'sert sert bakmak'],
  deception: ['kendimi rahip gibi göstermek', 'rol yapmak', 'dikkatini dağıtmak', 'kendimi tüccar olarak tanıtmak', 'kralın elçisiyim demek', 'yanlış yol göstermek', 'sahte isim vermek', 'hasta numarası yapmak', 'masum gibi davranmak'],
  insight: ['korkuyor mu anlamak', 'bir şey saklıyor mu', 'yüzüne bakıp yalan mı diye anlamak', 'yaşlı adamın hikayesine inanmalı mıyım', 'niye gergin', 'gerçeği söylüyor mu'],
  sleightHand: ['masanın altından bıçağı almak', 'yüzüğü cebime atmak', 'kart hilesi yapmak', 'sandığı açmak', 'tuzağı bozmak', 'çantasından mektubu çalmak', 'kelepçeden kurtulmak', 'zehri kadehe koymak', 'düğümü çözmek', 'anahtarı gizlice almak', 'cebini yoklamak'],
  medicine: ['kırık kemiği düzeltmek', 'arkadaşımı ayağa kaldırmak', 'ölmüş mü diye bakmak', 'zehri tanımak', 'sarhoşu ayıltmak', 'kanı durdurmak', 'zehirlenmiş mi bakmak', 'ateşini düşürmek', 'nasıl öldüğünü anlamak', 'yanığa merhem sürmek'],
  arcana: ['büyülü mü bu kılıç', 'asadaki büyüyü çözmek', 'büyülü çemberi anlamak', 'bu iksir ne işe yarıyor', 'parşömeni okumak', 'taşlardaki sihri hissetmek'],
  nature: ['bu hangi canavar', 'fırtına çıkacak mı', 'gökyüzüne bakıp havayı anlamak', 'bu ağaç ne ağacı', 'bu mantarı tanımak', 'yağmur yağacak mı'],
  performance: ['bardakilere şarkı söylemek', 'handa müzik yapmak', 'askerlere moral vermek', 'fıkra anlatmak', 'kemençe çalmak', 'şiir okumak'],
  religion: ['dua etmek', 'tapınaktaki heykel kimin', 'lanetli mezarı kutsamak', 'hayaleti huzura kavuşturmak', 'bu dua ne anlama geliyor'],
  history: ['mezar taşını okumak', 'bu adam kim tanıyor muyum', 'bu şehir hakkında ne biliyorum', 'bu yazı hangi dilde', 'bu savaşı kim kazanmış', 'bu sikke hangi krallıktan'],
  'ability:str': ['arkadaşımı sırtımda taşımak', 'taşı kaldırmak'],
  'ability:con': ['uyanık kalmak', 'içki yarışı', 'zehre direnmek', 'nefesimi tutup beklemek', 'üç gün uyumadan yürümek'],
};
for (const [z, l] of Object.entries(LISTE)) for (const q of l) { const r = bul(q); ok(`"${q}" listede ${z}`, r.includes(z), r); }
ok('"onu kurtarmak" kurtarma zarı sayılmaz', !bul('çocuğu kurtarmak').some(z => z.startsWith('save:')));
// Yarım yazarken ve klavye hatasıyla (çift harf, Türkçe karaktersiz)
for (const [q, z] of [['ath', 'athletics'], ['stea', 'stealth'], ['kapıyı kı', 'athletics'], ['yallan söylemek', 'deception'], ['gizllice geçmek', 'stealth'], ['kapiyi kirmak', 'athletics'], ['YALANINI ANLAMAK', 'insight'], ['İZ SÜRMEK', 'survival'], ['algı', 'perception']]) { const r = bul(q); ok(`"${q}" → ${z}`, r[0] === z, r); }
// Her yetenek İngilizce ve Türkçe adıyla ilk sırada
for (const t of L) if (t.tur !== 'save') for (const a of [t.en, t.tr]) { const r = YETENEK.ara(a, L); ok(`ad: ${a}`, r[0] === t.z, r); }
for (const q of ['', ' ', 'x', '...', 'merhaba nasılsın', '<img src=x>']) ok(`boş dönmeli: "${q}"`, bul(q).length === 0, bul(q));
ok('en çok üç', L.every(t => YETENEK.ara(t.hint, L).length <= 3)); ok('cümle ekrana işlenmeden yazılır', !YETENEK.html({ q: '"><img src=x onerror=1>', hepsi: L.map(t => ({ ...t, b: '+1', p: 0 })) }).includes('<img'));
ok('karışan çifte tek ayrım', YETENEK.notlar(['skill:deception', 'skill:insight']).length === 1);
console.log(`${gecti} geçti, ${kaldi} kaldı`); process.exit(kaldi ? 1 : 0);

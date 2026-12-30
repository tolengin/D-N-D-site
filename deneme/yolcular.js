/* KERVANSARAY — DENEME MASASININ YOLCULARI (2026-12-31). Hepsi uydurma. Biçim index.html'deki blankChar() ile aynı; eksik alanı
   normalize() tamamlar. İlk dördü baştan masada oturur, öbürleri "Yeni yolcu gelsin" ile gelir. */
(() => {
const satir = (id, m, g = '', i = 'i-pencil', t = 'sen') => ({ id, i, m, t, ts: Date.now(), g });   // g: '' kilitli, 'dm' DM okur, 'masa' herkes okur
window.DENEME_YOLCU = [
  { ad: 'Tibo', soz: ['Kapının arkasını dinlemek istiyorum, öbürlerine söyleme.', 'Bu adama güvenmedim. Yeminli miymiş?'], c: {
    name: 'Borin', species: 'Dwarf', cls: 'Paladin', background: 'Soldier', level: 3, xp: 900, look: 'm', portrait: 'masa/karakter/paladin-2.webp', alignment: 'Lawful Good',
    abilities: { str: 16, dex: 10, con: 14, int: 8, wis: 12, cha: 16 }, saves: { wis: 1, cha: 1 }, skills: { athletics: 1, intimidation: 1, persuasion: 1, insight: 1 },
    ac: 18, shield: true, armorType: 'Chain Mail', speed: 30, hp: { cur: 19, max: 31, temp: 0 }, hitDie: 'd10', hdUsed: 1, spellAbility: 'cha', slots: [{ t: 3, u: 1 }],
    profs: { light: true, medium: true, heavy: true, shields: true, languages: 'Common, Dwarvish, Giant' },
    personality: 'Az konuşurum, çok dinlerim. Söz verdiysem tutarım.', ideals: 'Sözüm mührümdür.', bonds: 'Ocağımı yakan ejderi arıyorum.', flaws: 'Bir cücenin yalan söyleyeceğine inanmam.',
    backstory: 'Dağın altındaki ocağımız söndüğünde tek ben dışarıdaydım. Döndüğümde kapı erimişti. O günden beri çekicimi iki kişilik taşırım: biri benim için, biri kardeşim için.\n\nYeminimi hanın eşiğinde ettim. Şahidim kar ile rüzgârdı.',
    spells: [{ lvl: 1, name: 'Bless', prep: true, c: true }, { lvl: 1, name: 'Cure Wounds', prep: true }, { lvl: 1, name: 'Divine Smite', prep: true }],
    attacks: [{ name: 'Warhammer', ab: 'str', prof: true, dmg: '1d8 bludgeoning', el: 'sag' }, { name: 'Javelin', ab: 'str', prof: true, dmg: '1d6 piercing' }],
    items: [{ qty: 1, name: 'Warhammer' }, { qty: 1, name: 'Chain Mail', eq: true }, { qty: 1, name: 'Shield', eq: true }, { qty: 5, name: 'Javelin' }, { qty: 2, name: 'Potion of Healing' }, { qty: 1, name: 'Rope' }, { qty: 4, name: 'Rations' }], coins: { gp: 34, sp: 5 },
    defter: { v: '', g: [{ n: 1, y: 'Kervansaray', c: 'han', z: 4, k: 0, l: [satir('ta1', "Kervansaray'a vardım. Kapı ağır, içerisi sıcak.", 'masa', 'i-kapi', ''), satir('ta2', 'Hancı yüzüme bakmadan yer gösterdi. Bir şey biliyor.', 'dm')] }, { n: 3, y: 'Sarnıç', c: 'zindan', z: 7, k: 1, l: [satir('ta3', 'Kapıdaki muhafız bana selam vermedi. Eski ordudan tanıyor olmalı.', 'dm'), satir('ta4', 'Kuzgun’a güvenmiyorum ama bunu ona söylemedim.')] }] } } },
  { ad: 'Elif', soz: ['Kitaplıktaki ciltlerden birini gizlice alabilir miyim?', 'Bu işaretleri bir yerde gördüm, Arcana atayım mı?'], c: {
    name: 'Elvan', species: 'Elf', cls: 'Wizard', background: 'Sage', level: 3, xp: 1450, look: 'f', portrait: 'masa/karakter/buyucu-2.webp', alignment: 'Neutral Good',
    abilities: { str: 8, dex: 14, con: 14, int: 17, wis: 12, cha: 10 }, saves: { int: 1, wis: 1 }, skills: { arcana: 1, history: 1, investigation: 1, perception: 1 },
    ac: 12, speed: 30, hp: { cur: 20, max: 20, temp: 4 }, hitDie: 'd6', spellAbility: 'int', slots: [{ t: 4, u: 1 }, { t: 2, u: 0 }], profs: { languages: 'Common, Elvish, Draconic' },
    personality: 'Her taşın altına bakmadan geçemem.', ideals: 'Bilgi saklanırsa çürür.', bonds: 'Hocamın kayıp kitabını bulacağıma söz verdim.', flaws: 'Bir sır duyunca tehlikeyi unuturum.',
    backstory: 'Kütüphanenin en üst katında büyüdüm. Hocam bir sabah masasını toplamadan gitti; açık kalan sayfada bu hanın adı yazıyordu.',
    spells: [{ lvl: 0, name: 'Fire Bolt' }, { lvl: 0, name: 'Mage Hand' }, { lvl: 0, name: 'Light' }, { lvl: 1, name: 'Mage Armor', prep: true }, { lvl: 1, name: 'Magic Missile', prep: true }, { lvl: 1, name: 'Shield', prep: true }, { lvl: 2, name: 'Misty Step', prep: true }],
    attacks: [{ name: 'Quarterstaff', ab: 'str', prof: true, dmg: '1d6 bludgeoning', el: 'sag' }, { name: 'Dagger', ab: 'dex', prof: true, dmg: '1d4 piercing' }],
    items: [{ qty: 1, name: 'Quarterstaff' }, { qty: 1, name: 'Dagger' }, { qty: 1, name: 'Ink' }, { qty: 8, name: 'Parchment' }, { qty: 1, name: 'Potion of Healing' }], coins: { gp: 12, sp: 8 },
    defter: { v: 'dm', g: [{ n: 3, y: 'Sarnıç', c: 'harita', z: 5, k: 0, l: [satir('eb1', 'Duvardaki yazı ejderce: "Üçüncü kapı yalan söyler."', 'masa'), satir('eb2', 'Hocamın mührünü gördüm. Kimseye söylemedim.', 'dm')] }] } } },
  { ad: 'Can', soz: ['Tezgâhtaki keseyi almaya çalışıyorum. Kimse görmesin.', 'Arkadan dolanabilir miyim?'], c: {
    name: 'Kuzgun', species: 'Human', cls: 'Rogue', background: 'Criminal', level: 3, xp: 900, look: 'm', alignment: 'Chaotic Neutral',
    abilities: { str: 8, dex: 17, con: 14, int: 12, wis: 13, cha: 14 }, saves: { dex: 1, int: 1 }, skills: { stealth: 2, perception: 1, sleightHand: 2, deception: 1, investigation: 1 },
    ac: 14, armorType: 'Leather Armor', speed: 30, hp: { cur: 9, max: 24, temp: 0 }, hitDie: 'd8', conds: ['poisoned'], exh: 1, profs: { light: true, languages: "Common, Goblin, Thieves' Cant" },
    personality: 'Gülerim ama kapıya yakın otururum.', bonds: 'Kız kardeşim hâlâ loncanın elinde.', flaws: 'Parlak bir şey görünce elim kaşınır.',
    attacks: [{ name: 'Shortsword', ab: 'dex', prof: true, dmg: '1d6 piercing', el: 'sag' }, { name: 'Shortbow', ab: 'dex', prof: true, dmg: '1d6 piercing' }],
    items: [{ qty: 1, name: 'Shortsword' }, { qty: 1, name: 'Shortbow' }, { qty: 20, name: 'Arrows' }, { qty: 1, name: 'Leather Armor', eq: true }, { qty: 1, name: "Thieves' Tools" }], coins: { gp: 87 },
    notes: 'Kilitli not: DM bunu GÖRMEMELİ.', defter: { v: '', g: [{ n: 3, y: 'Sarnıç', c: 'yuz', z: 9, k: 1, l: [satir('ca1', 'Kilitli satır: DM bunu GÖRMEMELİ. Keseyi ben aldım.')] }] } } },
  { ad: 'Nisa', soz: ['Adamla ben konuşayım, soyadımı tanır.', 'Bu armayı tanıyor muyum?'], c: {
    name: 'Sera', species: 'Human', cls: 'Fighter', background: 'Noble', level: 3, xp: 2700, look: 'f', portrait: 'masa/karakter/paladin-1.webp', alignment: 'Lawful Neutral',
    abilities: { str: 17, dex: 13, con: 14, int: 10, wis: 12, cha: 13 }, saves: { str: 1, con: 1 }, skills: { athletics: 1, perception: 1, insight: 1, persuasion: 1 },
    ac: 18, shield: true, armorType: 'Chain Mail', speed: 30, hp: { cur: 28, max: 28, temp: 0 }, hitDie: 'd10', insp: true, profs: { light: true, medium: true, heavy: true, shields: true, languages: 'Common, Orc' },
    personality: 'Önce selam veririm, sonra kılıcıma bakarım.', ideals: 'Adalet, soydan önce gelir.', bonds: 'Babamın borcunu ben ödeyeceğim.', flaws: 'Emir almayı bilmem.',
    attacks: [{ name: 'Longsword', ab: 'str', prof: true, dmg: '1d8 slashing', el: 'sag' }, { name: 'Handaxe', ab: 'str', prof: true, dmg: '1d6 slashing' }],
    items: [{ qty: 1, name: 'Longsword' }, { qty: 2, name: 'Handaxe' }, { qty: 1, name: 'Chain Mail', eq: true }, { qty: 1, name: 'Shield', eq: true }, { qty: 1, name: 'Potion of Healing' }], coins: { gp: 51 } } },
  { ad: 'Mert', soz: ['Dua etmek için sessiz bir köşe var mı?'], c: { name: 'Taşkın', species: 'Goliath', cls: 'Cleric', background: 'Acolyte', level: 3, xp: 900, look: 'm', abilities: { str: 14, dex: 10, con: 15, int: 10, wis: 17, cha: 12 }, saves: { wis: 1, cha: 1 }, skills: { religion: 1, medicine: 1, insight: 1 }, ac: 16, hp: { cur: 24, max: 24, temp: 0 }, spellAbility: 'wis', slots: [{ t: 4, u: 2 }, { t: 2, u: 1 }], spells: [{ lvl: 1, name: 'Healing Word', prep: true }], attacks: [{ name: 'Mace', ab: 'str', prof: true, dmg: '1d6 bludgeoning', el: 'sag' }], items: [{ qty: 1, name: 'Mace' }], personality: 'Sesim kalın, elim yumuşaktır.', coins: { gp: 20 } } },
  { ad: 'Zeynep', soz: ['Kurt izi mi bu?'], c: { name: 'Gül Şirin Elvanoğlu', species: 'Halfling', cls: 'Ranger', background: 'Guide', level: 3, xp: 900, look: 'f', abilities: { str: 10, dex: 17, con: 13, int: 11, wis: 15, cha: 9 }, saves: { str: 1, dex: 1 }, skills: { survival: 1, nature: 1, stealth: 1, perception: 1 }, ac: 15, hp: { cur: 0, max: 25, temp: 0 }, ds: { s: 1, f: 1 }, attacks: [{ name: 'Longbow', ab: 'dex', prof: true, dmg: '1d8 piercing' }], items: [{ qty: 1, name: 'Longbow' }], coins: { gp: 9 } } },
  { ad: 'Kerem', soz: ['Bir türkü söylesem kapıyı açarlar mı?'], c: { name: 'Ozan Yusuf', species: 'Human', cls: 'Bard', background: 'Entertainer', level: 3, xp: 900, look: 'm', abilities: { str: 9, dex: 15, con: 12, int: 12, wis: 10, cha: 17 }, saves: { dex: 1, cha: 1 }, skills: { performance: 2, persuasion: 2, deception: 1 }, ac: 13, hp: { cur: 21, max: 21, temp: 0 }, spellAbility: 'cha', slots: [{ t: 4, u: 0 }, { t: 2, u: 0 }], attacks: [{ name: 'Rapier', ab: 'dex', prof: true, dmg: '1d8 piercing', el: 'sag' }], items: [{ qty: 1, name: 'Rapier' }], coins: { gp: 44 } } },
  { ad: 'Defne', c: { name: '', species: '', cls: '', level: 1 } },   // hiçbir şey doldurmamış oyuncu: boş kâğıt nasıl görünüyor?
];
})();

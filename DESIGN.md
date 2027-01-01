---
name: Kervansaray
description: D&D 2024 için Türkçe açıklamalı karakter defteri ve elle boyanmış bir tavernada oynanan çevrim içi masa; arayüzü koyu bir kurşun ızgarasına oturtulmuş vitray camlardır.
colors:
  lead: "#0a080d"
  night: "#100d14"
  lead-bar: "#17141c"
  smoke-pane: "#1c1823"
  smoke-pane-raised: "#251f2e"
  well: "#0f0c13"
  hairline: "#352e40"
  opal: "#f4ede0"
  lilac-mist: "#b4abbf"
  lit-ink: "#0b0910"
  on-cobalt: "#08101f"
  on-amber: "#1f1402"
  glass-cobalt: "#4b7bec"
  glass-amber: "#f2b33d"
  glass-violet: "#9a6ae3"
  glass-teal: "#25b4c6"
  glass-rose: "#e46aa4"
  glass-copper: "#e07d43"
  glass-citrine: "#e2d35a"
  glass-ice: "#9cc3ea"
  glass-nacre: "#ddd5ea"
  glass-garnet: "#c8465f"
  state-good: "#3fc38a"
  state-bad: "#f06070"
  on-good: "#03170d"
  on-bad: "#26050a"
typography:
  display:
    fontFamily: "Eczar, Georgia, 'Times New Roman', serif"
    fontSize: "clamp(28px, 3.4vw, 44px)"
    fontWeight: 600
    lineHeight: 1.1
  numeral:
    fontFamily: "Eczar, Georgia, 'Times New Roman', serif"
    fontSize: "46px"
    fontWeight: 700
    lineHeight: 1
    fontFeature: "lnum"
  headline:
    fontFamily: "Eczar, Georgia, 'Times New Roman', serif"
    fontSize: "21px"
    fontWeight: 600
    lineHeight: 1.15
  title:
    fontFamily: "Figtree, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "14px"
    fontWeight: 700
    lineHeight: 1.2
  body:
    fontFamily: "Figtree, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: "Figtree, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1.2
  abbr:
    fontFamily: "Figtree, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "13px"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "0.14em"
rounded:
  square: "0px"
spacing:
  lead: "3px"
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  pane-y: "20px"
  pane-x: "22px"
components:
  button:
    backgroundColor: "{colors.smoke-pane-raised}"
    textColor: "{colors.opal}"
    rounded: "{rounded.square}"
    padding: "0 20px"
    height: "40px"
  button-sm:
    rounded: "{rounded.square}"
    padding: "0 14px"
    height: "32px"
  button-lg:
    rounded: "{rounded.square}"
    padding: "0 26px"
    height: "48px"
  button-accent:
    backgroundColor: "{colors.glass-cobalt}"
    textColor: "{colors.on-cobalt}"
    rounded: "{rounded.square}"
    padding: "0 20px"
    height: "40px"
  button-bad:
    textColor: "{colors.state-bad}"
    rounded: "{rounded.square}"
    height: "40px"
  button-bad-hover:
    backgroundColor: "{colors.state-bad}"
    textColor: "{colors.on-bad}"
  button-good:
    textColor: "{colors.state-good}"
    rounded: "{rounded.square}"
    height: "40px"
  button-good-hover:
    backgroundColor: "{colors.state-good}"
    textColor: "{colors.on-good}"
  icon-button:
    backgroundColor: "{colors.smoke-pane-raised}"
    textColor: "{colors.lilac-mist}"
    rounded: "{rounded.square}"
    size: "32px"
  roll-number:
    backgroundColor: "{colors.well}"
    textColor: "{colors.opal}"
    rounded: "{rounded.square}"
    padding: "5px 8px"
  roll-number-hover:
    backgroundColor: "{colors.glass-cobalt}"
    textColor: "{colors.on-cobalt}"
  dice-button:
    backgroundColor: "{colors.glass-amber}"
    textColor: "{colors.on-amber}"
    rounded: "{rounded.square}"
    padding: "0 26px 0 24px"
    height: "52px"
  pane:
    backgroundColor: "{colors.smoke-pane}"
    textColor: "{colors.opal}"
    rounded: "{rounded.square}"
    padding: "20px 22px"
  input:
    backgroundColor: "{colors.well}"
    textColor: "{colors.opal}"
    rounded: "{rounded.square}"
    padding: "8px 10px"
  chip:
    backgroundColor: "{colors.well}"
    textColor: "{colors.opal}"
    rounded: "{rounded.square}"
    padding: "5px 11px"
  chip-active:
    backgroundColor: "{colors.state-bad}"
    textColor: "{colors.on-bad}"
  tab:
    textColor: "{colors.lilac-mist}"
    typography: "{typography.title}"
    padding: "11px 22px"
  turn-lancet:
    backgroundColor: "{colors.smoke-pane}"
    textColor: "{colors.opal}"
    width: "66px"
    height: "102px"
  turn-lancet-lit:
    backgroundColor: "{colors.glass-cobalt}"
    textColor: "{colors.lit-ink}"
    height: "114px"
  guide-line:
    backgroundColor: "{colors.lead-bar}"
    textColor: "{colors.opal}"
    padding: "10px 18px"
  my-pane-ability:
    backgroundColor: "{colors.smoke-pane}"
    textColor: "{colors.opal}"
    width: "72px"
    padding: "8px 2px"
---

# Design System: Kervansaray

## Overview

**Creative North Star: "Arkadan Işık Alan Cam"**

Kervansaray'ın ekranı koyu bir kurşun ızgarasıdır; arayüzün her parçası bu ızgaraya oturtulmuş bir camdır. Cam, figürsüz ve geometriktir (revzen pencereleri gibi), süslü çerçevesi yoktur. Bir cam yalnızca başına bir şey gelince arkadan ışık alır: sıran gelince senin penceren, zar inince o zarı atanın satırı, üstüne gelince zar atan sayı. Işık bir hale değildir; camın kendi renginin açılmasıdır. Yeni bir parça tasarlanırken sorulan soru şudur: "Bu, kurşuna oturmuş bir cam mı ve ne zaman ışık alıyor?"

Tavernanın kendisi (3D, elle boyanmış, mürekkep çizgili) olduğu gibi kalır; vitray onun önünde duran arayüzdür. Masa ana yerdir: sahne ekranın tamamını kaplar, camlar kenarlara yaslanır. Oyuncunun oyun sırasında gereken her şey alttaki **kendi camında** durur (Oyna yüzü); kağıt kurulum ve ayrıntı içindir (Kur yüzü) ve masanın üstüne gelir.

Her oyuncunun masada kendi **koltuk camı** vardır (kobalt, kehribar, mor, turkuaz, gül, bakır, limon, buz; DM sedef, düşmanlar lal). Bir kişi her yerde aynı renktedir: isimliği, son atışlardaki satırı, sıra penceresi, zarları. Senin camının rengi bütün sitenin vurgusu olur. Yoğunluk orta-yüksektir; D&D kağıdı çok sayı taşır ve bu gizlenmez, ama her camda tek bir dev sayı öne çıkar ve her terim yeni başlayana kendini sade Türkçeyle açıklar.

Dört element teması (Ateş, Su, Toprak, Hava), metal arma çerçeveler, hap düğmeler, parşömen karakter kartı ve kara tahta 2026-10-21'de kalktı. **Açık karar:** ileride hikâye temaları (Ortaçağ, Cyberpunk…) gelince yalnızca cam renkleri değişir, kurşun ızgara kalır; bu yüzden kod renkleri yalnızca değişkenlerden okur.

**Key Characteristics:**
- Tek kalınlıkta kurşun çizgi (3px) her camı ayırır; çerçeve, arma, metal yok.
- Camlar köşesizdir; kemer kullanılmaz.
- Her oyuncu tek bir cam rengine sahiptir ve o renk her yerde onu gösterir.
- Işık dolgudur, hale değil: olay olunca cam kendi renginin açık tonuyla dolar.
- Başlık ve büyük sayılar Eczar, arayüz Figtree; terimler İngilizce önde, Türkçe yanında.
- Kâğıt üstünde yazı tipi yazanı anlatır: kâtibin eli Fondamento (DM'in bildirisi, `karakter/bildiri.css`), oyuncunun kendi eli Caveat. İkisi arayüzde kullanılmaz. Kâğıtta gruplar arası boşluk (2em) grup içindekinin en az iki katıdır.
- Sonuç zar yere inmeden hiçbir yerde görünmez.

## Colors

**Geçerli takım (2027-01-01): koyu orman, buz gümüşü, mum ışığı.** Eski mor-siyah takım, 3px siyah çerçeve ve "senin camının rengi sitenin vurgusu olur" kuralı kalktı. `:root` değerleri: zemin `--bg` / `--bar` `#0b120e`, kart `--surface` `#111b15`, kabarık `--surface-2` `#1b2720`, alan `--field` `#070d09`, çizgi `--line` `#33413a`, yazı `--text` `#e9edf1`, ikincil `--muted` `#b9b1a4`, üstüne gelince `--orman` `#14301f`, seçili ve ana düğme `--accent` `#e9bd7c` (üstünde `#1b1206`). Düğme ve kart çerçevesizdir, dolguyla ayrılır. Aşağıda kobalt vurgu ya da kalın kurşun çizgi diyen cümleler bu takımla çelişirse bu geçerlidir. Ölçen deneme: `karakter_site_test.ps1 dil`.

Üç değerli bir cam paleti: neredeyse siyah, mora çalan kurşun; koyu duman rengi cam; sıcak sedef yazı. Renk yalnızca koltuk camlarından ve üç durum renginden gelir. Değerler `index.html`'deki `:root` değişkenlerindedir (`--lead`, `--surface`, `--text`, `--g-…`).

### Primary
- **Senin Camın** (`--accent`): sabit bir renk değildir; masadaki koltuğunun camıdır (masaya bağlı değilken Kobalt). Seçili sekme, odak çizgisi, açık aç/kapa düğmesi, zar atan sayının dolgusu, kendi isimliğin ve alttaki "ben" camı bu rengi alır. Üstüne yazı gelecekse koyu Cam Mürekkebi ile.
- **Kobalt Cam / Cobalt Glass** (glass-cobalt): varsayılan vurgu ve ilk oyuncunun koltuğu.

### Secondary
- **Koltuk camları**, koltuk sırasıyla dağıtılır (DM önce, sonra oyuncular; herkesin ekranında aynı sıra): **Kehribar** (glass-amber), **Mor** (glass-violet), **Turkuaz** (glass-teal), **Gül** (glass-rose), **Bakır** (glass-copper), **Limon** (glass-citrine), **Buz** (glass-ice). **Sedef / Nacre** (glass-nacre) her zaman DM'in ve DM'in yönettiği **dost NPC'lerin** (2026-11-25; `--g-dost`), **Lal / Garnet** (glass-garnet) her zaman düşmanların.
- **Kehribar** ayrıca "Zar at" düğmesinin (`--accent-2`) ve ilhamın (`--star`) rengidir.

### Tertiary
- **Durum renkleri**, anlamı her yerde aynı: **Şifa Yeşili** (state-good): bağlı, can dolu, doğal 20, iyileşme. **Yara Kırmızısı** (state-bad): durumlar (conditions), can azaldı, doğal 1, silme, ayrılma, bekleyen hasar. **Bekleme kehribarı** (`--warn`, glass-amber ile aynı değer): bağlanıyor, can yarıda. Dolu zemin üstünde yazı koyu olur (on-good, on-bad).

### Neutral
- **Kurşun / Lead** (lead): camların arasındaki çizgi ve ızgaraların zemini. Taverna yüklenemezse sayfa zemininde sekiz köşeli yıldızlı soluk bir kurşun deseni.
- **Gece** (night): sayfanın zemini.
- **Kurşun Çubuk** (lead-bar): üst çubuk, kağıdın şeridi, panel başlıkları, rehber satırı, tepsi.
- **Duman Camı** (smoke-pane) ve **Açık Duman Camı** (smoke-pane-raised): camların ve iç kutuların, düğmelerin zemini.
- **Kuyu** (well): yazı alanları ve zar atan sayıların koyu oyuğu.
- **İnce Çizgi** (hairline): alan, düğme ve başlık altı çizgileri (1px). Kurşun değildir; bir camın içindeki ayrımı gösterir.
- **Sedef Yazı / Opal** (opal): ana yazı. **Leylak Sisi / Lilac Mist** (lilac-mist): ikincil yazı, Türkçe karşılıklar, etiketler.
- **Cam Mürekkebi** (lit-ink): ışık almış (koltuk rengiyle dolmuş) camın üstündeki koyu yazı.

### Named Rules
**The Three Values Rule.** Bir camda üç değer vardır: kurşun, cam, sedef yazı. Dördüncü değer yalnızca ışıktır (camın kendi renginin açılması). Gradyan, doku ya da süs tonu eklenmez.

**The Seat Glass Rule.** Bir kişinin rengi zarında ve konuşma balonunda görünür. (2027-01-01: handaki ad, savaş sırası ve savaş kartı artık renk taşımaz; kişiyi resmi ve adı tanıtır.) Koltuk camları arasında kırmızı ve yeşil yoktur, çünkü onlar durum anlatır.

**The Meaning Is Fixed Rule.** Yeşil, kırmızı ve kehribar yalnızca durum anlatır (iyi / tehlike / bekliyor). Süs için kullanılmaz; koltuk camı da durum anlatmak için kullanılmaz.

**The Variables Only Rule.** Yeni kod sabit renk yazmaz; `--lead`, `--surface`, `--line`, `--text`, `--muted`, `--accent`, `--g-…`, `--good`, `--bad`, `--warn` kullanır. Hikâye temaları geldiğinde yalnızca bu değerler değişecek.

## Typography

**Display Font:** Eczar (Georgia, Times New Roman yedekleriyle)
**Body Font:** Figtree (system-ui yedeğiyle)

**Character:** Eczar sıcak, keskin uçlu bir kitap harfidir; karakter adı, cam başlıkları ve büyük sayılar onunla yazılır. Figtree sade ve yuvarlak hatlı bir grotesk; bütün arayüz, etiket ve açıklamalar onunla. Hiyerarşiyi çerçeve değil yazı taşır. İkisi de sitenin kendi klasöründe (`yazitipleri/`, OFL; 2026-11-10'dan beri Google Fonts'tan çekilmez).

### Hierarchy
- **Display** (Eczar 600, clamp(28px, 3.4vw, 44px), 1.1): kağıttaki karakter adı (çerçevesiz alan, kesikli alt çizgi).
- **Numeral** (Eczar 700, 1): her camın dev sayısı. Yetenek modifiyesi 46px (telefonda 34px), can 52px, AC ve inisiyatif 40px, kendi camında yetenek ve can 36px, sıra penceresinde inisiyatif 20px. Rakamlar dik (lining), tablolarda eşit genişlikte.
- **Headline** (Eczar 600, 21px, 1.15): cam başlıkları ("Saving Throws"); yanında Türkçe karşılığı Figtree 500, 13px, Leylak Sisi.
- **Title** (Figtree 700, 14px, 1.2): düğmeler, sekmeler, satır adları.
- **Body** (Figtree 400, 15px, 1.45): genel metin. Açıklama paragrafları 72–74ch'yi geçmez.
- **Label** (Figtree 700, 12px): alan etiketleri; yanında Türkçe karşılık 500 ağırlıkta.
- **Abbr** (Figtree 800, 13px, harf aralığı .14em): yetenek kısaltmaları (STR, DEX…); kağıtta senin camının açık tonunda, kendi camında soluk.

### Named Rules
**The One Giant Number Rule.** Her camda tek bir dev sayı vardır ve göz önce ona gider (yetenekte modifiye, canda kalan can, AC'de zırh sınıfı). Skor, en çok can gibi ikinci sayılar küçük ve soluktur.

**The Two Tongues Rule.** Her D&D terimi iki dilde durur: İngilizce terim önde ve kalın, Türkçe karşılığı yanında ya da altında, soluk ve ince. Sıra hiçbir yerde ters çevrilmez. İngilizce büyük harfli etiketlerde `lang="en"` kullanılır (Türkçe büyük harf kuralı "HİT POİNTS" yazmasın).

**The Hint Floor Rule.** Okunması gereken hiçbir yazı 12px'in altına inmez.

## Layout

**Masa (Oyna yüzü):** sahne ekranın tamamıdır. Üst menü yoktur (2026-12-31); savaşta üst ortada sıra küçük resimlerle durur. Solda dik bir kurşun şerit içinde yalnız ikonlu kare camlar (görünüm araçları), sol altta yakınlaştırma. Sağ üstte yüzen bir sütun: Son atışlar, altında Düşmanlar. Alt ortada kendi camın, üstünde rehber satırı; sağ altta "Zar at". Masa içi ölçüler **birim** (`--u`) ile verilir: ekrana sığan en büyük 16:9 kutunun genişliğinin %1'i. Ekran genişleyince camlar büyümez, tavernanın daha çok yeri görünür.

**Kağıt (Kur yüzü):** en çok 1320px genişliğinde ortalanmış tek sütun (yanlarda 20px). Karakter başlığının altında altı yetenek camı, sonra iki sütun: solda 336px sabit sütun (kurtarma zarları, beceriler, pasifler), sağda esnek alan (savaş değerleri, sekmeler). Camlar arası 16px, cam içi 20px 22px.

Kırılma noktaları: 1180px'te başlığın yan kutuları alta iner; 980px'te tek sütun, yetenekler üçlü; 820px'te can kutusu tek sütun; 640px dik telefonda masa büyütülür ve camlar sahnenin altına sıralanır, kendi camın "Zar at"ın üstünde tam genişlikte sabitlenir; 560px telefon düzenidir.

### Named Rules
**The Stage Owns The Screen Rule.** Masada sahne ekranın tamamıdır; camlar kenarlara yaslanır ve oyun masasının ortasını asla kapatmaz.

**The Two Faces Rule.** Oyuncu oyun sırasında kağıdı açmak zorunda kalmaz: can, AC, altı yetenek, saldırılar ve "Kağıdım" alttaki kendi camındadır (Oyna). Kağıt kurulum ve ayrıntı içindir (Kur) ve masanın üstüne gelir.

## Elevation & Depth

Derinlik üç katmanla verilir: arkada taverna (ya da kurşun deseni), ortada kurşun ızgaraya oturmuş camlar, önde tepsi, bildirim ve açılır kutular. Camlar tek, aşağı düşen yumuşak bir gölge taşır; asıl ayrımı gölge değil kurşun çizgi yapar. Bulanıklık (blur) yalnızca kağıt açılınca arkadaki tavernada kullanılır.

### Shadow Vocabulary
- **Cam gölgesi** (`box-shadow: 0 16px 34px -14px rgba(0,0,0,.75)`, `--shadow`): camlar, şeritler, ızgaralar, tepsi, bildirim.
- **Yüzen düğme gölgesi** (`box-shadow: 0 10px 24px -10px rgba(0,0,0,.75), 0 2px 6px rgba(0,0,0,.35)`): "Zar at" ve hedef etiketi.
- **Şerit gölgesi** (`box-shadow: 0 14px 28px -18px rgba(0,0,0,.85)`): kağıdın üst şeridi; altından kayan satırlar şeridin altına girer.
- **Taverna gölgeleri** (`drop-shadow`): figür, sandalye, isimlik ve zarlar masaya oturmuş görünsün diye.

### Named Rules
**The Backlight Rule.** Işık bir olaya cevaptır ve hale değil dolgudur: cam, kendi renginin açık tonuyla (`--lit`: vurgu %34 + cam) ya da tam koltuk rengiyle dolar. Sırası gelenin penceresi koltuk rengiyle dolar ve uzar; en yeni zar satırı atanın renginde ışık alıp 1,6 sn'de söner; zar atan sayı üstüne gelince senin renginle dolar. Hareket azaltma açıkken geçiş yoktur. Durağan bir düğme, çerçeve ya da logo ışık almaz.

**The Sheet Over Tavern Rule.** Karakter oluşturma ayrı bir sayfa olmaz; kararmış ve bulanık tavernanın üstünde açılır (`filter: blur(7px) brightness(.45) saturate(.8)`).

## Shapes

**Kare camlar.** Camlar, düğmeler, alanlar, çipler, sekmeler, şeritler köşesizdir (0px). Biçim dili tek kalınlıkta kurşun çizgiyle kurulur: bir ızgaranın zemini kurşundur, aradaki 3px boşluk kurşun çizgi olarak görünür, her parça kendi cam zeminini taşır.

**Kemer yok.** (2027-01-01: kemerli sıra penceresi kalktı, sıra kare resimlerle çizilir. Eski kural:) Yalnızca savaş sırasındaki pencereler (lanset) ve içlerindeki küçük portreler kemerlidir: kemerin yarıçapı genişliğin yarısıdır, alt köşeler düz. Portre (kağıtta 118×140px), isimlikteki pencere, kendi camındaki "ben" penceresi, karakter listesi, düşman portreleri, savaştaki kart figürler ve logo kare camdır.

**Durum işareti eşkenar dörtgendir** (45° döndürülmüş kare): yetkinlik, büyü yuvası, ölüm zarı, bağlantı noktası.

D&D'nin kendi simgeleri biçim olarak kalır: AC bir kalkan, can bir çubuk.

### Named Rules
**The One Lead Weight Rule.** Kurşun her yerde 3px'tir (`--lw`): camların arası, camın dış kenarı, şeritler. İkinci bir kalınlık, metal çerçeve, arma ya da iç süs çizgisi yoktur. Camın içindeki ayrımlar 1px ince çizgidir.

**The Arch Means Turn Rule (2027-01-01'de kalktı, artık hiçbir yerde kemer yok).** Kemer yalnızca sıra şeridinde görülür. Portre, kart, düğme ya da panel kemerli olmaz; ekranda bir kemer görülürse o, savaşta kimin sırası olduğunu gösteren penceredir.

**The One Pane Per Area Rule.** Birbirine ait parçalar (altı yetenek; AC + inisiyatif + hız + can; can zarı + durumlar) tek bir kurşun ızgarada durur; çerçeve içine çerçeve konmaz.

## Components

### Buttons
Tek sistem. Köşesiz cam; durum dolguyla anlatılır, parlamayla değil.
- **Shape:** kare (0px); yalnız ikonlu olanlar kare kutu.
- **Üç boy:** küçük `.sm` 32px (cam içi, satır işleri), normal 40px (çubuklar, ana işler), büyük `.lg` 48px (ilk ekrandaki büyük seçenekler). **Dokunmatik ekranda** (pointer: coarse) sırasıyla 40 / 44 / 52px; masadaki şerit düğmeleri 44px.
- **İç boşluk (kullanıcının kuralı, 2026-10-20):** yandaki boşluk üstteki boşluğun **2 katı**. Üstteki boşluk = (boy − 2px kenar − ikon) / 2 olduğundan yandaki boşluk boydan hesaplanır: `padding-inline: calc(var(--h) - 2px - var(--ic))`. Sonuç: küçük 14px, normal 20px, büyük 26px; dokunmatikte 22 / 24 / 30px. Düğmeye elle `padding` yazılmaz. İstisna: yalnız ikonlu düğmeler (boşluk yok), zar atan sayılar, sekmeler (11px 22px), "Zar at" (0 26px 0 24px).
- **Yapı:** ikon + yazı; ikon normalde 18px, küçükte 16px, büyükte 20px (`--ic`). İkon tek başına kalırsa `title` ve `aria-label` zorunlu.
- **Dört tür:** **Normal** (açık duman camı, ince çizgi, Figtree 700 14px; üstüne gelince kenar senin rengine döner ve cam ışık alır; basınca 1px iner). **Accent** (senin camının rengiyle dolu, koyu yazı; ekranda tek ana iş; üstüne gelince %12 aydınlanır). **Bad** ve **Good** (yalnız yazı ve kenar renkli; üstüne gelince dolar ve yazı koyu olur).
- **Aç/kapa (aria-pressed):** açıkken kenar senin renginde, cam ışık almış (`--lit`). Kapalıyken normal düğmedir; **asla soluklaşmaz**.
- **Disabled:** %45 görünürlük.
- **Icon button:** 32px kare (kapat, sil, eksi/artı). İkon çizimdir (SVG). Silme düğmesi üstüne gelince kırmızı.

### Zar Atan Sayılar (imza parçası)
Kağıdın kendisi zar tepsisidir: zar atan her sayı bir düğmedir. Koyu kuyu zemini, ince çizgi, kalın eşit genişlikte rakam; sağ altta 6px'lik küçük üçgen "zar köşesi" (yazılır alanlardan ayrılsın). Üstüne gelince senin camının rengiyle dolar. Büyük hâli (yetenek modifiyesi, inisiyatif) Eczar 40–46px; üçgen yerine sol üstte 18px **d20 işareti** taşır (2026-10-27: yeni başlayanlar büyük sayıyı yazı alanı sanıyordu). Bu davranış başka öğeye verilmez: renkle dolan sayı zar atar.
- **The Die Or Field Rule.** Bir sayı ya zardır ya yazılır alandır, ikisine birden benzemez. Zar = kuyu + zar işareti; yanındaki yazılır ikinci sayı (yetenek skoru) kuyu taşımaz: karakter adı gibi kesikli alt çizgi, küçük ve soluk.

### Zar At Düğmesi (imza parçası)
Sağ altta sabit, yazılı, köşesiz **kehribar cam**: d20 ikonu + "Zar at", 52px, 3px kurşun kenar, Figtree 800 16px. Avantaj ya da dezavantaj açıkken düğmede de yazar ("Zar at · Avantaj"). Yuvarlak yazısız balon olmaz. Zar tepsisini açar. Zar ve sonuç plakası atanın koltuk camını alır.

### Durum İşaretleri (State Marks)
Tek dil, her yerde aynı: **boş eşkenar dörtgen** = yok; **dolu** = var (yetkin, yuva dolu, bağlı); **çift halkalı dolu** = uzmanlık; **kırmızı dolu** = başarısız / harcandı (ölüm zarı); **üstü çizili ve soluk** = yere düştü / öldü (düşman satırı, sıra penceresi); **kesikli çizgi** = seçili hedef; **koltuk rengiyle dolu** = şimdi (sıra).

### Panes / Cards (Cam)
- **Corner Style:** köşesiz (0px).
- **Background:** Duman Camı; iç kutular Açık Duman Camı.
- **Border:** 3px kurşun (`--lw`).
- **Shadow Strategy:** cam gölgesi (bkz. Elevation & Depth).
- **Internal Padding:** tek cam 20px 22px; ızgara içindeki parçalar 16px 18px.
- **Izgara:** bir alanın parçaları kurşun zeminli bir ızgarada ayrı camlardır (aradaki boşluk 3px). Başlık içerikten 1px ince çizgiyle ayrılır; Eczar başlık + Türkçe karşılık, sağda isteğe bağlı küçük düğme.

### Inputs / Fields
- **Style:** kuyu zemini, 1px ince çizgi, köşesiz, 8px 10px.
- **Hover:** kenar senin rengine doğru yarı karışım. **Focus:** kenar senin renginde, içte 1px aynı renk çizgi (hale yok).
- **Özel:** karakter adı alanı çerçevesizdir; yalnız kesikli alt çizgi ve Eczar display.
- **Disabled:** DM bir oyuncunun kağıdını izlerken bütün alanlar salt okunurdur.
- **Sürgü (ses paneli):** 8px koyu oyuk yiv, dolu kısmı senin renginde; düğme 18px kare sedef, 3px kurşun kenarlı.

### Chips
Köşesiz, kuyu zemini, kalın İngilizce ad + soluk Türkçe karşılık. Durum çiplerinde seçili hâl Yara Kırmızısı ile dolar. Karakter oluşturmadaki beceri çipleri seçilince senin rengine %18 boyanır.

### Navigation
- **Sekmeler:** alt çizgili; seçili sekme senin renginde yazı ve 2px alt çizgi. Dar ekranda yatay kayar.
- **Sol araç şeridi yok (2026-12-31).** Yazısız ikonlu şerit kalktı. Bakışlar ve "Arayüzü gizle" Ayarlar menüsünde "Bakış" sayfasında (DM'de ve oyuncuda aynı yer), "Canlı ışıklar" Görüntü sayfasında. Harita (H) ve Pazar (P) oyuncunun çubuğunda adıyla ve 3D eşyasıyla durur, yalnızca DM bir harita paylaşınca ya da dükkân açınca belirir; kapalı haritada yeni işaret varsa "Harita" yazısı mum rengiyle dolar. +/− düğmeleri yalnızca dokunmatik ekranda.

### Karakter Oluşturma (2027-01-01)
Ekranı kaplar: üstte dokuz adım (Kim, Halkın, Bedenin, Yüzün, Geçmişin, Neyde iyi, Eşyan, Adın, Hikâyen), solda canlı 3D karakter, sağda yalnızca o adımın sayfası. Yalnızca sağdaki sayfa kayar; Geri ve Devam hep yerindedir. Kamera sabittir ki cüce kısa, goliath uzun görünsün; kesik çizgi ortalama insan boyudur. "Yüzün" adımında kamera yüze yaklaşır. Görünüş seçimleri yazılı düğme ve 38px renk karesidir, seçili olan mum ışığı çizgiyle ayrılır. Hikâye en sondadır ve geçilebilir. Ölçen deneme: `karakter_site_test.ps1 olustur`.

### Savaş Sırası (2027-01-01)
Üst ortada, zeminsiz (arkasında yalnızca yumuşak bir karartı): solda "3. tur" ve kimin sırası, yanında inisiyatife göre dizili küçük kare resimler; resmin köşesinde inisiyatif sayısı, altında ad. Sırası gelenin çevresinde mum rengi çizgi, adı mum rengi; o turda oynayanlar %50, düşenler gri ve üstü çizili. Kemer, renkli cam ve düğme yok: sırayı DM çubuğundan ilerletir. Yazıyla sıra kullanılmaz (kullanıcının seçimi). **İnisiyatif sayıları** sıra başladıktan 5 sn sonra söner, üstüne gelince döner. Kod: `renderSira`, stil `karakter/masa-ustu.css`.

### Son Zarlar (2027-01-01)
"Son atışlar" camı kalktı. **DM'de** sonuçlar çubuğunun üstünde yazar. **Oyuncuda** sağ üstte, saatin altında en çok üç kısa satır (`#tvSonZar`): karakterin adı ve Eczar sonuç. 9 sn sonra yalnızca sonuncusu yarı soluk kalır; üstüne gelince hepsi, hesabıyla açılır. Atılan zar ayrıca atanın adının yanında 7 sn mum rengiyle durur. Sonuç hiçbir yerde zar yere inmeden yazmaz.

### "Yaralı" (2027-01-01)
Düşmanlar panosu kalktı; düşman savaş kartında ve 3D alanda durur. Oyuncu düşmanın canını ve AC'sini bilmez; can **yarıya ya da altına** inince kartta, künyede ve 3D etikette "Yaralı" yazar (10 canda 5, 50 canda 25). Sayılar oyuncunun bilgisayarına hiç gitmez, yalnızca `yr` işareti gider (`npcRoster`). DM isterse düşmana basıp "Canını oyunculara göster" der: o düşmanın canı ve AC'si herkese açılır, aynı yerden gizlenir.

### Sohbet (2026-10-30)
Aynı kurşun sütunun en altında. Her mesaj yazanın camıyla %16 boyanmış bir satır; ad kalın ve yazanın rengine çalar, mesaj aynı satırda akar. En yenisi altta, gelince Son Atışlar gibi 1,6 sn ışık alır. Gizli mesaj kesikli çerçeveli, adın yanında soluk "gizli → DM / sen / Ayla" (DM ekranındaki gizli zarlarla aynı dil). Altta Kurşun Çubuk üstünde "Kime" seçimi (Herkese ya da gizli), yazı kutusu ve gönder düğmesi; gizli yazarken kutu da kesikli. Kapalıyken başlıkta senin camının renginde okunmamış sayısı. Yeni mesajda kadeh tınlaması (yalnızca sohbete bakmıyorken). Sütun "Zar at"ın üstünde biter; sığmazsa düşman listesi ve sohbet kendi içinde kayar.

### Konuşma Balonu (2026-10-30)
Herkese yazılan mesaj 3,5–9 sn yazanın isimliğinin üstünde durur: yazanın camıyla %24 boyanmış küçük cam, kurşun kenar, kurşun renkli üçgen kuyruk isimliği gösterir. En çok üç satır. Ekranın üstüne taşacaksa isimliğin altına geçer, bir cama ya da POV paneline değecekse yana kayar. Gizli mesajda balon yok. Biri yazarken aynı balonda üç kare nokta sırayla kalkıp iner ("yazıyor"); mesaj gelince yerini mesaja bırakır. Sohbetin altında soluk italik "Ayla yazıyor…" satırı.

### Müzik Camı ve Sahne Panosu (2026-10-30; 2026-11-07'de bölündü)
**Sahne panosu:** link hanın ozan sahnesine yazılır. Cam, sahnenin ortasına iğnelidir, kamera kaydıkça sahneyle gider, görünen alanın ve sağ sütunun dışına taşmaz; sahne ekranda değilse görünmez, araç şeridindeki "Sahne" oraya götürür. Üstte nota simgesi + "Sahne" (çalarken üç küçük çubuk), altında link kutusu ve accent "Başlat" (2026-11-10'dan beri herkeste), altında sıra (herkes seçip çalar; çarpı DM'de her şarkıda, oyuncuda yalnızca kendi eklediğinde). Uzaktan bakınca (ölçek < 0,4) daralır, yalnızca link satırı kalır; üstüne gelince sıra açılır. Telefonda, 3D açılamazsa ve **savaşta** (2026-11-12) sağ sütunda durur; savaş kartları onu örtmez. Sağ sütundayken başlığın sağında iki küçük ikon düğme (2026-11-17): **−** küçültür (yalnızca başlık kalır, ikon + olur), **×** kapatır; kapalıyken sol şeritte nota ikonlu "Sahne" düğmesi çıkar ve geri açar. Seçim bu tarayıcıda hatırlanır (`store.saPano`); sahneye iğneliyken düğmeler yoktur.
**Müzik camı:** yalnızca şarkı seçiliyken görünür. Sohbetle aynı koyu cam: üstte 16:9 küçük YouTube videosu (YouTube'un kuralı: video görünür olmalı; sahne ekranda olmayabileceği için video sahnede değil, burada durur; 2026-11-12'den beri tıklanabilir, "Reklamı geç" için; yanlışlıkla durdurulursa müzik kendiliğinden sürer), altında şarkının adı ve "Çalıyor · Ayla ekledi" (biri başlattıysa, durdurduysa ya da geçtiyse "Ayla sonrakine geçti"), Kurşun Çubuk üstünde çal / sonraki: 2026-11-10'dan beri masadaki herkeste. Çalan satır accent %24 boyalı; çalınamayan soluk ve üstü çizili. Tarayıcı engellediyse accent "Müziği aç".
**Ses:** camda sürgü yok. Üstteki ses panelinin "Müzik" sürgüsü hem taverna şarkısını hem sahneyi ayarlar.

### Seviye Atlama Penceresi (2026-11-10)
Kağıtta seviye kutusunun altında accent "Seviye atla" (−/+ elle düzeltmek için kalır), yanında yalnızca son atlamadan sonra "Geri al". Pencere ortak modalın geniş hâli (620 px, kendi içinde kayar, Vazgeç / Seviye atla altta yapışık). Başlık Eczar "N. seviyeye çıkıyorsun", altında soluk ad · sınıf. Bölümler ince çizgiyle ayrılır: **Can** (açıklama, iki düğme "d10 at" accent ve "Sabit al: 6"; seçilince yerinde Eczar 30 px accent "+8" ve soluk ayrıntı), yetkinlik bonusu değiştiyse tek satır, **Bu seviyede kazandıkların** (her özellik yüzey zeminli satır, solunda 3 px accent şerit; alt sınıfınki soluk şeritli ve alt sınıf adı küçük; İngilizce ad Eczar + Türkçe ad soluk + kısa açıklama), **Yetenek artışı** (üç seçim düğmesi: +2 bir yeteneğe, +1 iki yeteneğe, hüner; uygunsuzsa kırmızı uyarı ve düğme kapalı), **Havuzlar ve sayılar** (yalnızca değişenler, yanında soluk "önce: …"). Can belirlenmeden "Seviye atla" kapalı.

### Sınıf Hakları ve XP (2026-11-10)
**Haklar:** kağıtta Dinlenme camının altında "Class resources / Sınıf hakları", masada kendi camında "Haklar" sekmesi (altında Kısa / Uzun dinlenme). Her hak yüzey zeminli bir satır: Türkçe ad kalın, altında soluk İngilizce ad ve ne zaman dolduğu; sağda en çok 6 hakta pip'ler (dolu = kalan, büyü yuvalarıyla aynı), havuzlarda (El koyma, büyü puanı, odak) − [kalan] / en çok +. **XP:** seviye kutusunda 6 px kurşun çubuk, dolan kısmı accent; altında soluk "1900 / 2700 XP". Dolunca "Seviye atla" açılır ve kazanılmış ışık (accent halka + hafif hale) alır; dolmadan soluk ve kapalı. DM ekranında Oyuncular başlığının altında "XP ver" (miktar, Herkese / oyuncu, Ver); masada isimlik menüsünde küçük XP kutusu.

### Sınıf Özellikleri Paneli (2026-11-10)
Kağıdın Özellikler sekmesinin başında. Başlık Eczar "Fighter features", altında soluk "Sınıf özelliklerin · 5. seviye · Champion"; katlı "Terimler" sözlüğü (eylem, bonus eylem, tepki, avantaj…). Her özellik yüzey zeminli satır: solda kurşun kare içinde seviye (Eczar), Türkçe ad Eczar + İngilizce ad soluk, sade açıklama; solunda 3 px accent şerit (alt sınıfınki soluk). Seçmeli olanların altında seçim listesi (en çok 360 px), seçilenin etkisi altında küçük yazıyla. **Silah ustalığı** (2026-11-12) kendi açılır listesiyle: alan yüksekliğinde (44 px) düğme, içinde accent eşya ikonu, "Greatsword (Büyük kılıç)" (İngilizce kalın, Türkçe soluk), altında "Graze (Sıyırma)"; liste düğmenin altında yüzey zeminli, kurşun kenarlı (en çok 340 px, kayar), kurallardaki dört grup büyük harfli soluk başlıkla; seçili satır accent %22, öbür kutuda seçili silah %40 soluk ve basılmaz. Esc ya da dışarı basınca kapanır (kağıt kapanmaz), ok tuşlarıyla gezilir.

### Tür ve Geçmiş Panelleri (2026-11-12)
Sınıf özelliklerinin altında, ince bir çizgiyle ayrılmış, aynı satır düzeninde (seviye karesi, Türkçe ad Eczar + İngilizce soluk, sade açıklama). **Tür:** başlık "Elf traits", altında "Tür özelliklerin · Elf · Humanoid · Medium (1,5–1,8 m) · hız 30 ft"; seviyeyle değişen sayılar hesaplanmış gelir (nefes zarı, büyü ZD'si, günlük kullanım); seçmeliler (ejder / elf / gnom / dev soyu, iblis mirası, büyü yeteneği, Keen Senses, Skillful) satırın altında seçim kutusu; gelecekler katlı. Günlük kullanımlar "Resources" (sınıf ve tür hakları) kartına düşer. **Geçmiş:** yetenek artışı, başlangıç hüneri, beceriler, alet, ekipman. SRD'de olmayan tür ya da geçmişte yalnızca soluk bir uyarı: "SRD 5.2.1'de yok … kendin yaz". **Hünerler** başlığının yanında "Listeden seç…" kutusu (dört grup, ön koşul yazılı, alınmış ve tekrarlanamayan hüner kapalı) ve "Kendim yazayım". Sonraki seviyelerde gelecekler katlı bölümde, %62 soluk, şeritsiz, "N. seviyede gelecek". Eski "Class features" yazı kutusu "Kendi notların" oldu.

### Büyü Seçme Penceresi ve Büyü Satırları (2026-11-12)
Kağıttaki Büyüler başlığının yanında accent "Büyü seç" (kitap ikonu), soluk "Elle ekle" (kalem; SRD'de olmayan büyü) ve Tam'da "Seviyeye göre sırala". Başlığın altında sayı çipleri: "Cantrip 2 / 3", Wizard'da "Kitapta 6 / 8", "Hazırlanan 4 / 5", "en çok 2. seviye"; eksikse sayı accent, tamsa yeşil, fazlaysa kırmızı. Altında sınıfın değiştirme kuralı tek satır (hint). **Pencere** katalog penceresinin kalıbı (780 px, kendi içinde kayar): başlık Eczar "Büyülerini seç", altında soluk "Cleric, 3. seviye · 2. seviyeye kadar büyü"; sayı çipleri; arama (İngilizce, Türkçe ad ya da açıklamadaki söz) + liste seçici ("Cleric listesi", "Bütün büyüler", sınıf sınıf); Circle of the Land druidinde toprak türü seçici; seviye sekmeleri (Cantrip, 1–9. sv; yuvası olmayan seviyeler %60 soluk) ve "Seçtiklerim (n)". **Satır:** solda seviye karesi (Eczar; cantrip "C"), İngilizce ad kalın + Türkçe soluk, altında soluk bilgi satırı (okul Türkçe (İngilizce) · süre · menzil · süre / konsantrasyon · ritüel · bileşen, değerli malzeme) ve kehribar zar bilgisi (kurtarma ya da büyü saldırısı · hasar / iyileştirme), altında iki satıra kırpılmış Türkçe açıklama (tıklayınca tamamı ve SRD malzeme metni). Seçili satırın kenarı accent. Sağda: "Ekle" (accent) / "Çıkar" (×), Wizard'da "Kitaba yaz" → "Hazırla" / "Hazır ✓"; her zaman hazır olanlarda yeşil "Hep hazır" + kaynağı; başka listedeyse "Ek olarak ekle" (sayıya girmez); kapalı düğme gri (neden: üzerine gelince). Altta soluk değiştirme durumu ("İlk seçim…", "Uzun dinlendin…", "Şu an değiştirme hakkın yok…") ve "Kuralları uygulama" kutusu. **Kağıttaki satır:** her SRD büyüsünün altında tek satırlık soluk açıklama (Türkçe ad kalın · okul · kehribar zar bilgisi · açıklama), tıklayınca açılır; her zaman hazır olanda yeşil çerçeveli "Hep hazır · Life Domain" etiketi ve "Hazır" yerine yeşil "Hep".

### Kendi Camında Büyüler (2026-11-12)
Hasar veren cantrip'ler saldırı satırında silahlar gibi durur (ad + "1d8 · cantrip" kehribar, sağda büyü saldırısı "+5" ya da "ZD 13", hasar zarı). Araç satırında "Büyüler" (kitap ikonu; yalnızca hazır büyü varsa). Sekme: üstte soluk "ZD 13 · Saldırı +5", seviye seviye yuva elmasları (dolu = kalan, basınca düzelir), konsantrasyon varsa kehribar çerçeveli "Konsantrasyon: Bless ×". Altta iki sütun (telefonda tek), seviye başlıklı liste: ad kalın + Türkçe ad ve kısa etiket (hedef, K, R, DEX kurt., saldırı, hep hazır) soluk; **hedef** (2026-11-17): Yalnızca kendin / Kendin · vuruşuna / Senden çıkan alan / Sen ve çevren / Sen ya da başkası / Sen ve dostların / Başkası / Alan; üstüne gelince açıklaması. Aynı etiket "Büyü seç" penceresinde ve kağıttaki açıklamada zar bilgisinin başında; sağda üst yuva seçici (yalnızca büyü üst yuvada güçleniyorsa ve birden çok seviyede yuva varsa), "Yap", hasar zarı, yeşil "+can". Yuvası kalmayan büyü %55 soluk, "Yap" kapalı.

### Görünüm Menüsü (2026-11-12)
Bakış seçenekleri (Masadan, Kendi gözümden, Kuş bakışı, Bütün han, Sahne) Ayarlar'da "Bakış" sayfasındadır; seçince menü açık kalır ki denenebilsin. Arayüz gizliyken sağ altta yazılı "Arayüzü göster" düğmesi kalır, Esc de geri getirir.

### Tür / Sınıf / Geçmiş Listesi (2026-11-12)
Kutuya odaklanınca kutunun altında (yer yoksa üstünde) liste açılır: İngilizce ad kalın, Türkçe ad sağda soluk, şimdiki seçim accent. Bir seçenek yazılıyken bütün seçenekler görünür (tarayıcının datalist'i yalnızca eşleşeni gösteriyordu); farklı bir şey yazınca süzülür. Ok tuşları, Enter, Esc.

### Savaşa Katılanlar (2026-11-10)
Yalnızca DM'de, Düşmanlar camında düşman listesinin altında: "Savaşa katılanlar" başlığı (sağda soluk "savaş başlayınca" ya da "hemen değişir") ve iki sütunlu düğmeler. Her oyuncu kendi koltuk camının renginde, solunda 3 px renk şeridi: ad + durum. **Savaşta:** cam rengiyle arkadan ışık almış; **İzliyor:** kurşun zemin; **Dışarıda:** soluk (%55). Basınca sıradaki duruma geçer. İzleyen oyuncunun sıra şeridinde düğme yerine soluk "İzliyorsun"; ormanda yalnızca savaştakilerin kartı durur. Dışarıdaki oyuncu tavernada kalır, rehber satırı "Masada bir savaş sürüyor" der.

### Eşya Kataloğu Penceresi (2026-11-10)
Kurallardaki (SRD 5.2.1) 218 eşya tek pencerede: Eczar başlık + soluk tek satır açıklama, arama kutusu, ikonlu kare sekmeler (Silahlar, Zırhlar, Macera eşyaları, Cephane, Büyü odakları, Paketler, Aletler, Yiyecek ve konaklama, Binek ve taşıt; seçili olan senin renginde kenar + %12 zemin), sekme içinde soluk alt başlıklar ("Basit yakın dövüş silahları"…). Her satır yüzey zeminli kare: solda 28 px eşya ikonu (senin renginde), İngilizce ad kalın + Türkçe soluk, altında küçük özet (silahta "1d8 kesici · Çift kullanım 1d10 · Ustalık: Zayıflatma (Sap)", zırhta "AC 12 + DEX (en çok 2)"); sağda fiyat (kalın), ağırlık (soluk) ve kipe göre iş düğmesi. Özelliklerin açıklaması satırın `title`'ında. Kipler: kağıtta **Ekle** (bedava), oluşturmada **Al** (bütçeden), pazarda **Satın al** / DM'de satışta-fiyat-adet.
- **Eşya ikonları:** sitenin öbür ikonlarıyla aynı çizgi (1,7), yer yer `fill-opacity .22` dolgu; silahlar 45° yatık (sap sol altta). Kaynak `araclar/esya_ikonlari.py`.
- **Kağıtta:** saldırılarda "Silah seç", envanterde "Katalogdan ekle". Silah saldırı satırını kendisi kurar (vuruş yeteneği: menzilli DEX, ince silahta yüksek olan; yetkinlik sınıfın silah eğitiminden; hasar zarı + modifiye; not: özellikler + ustalık). Zırh ve kalkan kuşanınca AC kendiliğinden hesaplanır (aynı anda tek zırh, tek kalkan); AC'nin altındaki not hesabı ve uyarıları yazar (STR yetmiyor, eğitimin yok). AC'yi elle yazınca kendiliğinden hesap kapanır. Envanter satırında katalog eşyasının ikonu adın solunda.

### Ekipman Adımı (2026-11-10)
Karakter oluşturmanın 5. adımı (6. adım Ad). "Sınıfından" ve "Geçmişinden" altında seçenek döşemeleri: **A paketi** (Eczar başlık, "Hazır ekipman + N gp", ikonlu eşya listesi, adetler senin renginde "8×") ve **Yalnızca altın**. Paketteki seçimli eşya (çalgı, kutsal simge, oyun takımı, keşişin aleti) döşemelerin altında açılır liste. Altta **Kesen** satırı, alınanlar ikonlu küçük kareler (fiyat + geri ver ×) ve alışveriş düğmesi (yalnızca altın seçiliyken ana iş). SRD'de paketi olmayan geçmişlerde yalnızca 50 gp.

### Pazar: Çarşı ve Tezgâh (2026-12-31)
Tam ekran sahne: `pazar/ekran.js` (ekran), `pazar/veri.js` (satıcılar, hazır mallar, fiyat ve pazarlık), `pazar/pazar.css`, resimler `masa/pazar/`. index.html'de yalnızca köprü var (BÖLÜM 10g). Oyuncuda çubuktaki "Pazar" ve P; DM'de Eşya paneli ve P. Esc ya da P kapatır.
- **Ölçü:** sahne 16:9, her uzunluk `--u` (sahnenin yüzde biri). Ekran değişince mallar tezgâhtaki yerinde kalır; kenarda tezgâhın bulanığı durur. Yazı 11,5 pikselin altına inmez.
- **Çarşı:** satıcılar yan yana, altında ad, tezgâh ve durum ("Pazarlık hakkın var"). DM'de altta altı satıcı çeşidi, her birinde Erkek ve Kadın düğmesi. Tek tezgâh açıksa oyuncu doğrudan ona girer.
- **Satıcılar:** tüccar, silahçı, zırhçı, iksirci, kitapçı, büyülü eşya; her birinin erkeği, kadını ve üç yüzü (her zamanki, hoşnut, kırgın). Büst aynı kadrajda, sıcak mum ışığı soldan.
- **Tezgâh:** solda satıcı, sağda iki basamakta en çok 12 mal (3D eşya, altında ad ve fiyat). Altta üç sütun: satıcının sözü, terazi ve tek hesap, liste. Mala basınca kefeye uçar; terazi ağır yana iner. Altın renkli düğme tek: oyuncuda "El sıkış", DM'de sıradaki iş.
- **Malın açıklaması:** üstüne gelince (DM'de ve oyuncuda, "Mal koy" listesinde de) solda ne işe yaradığı düz cümleyle yazar; hiçbir yerde kesilmez, uzunsa kayar. Metni `esyaAnlat` kurar: silahta her özellik ve ustalık, zırhta AC'nin anlamı.
- **Satıcı silmek:** çarşıda kartın köşesinde "Sil", tezgâhta üstte "Satıcıyı sil". İki basışta siler, bildirimden geri alınır.
- **Gizli mal:** DM'de soluk ve "gizli" yazılı; oyuncunun tarayıcısına hiç gitmez. "Tanıt"a basınca oyuncularda mal rafa iner, satıcı onu anlatır.
- **Pazarlık:** her satıcıda oyun gününde bir zar. Zar sonucu solda büyük sayıyla; tutunca fiyatı oyuncu yazar ya da sürgüyle çeker, sınır yanında yazar.
- **Pazar kapalıyken** bekleyen hesap sol altta kart olur (`.tk`): DM'de Onayla ve Geri çevir, oyuncuda Geri çek ya da Kabul.
- **Haritada:** dükkân, haritanın bina çizimiyle durur; kapalı dükkânı yalnızca DM görür, sisli yerdeki oyuncuya gitmez. İkona basınca o tezgâh açılır.

### Telefon Notu (2026-12-31)
Dokunmatik ve kısa kenarı 600 pikselden dar ekranda tek kart: "Bu masa bilgisayarda oynanır", bağlantıyı kopyala, yine de bak. Site telefona göre tasarlanmaz.

### Kitap Okuma (2026-11-10)
Kağıtta Envanter'in başında "Kitapların" (masada envanter camında küçük hâli). Her kitap yüzey zeminli satır: solda 38 px kitap ikonu (kapak + konusunun simgesi), Eczar ad + Türkçe soluk; büyülü kitapta altında 6 bölmeli okuma çubuğu (okunanlar senin renginde, bitince hepsi yeşil) ve tek satır durum; sağda "Bugün oku" (ana iş; o gün okununca soluk "Okundu"). Gün = uzun dinlenme. Bilgi kitabında çubuk yok, sağda "History +5" zar düğmesi.

### Hasar (2026-11-10)
AC hasarı azaltmaz; hasar önce geçici candan, sonra candan düşer ve bildirim bunu yazar ("3 tanesi geçici candan, 5 tanesi candan"). Kağıtta "Geçici can"ın yanında, masada geçici can varken, DM'in bekleyen hasar kartında oyuncuya vururken soluk küçük "Doğrudan cana" kutusu: işaretliyse geçici can atlanır.

### Yüzen Camlar ve Düzen (2026-10-30)
(2027-01-01: Son atışlar ve Düşmanlar camları kalktı; taşınabilen camlar müzik ve sahnedir.)

Son atışlar, Düşmanlar, Sohbet ve Müzik birer cam: başlığından sürüklenince sağ sütundan çıkıp tavernanın üstünde yüzer (taşırken gölgesi derinleşir), köşesindeki kurşun tutamaktan büyür (rıhtımda sol alt, yüzerken sağ alt; üstüne gelince görünür). Taşınmamışlar sağ sütunda alt alta, sütun "Zar at"ın üstünde biter. Araç şeridinde "Düzen" düğmesi küçük bir cam açar: kısa açıklama, "Camlar kenarlara ve köşelere yapışsın" ve "Kullanmadığım camlar solsun" seçimleri, "Varsayılan düzene dön". **Yapışma (2026-11-10, varsayılan açık):** taşınan cam ekranın kenarına (8 px pay), köşesine ya da başka bir camın, araç şeridinin, kendi camının kenarına 16 px'ten yakınsa oraya oturur: yan yana 8 px ara ya da aynı hizada. Alt basılıyken yapışmaz. Ekranın sağ yarısındaki yüzen cam sağ kenarından tutulur: "Son atışlar" açılınca ve köşeden (sol alt tutamak) büyütülünce sola doğru açılır, sağ kenarı yerinde kalır. Telefonda camlar her zaman sahnenin altında, taşıma ve büyütme yok.

### Ayarlar ve Arayüz Boyutu (2026-11-26)
"Düzen" düğmesi **"Ayarlar"** oldu: dişli ikonu (`#i-ayar`: halka, göbek, sekiz kısa diş; öbür çizgi ikonlarla aynı kalınlık). Kutunun en üstünde **"Arayüz boyutu"**: ses panelindeki sürgünün aynısı (%60–130, 5'er), sağında Eczar büyük yüzde ("%80"), altında üç hazır düğme (Küçük %80 · Varsayılan %100 · Büyük %115; seçili olan basılı) ve tek satır açıklama; ince çizgiyle ayrılır, altında "Düzen" başlığıyla eski seçimler. Varsayılan %100 (eskisi gibi; kullanıcı: "direkt küçültmeyelim, isteyen küçültsün"). Boyut masanın bütün arayüzüne birden uygulanır (`--hud`, CSS `zoom`): sağ sütun ve yüzen camlar, araç şeridi, yakınlaştırma, isimlikler ve balonlar, NPC kartı, sıra şeridi, kendi camın (`--mek`), "Zar at", zar tepsisi, hedef şeridi, bekleyen hasar. Yerler kaymaz (POV paneline ve koltuğa göre verilen yerler `--hud`'a bölünür); Ayarlar kutusunun kendisi büyüyüp küçülmez (sürgü elin altında kaymasın). **Camların en dar hâli 240 px** (`--cam-en`; arayüz boyutuyla küçülür): birim pencerenin genişliğine bağlı olduğu için sağa yaslanmış yarım ekranda camlar 163 px'e iniyor, yazılar taşıyordu. Düşmanlar camında "Savaşı başlat" tam satır, altında "Ekle:" ve hazır düşmanlar sarılarak dizilir.

### Solma (2026-10-30)
Camlar ve araç şeridi 12 sn dokunulmayınca %20'ye iner (0,9 sn'de); tavernaya bakılırken arayüz geri çekilir. Üstüne gelince, içinde yazarken ya da başına bir şey gelince (yeni atış, mesaj, yazan biri, yeni şarkı) hemen tam görünür olur: imza hareketi "arkadan ışık"ın sessiz eşi. Ayarlar'dan kapatılır. Telefonda yok.

### Taverna İsimliği (2027-01-01)
Handa **yalın ad**: karakterin adı, Eczar 600, gölgeli; levha, resim, çerçeve ve koltuk rengi yok. Can çizgisi yalnızca can eksikse görünür. Ad başın üstünde, öndekilerde ayağın altında durur; sekiz kişide de adlar birbirine değmez. Oyuncu kendi adını handa görmez. DM'in adı gümüş, kopuk oyuncunun adı %55. DM ada basınca liste açılır; seçili hedefin adının altı kesikli çizgi.

**Künye:** ada, savaş kartına ya da sıradaki resme gelince yanında küçük koyu bir kart: resim, ad, sınıf ve seviye, can ve AC, oynayanın adı. Düşmanda yalnızca bilinmesine izin verilen yazar. Fareyi çekince kapanır.

### Kendi Camın (Oyna yüzü)
Masada alt ortada. **Tek sıra HUD (2026-11-25, kullanıcının LoL örneği ve seçimi):** tek kurşun ızgara (`.mc-hud`). **Solda** 4:5 portre camı (2026-12-16; 156px, kutular iki sıraysa 240px geniş; senin renginle %34 dolu; portre yoksa Eczar 52px baş harf), altında senin renginde dolu seviye şeridi ("5. seviye"), ilham varsa sağ üstte kehribar yıldız; basınca ayrıntılar açılır. **Ortada üstte** ad (Eczar 22px) + "5. seviye Dwarf Paladin" ve sağda AC kalkanı (Eczar 21px); altında **can çubuğu**: 20px yüksek kuyu, dolgu durum renginde (yeşil / kehribar / kırmızı), **her 10 can bir cam dilimi** (aralarında kurşun; en çok can 20–300 iken), geçici can dolgunun hemen sağında açık sedef dilim, hasar alınca kırmızı iz eski yerinden 0,45 sn bekleyip 0,7 sn'de çekilir (iyileşmede dolgu büyür; hareket azaltmada yok); sağında Eczar 30px kalan can + soluk "/ 44" + açık zeminli "+5" geçici can. Altında büyü yuvaları (seviye rakamı + elmaslar, dolu = kalan) ve kehribar çerçeveli "Konsantrasyon: Bless"; önlerinde lal çerçeveli durum etiketleri (Poisoned, Bitkinlik 1); can 0'sa bunların yerine kırmızı "Baygınsın: ölüm zarı at". **Ortada altta yetenek kutuları** (`.mc-kut`, 6 sütun × 88px, telefonda 4; son sıra kuyu zeminli boş yuvalarla tamamlanır): her kutu kare cam, üstte zar atan kuyu (sol üstte 18px ikon: silahta eşya ikonu senin renginde, büyü ve haklarda kehribar; ortada Eczar 26px büyük sayı; altında 12px soluk ad; sağ altta zar köşesi), altta 30px şerit: hasar zarı düğmesi (hançer + "1d8+3") ya da soluk bilgi ("Bonus eylem", "turda bir kez", "1. sv yuva"). Sıra: silahlar, öbür el ek saldırısı, yumruk, ilahi vuruş, sinsi saldırı, hasar cantrip'leri, etkisi olan ilk üç sınıf hakkı (büyük sayı kalan hak, "2/3"; bitince %45 soluk). Silah kutusunun sağ üstünde **el etiketi** (12px; kesikli "el", seçiliyse senin renginde dolu: Sağ / Sol / 2 el / Çift). Üstüne gelince ya da klavyeyle içine girince kutunun üstünde 270px **açıklama camı** (Kurşun Çubuk zemin, 3px kurşun kenar; Eczar ad + Türkçe soluk, vuruş / hasar / el, özellikler elmas imli liste; telefonda yok). **Sağda** altı yetenek 3×2 (66px; kısaltma, Eczar 28px modifiye, skor; zar köşeli, üstüne gelince senin renginle dolar). **Üst sıra:** Beceriler / Haklar / Büyüler / Envanter / **Dinlen** (ay ikonu, 2026-11-17; her sınıfta) sekmeleri, "Kağıdım", ayrıntı aç/kapa. Dinlen sekmesi: kısa ve uzun dinlenmenin ne yenilediği iki soluk satırda (kalan can zarı kalın), altta Kısa / Uzun dinlenme düğmeleri. Envanter sekmesinin altında beş para hep görünür (sıfır olan %55 soluk; üstüne gelince altın karşılığı), altında kese satırı: miktar kutusu, para türü, yeşil "Ekle", "Harca" (Enter = Ekle). Masadaki envanterde ikonun kendi sütunu vardır (ikonsuz eşyada boş yer tutucu). **Ayrıntı camı:** kurtarma zarları (durum işaretiyle), can işlemleri, yetkinlik / hız / inisiyatif / pasif algı, ilham. Sahneyle birlikte ölçeklenir; dik telefonda "Zar at"ın üstünde tam genişlik.

### Rehber Satırı
Kendi camının üstünde, Kurşun Çubuk zeminli, 3px kurşun kenarlı tek satır (en çok 640px, Figtree 600 16px, ortalı): yeni başlayana o an ne yapacağını söyler. İçindeki eylem adları senin renginin açık tonunda. Üstteki "Açıklamalar" kapalıysa görünmez.

### Zar İsteği (2026-12-26, R8)
DM araç şeridindeki "Zar iste" düğmesiyle ya da isimlik menüsünden açar (katalog penceresinin kalıbı). Pencerede altı sıra, her yetenek bir sıra (`.zi-izgara`, kurşun ızgara): solda Kurşun Çubuk zeminli 84px etiket (STR kalın, aralıklı + Türkçesi soluk), sağda o yeteneğin zarları: Check, Save, sonra becerileri (İngilizce ad kalın, Türkçesi soluk; en az 44px). Seçili zar DM'in sedef camıyla dolar. Altta "Kime" düğmeleri oyuncunun kendi renginde sol kenarlı, "Herkes" ile hepsi; ZD (yalnızca DM görür, oyuncuya hiç gitmez), "Gizli" ve en çok 120 harflik "Neden" kutusu. Ana iş "İste".
Oyuncunun kartı kendi camının üstünde, rehber satırının yerinde (`.zi-oy`; en çok üç kart, alt alta): üstte içi boş elmas + "DM senden zar istiyor" (gizliyse "· gizli: sonucu yalnızca DM görür"), Eczar zar adı + Türkçesi ve yeteneği, DM'in notu ya da notsuzsa zarın tek satırlık açıklaması; sağda dev bonus kutusu (Eczar, zar simgeli) ve "Zar at". Kart gelince bir kez arkadan ışık alır (`ziIsik`, hareket azaltmada yok). Kağıttayken bildirim çıkar. Gizli istekte zar atanın ekranında da yüzü boş yuvarlanır, sayı görünmez.
DM'in sonuç kartı sağ altta, bekleyen hasar kartlarının yanında (`.zi-kart`): zar adı, ZD, kişi başına satır (atmamışsa içi boş elmas, atınca sayı; ZD varsa "geçti" / "geçemedi"). Hepsi gelince kart söner; × ile kapanır ve atmamış olanlara iptal gider. En çok dört kart.

### Zar Arama (2026-12-26, R8)
Zar tepsisinin en üstünde "Hangisi?" kutusu (`#zarAraIn`, yer tutucu "Ne yapmak istiyorsun? (tırman, yalan, kilit…)"). Becerinin İngilizce ya da Türkçe adı, STR / DEX gibi kısaltma, "dex kurtarma" ya da durum sözcüğü yazılır; Türkçe harfsiz de bulur. Sonuç en çok dört satır, kurşun ızgarada (`.zar-ara-satir`, en az 44px): solda İngilizce ad kalın, altında "Türkçesi · YETENEK" ve tek satırlık açıklama soluk; sağda bonus Eczar 22px. Satıra basınca o zar atılır. Sık karışan iki beceri (Athletics / Acrobatics, Perception / Investigation, Insight / Perception, Deception / Insight, Persuasion / Deception, Stealth / Sleight of Hand) birlikte çıkınca üstte "İkisi karışıyor:" notu, ışıklı camın renginde dolu, yan çizgisiz, iki adı kalın. Bulamazsa soluk "Bulamadım. Becerinin adını ya da ne yapmak istediğini yaz." Tepsi uzarsa kendi içinde kaydırılır.

### Can Paneli (2026-11-12)
Kağıtta can, geçici can, can zarı, ölüm zarları ve dinlenmeler tek panel: başlığın sağında **Kısa dinlenme** (alev) ve **Uzun dinlenme** (ay) yan yana; altında büyük can sayıları, can çubuğu, hasar / iyileşme; ince bir çizginin altında aynı panelde iki yarı: **Can zarı** (tür, "1 / 3 kaldı", Zar harca) ve **Ölüm zarları** (başarı / başarısızlık elmasları, Zar at). Ölüm zarları görünmezken (Sade'de can > 0 ve işaret yok) can zarı bütün satırı alır. Sınıf hakları ayrı kartta, Durumların solunda; sınıfın sayılan hakkı yoksa kart yok, Durumlar bütün satır.

### Masa Şeridi (2026-11-12)
Masa görünümünde bağlıyken üstte şerit yok (masa kodu ve durum Masa düğmesinde). Bağlantı yoksa ya da koptuysa şerit görünür. DM'de araç şeridi yoktur; işi çubuğundadır (DM'in Çubuğu).

### DM'in Çubuğu (2026-12-31)
DM her işi masadan çıkmadan yapar; ayrı bir DM ekranı yoktur. Dil oyuncunun çubuğuyla aynı (`karakter/cubuk.css`), DM'e özel olan `karakter/dm-cubuk.css`.
- **Handa:** solda yolcular (dörde kadar resim, sonra iki sütun satır; can çubuğu ve pasif algı, savaşta AC), ortada "Ne olsun?" kutusu ve altı 3D eşya (Zar iste, Kişiler, Savaş, Harita, Eşya, Müzik), sağda ekranlar (Yolcular, Fısılda, Notlar, Zar at, Masa, Ayarlar).
- **Savaşta** orta, sırası gelenin olur: kim, canı, kime vuracağı, vuruş, hasar, sıradaki. Sıradaki doğru iş hep tek mum rengi düğmedir ve Enter ona basar.
- **Kişiye basınca liste.** Çubuktaki resim, isimlik, savaş kartı ve asker aynı listeyi açar. Tek kural: kime ne yapacaksan ona bas.
- **Zar düğmesi:** ad üstte, açıklama hemen altında, ikisi de sola yaslı. Açıklama sağa yaslanmaz; yandaki sütunun zarıyla karışır.
- **Paneller** çubuğun üstünde açılır, masanın yarısından fazlasını sürekli kapatan ekran yapılmaz. Aynı tuş açar ve kapatır, Esc hep kapatır.
- Zorluk yalnızca DM'de görünür. Zar yere inmeden sonuç panelde ve listede yazmaz.
- **Dar ekran:** dik tablette yolcular ve ekranlar üst sırada yan yana; telefonda üç sıra; yan telefonda panel çubuğun da üstünü kaplar. Tuş harfleri dokunmatikte görünmez.

### Masanın Pencereleri (2026-12-31)
Ortak stil `karakter/pencere.css`. Masada açılan her pencere çubuğun diliyle çizilir: koyu yeşil düz zemin, ince gümüş çizgi, Eczar başlık, tek mum rengi düğme.
- **Notlar kâğıttır:** masada kâğıt gibi görünen tek pencere. Zemin `masa/bildiri/kagit.webp`. DM'de iki yaprak: "Kendi notların" (yalnızca DM; ağa hiç çıkmaz) ve "Masanın notları". DM'in satırı işaretlenir (üstü çizilir), silinir ya da iki basışla masaya ipucu olarak açılır. Çok satırlı yapıştırma satır satır ayrılır. "Ne olsun?" kutusuna "not: …" yazmak da buraya ekler. DM'in eli Fondamento, oyuncununki Caveat.
- **Saat** sağ üstte, küçük ve hep açık; DM ve oyuncular aynısını görür. Yalnızca DM'inkine basılır, vakit oradan ya da Masa panelinden ilerler. Sağdaki öbür camlar saatin altından başlar.
- **Kişiler** çubuğun panelidir: solda herkes, basınca konuşma, dükkân, resim ve silme.
- **Müzik** çubuğun panelidir: çalan parça, ses, liste ve bağlantı kutusu. Oyuncuda aynı renklerle küçük cam.
- **Ayarlar** masanın menüsüdür (üst menünün yerine). Çubuğun en sağındaki dişli ya da hiçbir şey açık değilken Esc açar; Esc ya da dışına basmak kapatır. Solda büyük Eczar yazıyla türler (Ses, Görüntü, Pencereler, Kayıt ve yardım; seçili olanın altı mum rengi), ince çizginin altında gidilecek yerler (Karakterler, oyuncuda Masa, Ana menüye dön). Sağda seçilen türün ayarları. Tür değişince pencere boy değiştirmez. Dar ekranda türler üstte yan yana; dik telefonda alttan açılan sayfa.
- **Simgeler karışmasın:** dişli yalnızca Ayarlar'dır; Masa'nın simgesi masadır. Aynı ya da benzer simge iki işe verilmez.
- **Durum şeridi** yalnızca bağlantı yokken, sahnenin üst ortasında; saatin üstüne binmez.

### Sade / Tam Görünüm (kalktı, 2026-12-31)
Eski tek sayfalık kağıtla birlikte kalktı. Bütün kağıtlar (oyuncunun ve DM'in) Kâğıdım'da açılır: `karakter/kagit.js`, `bolumler.js`, `karakter.css`.

**Ayraçlar (2027-01-01):** deri ayraç sayfaların arasından çıkar, kapağın arkasından değil. Yüksekliği hiç değişmez; geçilen bölümünki sola geçer ve yaprakla birlikte döner. Açık bölümünki en büyük ve kırmızı, derindekiler küçük ve koyu.
- **The Never Hide Data Rule** sürüyor: ekran dolu bir alanı asla saklamaz.

### Eşya Rafı (2027-01-01)
Karakterim → Çanta'daki "Eşya ekle" karakterin yerini raflarla kaplar (`karakter/raf.js`, `.ke-raf`); çanta sağda kalır. Zemin düz koyu yeşil, kart yok: her eşya 3D resmiyle ince gümüş bir raf çizgisinin üstünde durur, üstüne gelince çizgi mum rengine döner. Altı sütun, üstte tür süzgeçleri, altta eşyanın ne işe yaradığı. Sağ üstteki sayı çantada kaç tane olduğudur. Eklenen satır bir kez mum rengiyle parlar ve "Geri al" görünür. Eşya kendiliğinden giyilmez.

### Karakter Oluşturma (2026-10-20)
Kendi ekranı (`#olusturKat`), masanın üstünde açılan tek cam (en çok 1040px): üstte Eczar 30px başlık ve sağda adım düğmeleri (numara kutusu + ad; şu anki adım senin renginde, geçilenlere basınca geri dönülür; telefonda yalnız numara), ortada bir soru (Eczar 24px), tek satır açıklama ve seçenekler, altta Vazgeç | Geri · Devam (ana iş).
- **Seçenek döşemesi:** kuyu zemini, ince çizgi, gölgesiz; İngilizce ad Eczar 22px + Türkçe karşılık, tek satır açıklama, altta soluk kısa bilgi. Seçili: senin renginde kenar + %14 zemin + içte 1px çizgi (dolgu değil). Hazır karakterlerde üstte 4:3 portre.
- **The Four Choices Rule.** Bir ekranda en çok dört seçenek: önce yeni başlayana önerilen dört, gerisi "Bütün seçenekler (N)"; "Önerilen" etiketi yalnız hepsi açıkken görünür.
- **Yetenekler:** altı kutu; Eczar 34px modifiye, altında standart dizi seçimi, geçmiş artışı senin renginde "+2".

### Bildirim ve Geri Al
Sol altta (masada üst ortada) Kurşun Çubuk zeminli bildirim: solda senin renginle dolu kare içinde Eczar sonuç, kalın başlık + soluk alt satır; doğal 20'de yeşil, doğal 1'de kırmızı. Geri alınabilir bir iş (satır silme) sorulmadan yapılır, bildirimde küçük **"Geri al"** düğmesi (geri ok ikonu) 7 sn durur. Onay kutusu yalnız geri alınamayan işlerde (uzun dinlenme, karakter silme).

### Bekleyen Hasar
**Büyü kartı (2026-11-25):** kurtarmalı büyüde ya da birden çok hedefe hasarda DM'e aynı yerde senin renginle %12 boyanmış kart açılır: hedef ikonu, "Elara · Fireball", altında "DEX kurtarması · ZD 14 · geçen yarısını alır"; her hedef yüzey zeminli satır (ad, kurtarma sonucu "16: geçti" / "kendi zarını atar") ve sağda üç parçalı Tam / Yarı / Yok seçici (seçili senin renginde dolu); "Düşmanların kurtarmalarını at" (d20 ikonu); Eczar hasar alanı ("hasar zarı bekleniyor"); Vazgeç / "Hasarı vur". DM'in kendi (ya da bir düşman adına attığı) hasar zarı kendiliğinden vurulmaz. Zar yere inince sağ altta, hedef etiketinin üstünde kırmızıya %14 boyanmış, 3px kurşun kenarlı bir cam çıkar: hançer ikonu, "Goblin → Kara" (Eczar 17px), altında zarın adı ve hesabı; −/+ arasında Eczar 24px sayı alanı ve "Yarısı"; değiştirilmişse sağda soluk "zar 9". Altta "Vazgeç" ve tek ana iş "Hasarı vur". En çok dört kart üst üste. Oyuncuların zarları kendiliğinden uygulanır.

### Hedef Etiketi
Seçili hedef "Zar at"ın hemen üstünde, senin renginde 1px kenarlı köşesiz etiket: hedef ikonu, "→ Goblin (5/7 can, AC 12)", kaldırma düğmesi. **Birden çok hedef** (2026-11-25): tepside hedef ikonlu aç/kapa "Birden çok"; açıkken kartlara basmak hedef ekler / çıkarır, etiket "→ Goblin, Goblin 2 (2 hedef)". DM bir düşman adına atıyorsa başta düşmanın adı. İsimliğe basınca DM'de açılan küçük cam (ad + "Hedef yap") aynı dili kullanır.

### Kağıt Masada
Masadan kağıda geçince kağıt ayrı bir sayfa olmaz: kamera koltuğun arkasından ve yukarısından göz hizasına iner (0,9 sn, yumuşak başlayıp yumuşak durur; figürler ve POV paneli bu sırada çekilir), kağıt aşağıdan kalkar (0,42 sn, hafif büyüyerek), arkada taverna kararır ve bulanıklaşır. Üstte **kağıdın şeridi**: kağıtla aynı genişlikte, yapışkan, Kurşun Çubuk zeminli; solda karakterin adı (Eczar 20px) ve soluk "1. seviye Dwarf Paladin", sağda Sade/Tam ve "Masaya dön" (Esc de kapatır). Kapatınca kağıt iner, kamera 0,7 sn'de yükselir. Yasal yazı kağıdın içinde en altta, kararmış taverna üstünde açık renk. Telefonda ve hareket azaltmada kamera kımıldamaz.

### Büyütme Tutamakları
- **Büyütme tutamağı:** köşede 22px kurşun kare, iki çapraz soluk çizgi; üstüne gelince belirginleşir. POV panelinin sağ altında, sağ sütunun sol altında. **Yandaki tutamak:** kenarın ortasında 12×56px kurşun çubuk, iki dik çizgi; yalnız yatayda genişletir. Büyüklük tarayıcıda hatırlanır. Telefonda yok.
- **POV** (2026-11-10'a kadar "Yalnız POV"; yarım açılan yan panel ve onun "POV" düğmesi kalktı): araç şeridinde tek aç/kapa. Açıkken POV bütün sahneyi kaplar, eğik görünüm ve isimlikler çizilmez; karakter adı sol altta. Son atışlar, düşmanlar ve kendi camın yerinde kalır. Telefonda yok.

### Savaş Sahnesi: Orman Açıklığı
Savaş başlayınca taverna yerine 2D bir orman açıklığı gelir (0,8 sn, parlaktan ve bulanıktan açılarak); ortada bir an "ORMAN YOLU / Savaş!" yazısı (Eczar). Savaş bitince solarak taverna döner. Arka plan elle boyanmış tarzdadır (gün batımı, çam sırtları, ortada açık toprak, mürekkep çizgiler; kodla boyanır; ileride elle çizilmiş bir orman resmi eklenirse onun yerine o görünür, yeri `index.html` BÖLÜM 10c'de yazılı).
- **Kart (2027-01-01):** 3:4 resim, çerçevesiz; altında resme karışan koyu geçiş üstünde Eczar ad ve can ("15/20"), sağ üstte küçük "AC 16", en altta ince can çizgisi. Düşmanda can ve AC yerine, gerekirse "Yaralı". Kalkan, koltuk rengi ve kurşun kenar yok. Dost NPC'ler oyuncuların yanında. Hafifçe nefes alır (3,4 sn). Ön sıra büyük, arka sıra %80. Oyuncular solda, düşmanlar sağda; zarlar aradaki boşluğa iner. Kartlar sıranın, müziğin, son zarların ve savaş panosunun altına girmez; bunlar boy değiştirince kartlar yeniden dizilir. Dar kartta ad iki satıra iner.
- **Durumlar:** sırası gelen kart yükselir, çevresi ve adı mum rengi; hedef kesikli çizgi; canı biten yana yatar ve renksizleşir; vurulan kart sarsılır, resmi bir an kızarır, üstünden "−5" yükselir (iyileşmede "+3"). Gizli düşmanlar ve bağlantısı kopanlar %50.

### Karakter Figürü
Şimdilik masadaki herkes aynı 3D büyücü (Denys Almaral, CC-BY-4.0), sandalyede oturur pozda; toon gölgeli ve mürekkep çizgili.

## Do's and Don'ts

### Do:
- **Do** yeni bir parçayı önce "kurşuna oturmuş bir cam mı, ne zaman ışık alıyor?" sorusuyla tasarla (Arkadan Işık Alan Cam).
- **Do** kurşunu her yerde 3px (`--lw`) kullan; bir alanın parçalarını kurşun zeminli bir ızgarada ayrı camlar olarak diz.
- **Do** bir kişiyi her yerde kendi koltuk camıyla göster (`--g`); senin camın `--accent`'tir.
- **Do** ışığı dolguyla ver (`--lit` ya da koltuk rengi); hareket azaltmada geçişsiz.
- **Do** her camda tek bir dev Eczar sayı öne çıkar; ikinci sayıları küçült ve soldur.
- **Do** her D&D terimini İngilizce önde, Türkçe yanında ver; açıklamayı sade, yeni başlayanı küçümsemeyen bir dille yaz.
- **Do** butonları yalnız üç boydan (32 / 40 / 48px) ve dört türden (normal, accent, bad, good) seç; iç boşluğu boydan hesapla.
- **Do** dokunma hedeflerini en az 44px, metin zıtlığını en az 4,5:1 yap.
- **Do** ikon tek başına kaldığında ona `title` ve `aria-label` ver.

### Don't:
- **Don't** metal çerçeve, arma, baklava, gradyan süs ya da hale ekleme; ışık camın kendi renginin açılmasıdır.
- **Don't** kemer kullanma (portre, sıra, kart, düğme, panel, logo kare kalır).
- **Don't** zar sonucunu zar yere inmeden hiçbir yerde gösterme (bildirim, son atışlar, sayı, geçmiş).
- **Don't** koltuk camları arasına kırmızı ya da yeşil koyma; yeşil / kırmızı / kehribarı süs için kullanma.
- **Don't** Yara Kırmızısı ya da Şifa Yeşili dolgusu üstüne beyaz yazı koyma; `--on-bad` / `--on-good` (koyu) kullan.
- **Don't** ×, −, + gibi klavye işaretlerini ya da emojiyi ikon yerine kullanma; ikonlar aynı çizgi kalınlığında SVG'dir.
- **Don't** kapalı bir aç/kapa düğmesini soluklaştırma.
- **Don't** 12px'in altında okunması gereken yazı kullanma.
- **Don't** sayfanın altındaki İngilizce Fan Content ve SRD atıf metnine dokunma.

### Savaş eklemeleri (2026-11-25, R3)
- **Oyuncular birbirinin canını ve AC'sini görür** (düşmanınkini değil, bkz. "Yaralı"): savaş kartlarında oyuncular "15/20 can · AC 18", kendi kartında "sen · AC 16"; 0 candaki oyuncu "baygın · ölüm zarı atıyor" ya da "öldü". Bilgi DM'in masa listesiyle gider (can, geçici can, AC, seviye, ölüm durumu; karakterin geri kalanı gitmez).
- **Takım hedefi:** oyuncunun hedef listesinde "Düşmanlar"ın altında "Takım" grubu (can, AC). İyileştirme ("+can", El koyma) seçili hedefe, hedef yoksa sana; arkadaşa saldırı ve hasar da gider.
- **Kullan:** Haklar listesinde her hakta "Kullan" (etkisi olan haklarda accent, öbürlerinde düz); havuzlarda yalnızca El koyma: "Kaç" kutusu + yeşil "Ver". Masada etkisi olan ilk üç hak yetenek kutusu (bkz. Kendi Camın).
- **El etiketi, öbür el, sinsi saldırı, ilahi vuruş:** yetenek kutuları (bkz. Kendi Camın). İlahi vuruşun alt şeridi yuva seviyesini değiştirir ("1. sv yuva").
- **DM'in düşmanları (2026-12-31'de kalktı, yerine DM'in Çubuğu):** Düşmanlar camında her düşmanın altında yüzey zeminli satır: silah adı, vuruş zarı, hasar zarı, ×. Altta "Ekle:" ile hazır düşmanlar ve "Diğer…" (DM ekranı). DM ekranındaki kartta Silah (katalog listesi), Vuruş, Hasar kutuları.

### Sosyal ve DM araçları (2026-11-26, R4)
- **Şeffaf sohbet:** dokunulmayan sohbet camının zemini, kenarı ve başlığı yok olur; satırlar zeminsiz, yazılar koyu gölgeli (LoL'deki gibi tavernanın üstünde). Yeni mesaj 20 sn görünür, sonra söner. Yazı satırı %35 saydam. Üstüne gelince, içinde yazarken, GIF / emote camı açıkken ya da masada Enter'a basınca cam olağan hâline döner, eskiler de görünür. Düzen'de "Sohbet şeffaf olsun" (varsayılan açık). Telefonda yok.
- **GIF ve emote:** yazı satırında emote (gülen yüz çizgi ikonu) ve "GIF" (yazıyla, 12 px kalın) düğmeleri; açıkken düğme yanık. Açılan küçük cam yazı satırının üstünde (yer yoksa altında, solda yer yoksa sola yaslı): GIF'te "Search KLIPY" yazılı arama kutusu (zorunlu atıf), satır satır dizilen, her biri **kendi oranında** GIF'ler (2026-12-16; hiçbir yerde kırpılmaz, KLIPY'nin sırasıyla), "Daha fazla", altta soluk "Powered by KLIPY" ve DM'de "Anahtar". Anahtar yoksa DM'e kısa kurulum (bağlantı, kutu, Kaydet), oyuncuya "DM yazınca açılır". Sohbette GIF yazanın satırında 10 birim boyunda; isimlik balonunda küçük. Emote camı 4×3 ızgara (34 px ikon + ad); emote isimliğin üstünde zıplayarak gelen büyük cam (yazanın renginde ikon + ad, 2,8 sn) ve sohbette ikonlu satır. Emote ikonları aynı çizgi kalınlığında SVG, dolgu yarı saydam; emoji değil.
- **Ortak notlar:** görünüşü 2026-12-31'de değişti, bkz. Masanın Pencereleri. Kurallar aynı: her notta yazan ve saat; DM'in yıldızladığı ipucu en üstte; yazan ve DM düzeltir, siler; düzeltilen not kesikli çerçeveli; Enter ekler, Shift+Enter yeni satır.
- **Konuşma kartı (NPC):** DM bir NPC'yle konuşmayı başlatınca herkesin ekranında sol üstte kurşun cam: solda kare portre (sedef çerçeve, yoksa baş harf), sağda soluk "Şu an konuşuyorsunuz", Eczar ad, işi sedefe çalan küçük yazı; DM'de sağ üstte ×. Yukarıdan kayarak gelir. Kişilerin listesi DM'in çubuğundadır (Masanın Pencereleri).
- **Envanter sıralama:** kağıtta satırın başında 22 px tutamak (altı nokta); masada eşyanın ikonu ve adı tutulur. Sürüklenen satır kesikli accent çerçeveli, imleç "tut". Klavyede tutamakta Alt + yukarı / aşağı.
- **Eşya ekleme ve verme:** masadaki Envanter'in altında "Bulduğun eşyayı yaz" kutusu (katalog adları öneri olarak), yeşil "Ekle", "Katalog". DM'in "Eşya ver" penceresi katalog penceresidir: satırda adet kutusu + accent "Ver"; ilk sekme "Kendi eşyan": ad, açıklama, adet, ağırlık, değer + para türü, Büyülü, Nadirlik, Uyum gerekir ve "Ver"; altında daha önce yazdıkları. Büyülü katalog dışı eşya kağıtta ve masada accent yıldız ikonlu; açıklaması üstüne gelince.
- **Büyülü eşyalar:** katalogda son sekme "Büyülü eşyalar"; alt başlıklar iksirler, silahlar, zırhlar, harika eşyalar, yüzükler, değnekler. Satırın ikinci satırında "Az bulunur (Uncommon) · uyum gerekir · tükenir." ve açıklama.
- **Tüccar penceresi** kalktı (2026-12-31): yerine "Pazar: Çarşı ve Tezgâh".

### Oyundan gelen revizeler (2026-12-16, R6)
- **Resmi yerleştir penceresi:** portre, NPC ve düşman resmi yüklenince açılır. Ortada hedef oranında çerçeve (portre 4:5, öbürleri kare); resim sürüklenir, tekerlek / sürgü / iki parmakla yakınlaşır, ok tuşları da çalışır. "Çerçeveyi doldur" ve "Tamamını sığdır" düğmeleri; uzun resim önce üstünden (baş görünsün) yerleşir. Hiçbir yükleme kendi kendine ortadan kırpmaz.
- **Haritada gösterme (ping):** boş yere basan herkesin cam renginde dolu baklava, kurşun kenar, beyaz ince çizgi; aynı renkte büyüyüp sönen kare halka. Altında cam renkli sol şeritli küçük ad etiketi. Herkeste 5 sn, oyuncuda aynı anda bir tane; hareket azaltmada halka durur. Harita camı kapalıyken aynı işaret masadaki haritanın üstünde durur (boyu yakınlıktan bağımsız); ülke haritasına bakana şehirde gösterilen yer, şehrin noktasında "Ad: Şehir" diye görünür. Hiçbiri ekranda değilse bildirim çıkar.
- **Harita ekranı (2026-12-31, `harita/`).** Bütün ekranı kaplar ya da kenarda küçük bir cam olur (yeri ve boyu sürüklenir). Zemin koyu yeşil, düğmeler çubuğun dilinde; kâğıt her zaman parşömen, ikinci bir görünüş yok. DM'in araçları solda, ikonlu ve üç sekmeli; seçim kutularında haritanın kendi çizimleri durur. Oyuncuda yalnızca üç iş var: yola çıkalım, bir yeri göster, not yaz. Soru ve istek kartları altta ortada.
- **Yolculuk kartı (2026-12-31):** günün sekiz yürüyüş saati oyunun saatiyle yan yana dizilir; yürünen yeşil ve tikli, seçili altın, olay konmuş saatte kırmızı baklava (haritada da aynı baklava, yalnızca DM görür). Saate basınca altında tek satır: "… olana kadar yürüsünler" ve olay kutusu. Aynı anda tek altın düğme.
- **"Burada savaş" (2027-01-01):** yalnızca DM'in kartlarında. Yerin kartında düğmelerin altında bütün eni kaplayan tek satır: çapraz kılıç, yanında hangi alanın seçileceği küçük yazıyla. Yolculuk kartında öbür düğmelerle aynı boyda.
- **Haritada tek çizim dili:** 2,5D, ışık soldan, gölge sağda ve taramayla, aynı kalem kalınlığı. Hazır çizim yapıştırılmaz.
- **Dar ekran:** 760 px ve altında araçlar altta açılır, harita üstünde görünür kalır. Savaşta dar ekranda çubuğa Harita düğmesi gelir; geniş ekranda H.
- **Zar yazısı:** iki d20'de "17 alındı, 1 atıldı"; avantaj ya da dezavantaj kuraldan geldiyse sebebi yazar ("dezavantaj: Poisoned").
- **Öfke ve Pervasız:** açıkken kendi camında lal çerçeveli etiket ("Öfke ×" basınca biter). Barbarian'da "Pervasız" kutusu (Açık / Kapalı). Öfkeliyken gelen hasar bildiriminde "Yarısını al" düğmesi.

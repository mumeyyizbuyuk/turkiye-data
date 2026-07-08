# turkiye-data

**Türkiye'nin idari ve finansal referans verileri — tek pakette, çevrimdışı, sıfır bağımlılık.**

81 il · 973 ilçe · 32.000+ mahalle · Posta kodları · TCMB banka/EFT kodları

*Turkey's administrative and financial reference data as offline JSON + Python + npm packages.* → [English below](#english)

---

## Neden?

Her Türk geliştirici kariyerinde en az bir kez il/ilçe listesi aramış, Excel'den JSON'a veri dönüştürmüş, `'İSTANBUL'.toLowerCase()` tuzağına düşmüş ve banka EFT kodlarını bir forumdan kopyalamıştır. turkiye-data bu döngüyü bitirmek için var:

- **Tek kaynak**: İl, ilçe, mahalle, posta kodu ve banka kodları aynı pakette, tutarlı şemayla.
- **Çevrimdışı**: API yok, ağ isteği yok, rate limit yok. Veri paketle birlikte gelir (mahalle verisi gzip, ~550 KB).
- **Türkçe-duyarlı arama**: `province('İSTANBUL')`, `province('istanbul')`, `province(34)` hepsi çalışır — İ/ı dönüşümü doğru ele alınır.
- **Kaynağı belli**: Her veri setinin kaynağı ve tarihi `_meta`/dokümantasyonda; güncelleme script'i repoda.

## Kurulum

```bash
pip install turkiye-data      # Python
npm install turkiye-data      # Node.js
```

Ham JSON'a doğrudan ihtiyacınız varsa `data/` klasörünü kullanın.

## Hızlı başlangıç

**Python**

```python
import turkiye_data as tr

tr.province("istanbul")["phone_area_codes"]   # [212, 216]
tr.province(6)["name"]                        # 'Ankara'
tr.districts(province="adana")                # 15 ilçe
tr.neighborhoods(province="istanbul", district="kadıköy")
tr.postal_code("34710")                       # -> il + ilçe bilgisi
tr.postal_codes(district="kadıköy", province="istanbul")  # ters sorgu: ilçenin kodları
tr.bank("0064")                               # T. İş Bankası A.Ş.
tr.bank("kuveyt türk")["code"]                # '0205'
tr.banks_matching("türkiye")                  # çoklu eşleşmeler liste olarak
tr.validate_iban("TR42 0001 0000 ...")        # mod-97 IBAN doğrulama
tr.bank_from_iban("TR42 0001 0000 ...")       # IBAN'dan banka çözümü (checksum kontrollü)
tr.provinces_matching("ist")                  # autocomplete: [İstanbul]
```

**Node.js**

```javascript
const tr = require('turkiye-data');          // veya: import tr from 'turkiye-data'

tr.province('istanbul').phone_area_codes;     // [212, 216]
tr.districts('adana').length;                 // 15
tr.postalCode('34710').province.name;         // 'İstanbul'
tr.postalCodes({ district: 'kadıköy' });      // ters sorgu: ilçenin kodları
tr.validateIban('TR42 0001 0000 ...');        // mod-97 IBAN doğrulama
tr.bankFromIban('TR42 0001 0000 ...').name;   // 'T.C. Ziraat Bankası A.Ş.'
tr.provincesMatching('ist');                  // autocomplete: [İstanbul]
```

TypeScript tip tanımları (`index.d.ts`) ve ESM desteği pakete dahildir.

## Veri setleri

| Set | Kayıt | Alanlar | Kaynak |
|---|---|---|---|
| İller | 81 | plaka kodu (id), ad, bölge, nüfus, yüzölçümü, rakım, alan kodları, büyükşehir/kıyı, koordinat | turkiye-api 2025 |
| İlçeler | 973 | id, ad, il, nüfus, yüzölçümü | turkiye-api 2025 |
| Mahalleler | 32.254 | id, ad, il, ilçe, nüfus, posta kodu | turkiye-api 2025 |
| Posta kodları | ~2.900 kod | kod → il + ilçe(ler) indeksi | mahalle verisinden türetilmiş |
| Bankalar | 69 | EFT kodu, unvan, tür (mevduat/katılım/yatırım/kalkınma/altyapı) | TCMB Ödeme Sistemleri Katılımcıları (2025) |

## Veri güncelliği ve doğruluk

- İdari veriler `ubeydeozdmr/turkiye-api` (MIT) projesinin 2025 veri setinden `scripts/build_data.py` ile normalize edilmiştir. Upstream güncellendiğinde script yeniden çalıştırılarak yeni sürüm yayınlanır.
- Banka kodları TCMB'nin resmî katılımcı listesinden elle derlenmiştir; liste yılda birkaç kez değişir (yeni katılımlar dipnotlarla duyurulur). Hata görürseniz issue açın — düzeltme aynı gün yayınlanır.
- İdari yapı değişiklikleri (yeni ilçe, mahalle birleşmeleri) resmî kaynaklarda gecikmeli yansıyabilir; kritik uygulamalarda tarihi `_meta` alanından teyit edin.

## Yol haritası

- [x] TypeScript tip tanımları (`index.d.ts`)
- [x] ESM desteği
- [x] IBAN mod-97 doğrulama (`validate_iban` / `validateIban`)
- [x] Ters posta kodu sorgusu ve autocomplete aramaları
- [ ] Vergi daireleri (GİB kod listesi)
- [ ] SGK il/merkez kodları
- [ ] Köyler ve belediyeler (upstream'de mevcut, normalize edilecek)
- [ ] Deno desteği
- [ ] Yıllık versiyonlu veri arşivi (2025, 2026...)

## Katkı

Veri düzeltmeleri için lütfen resmî kaynak linki ile issue/PR açın. Yeni veri seti önerilerinde kaynak lisansının yeniden dağıtıma uygun olması gerekir.

## Lisans ve atıf

Kod ve derleme: MIT. İdari veriler [ubeydeozdmr/turkiye-api](https://github.com/ubeydeozdmr/turkiye-api) (MIT) projesinden türetilmiştir — teşekkürler. Banka kodları kamuya açık TCMB listesinden derlenmiştir.

---

<a name="english"></a>
## English

**turkiye-data** ships Turkey's reference data as offline, zero-dependency packages: 81 provinces (with plate codes, phone area codes, regions, population), 973 districts, 32,000+ neighborhoods with postal codes, a postal-code lookup index, and the official central bank (TCMB) list of bank/EFT codes — including IBAN-to-bank resolution.

Available as raw JSON, a Python package and an npm package with identical APIs. Lookups are Turkish-locale aware (`province('İSTANBUL')` works — no dotted/dotless-İ surprises). Administrative data is normalized from the MIT-licensed turkiye-api project; bank codes are hand-curated from the official TCMB participants list, with sources and retrieval dates documented.

```python
import turkiye_data as tr
tr.province("istanbul")["phone_area_codes"]  # [212, 216]
tr.postal_code("34710")                      # province + district info
tr.bank_from_iban("TR12 0001 0000 ...")      # resolve bank from IBAN
```

License: MIT (code) — data attribution in the section above.

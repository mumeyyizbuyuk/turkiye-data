# turkiye-data

**Türkiye'nin idari ve finansal referans verileri — çevrimdışı, sıfır bağımlılık.**

81 il · 973 ilçe · 32.000+ mahalle · Posta kodları · TCMB banka/EFT kodları

```bash
npm install turkiye-data
```

## Kullanım

```javascript
const tr = require('turkiye-data');          // veya: import tr from 'turkiye-data'

tr.province('istanbul').phone_area_codes;     // [212, 216] — 'İSTANBUL' da çalışır
tr.districts('adana').length;                 // 15
tr.neighborhoods({ province: 'istanbul', district: 'kadıköy' });
tr.postalCode('34710').province.name;         // 'İstanbul'
tr.postalCodes({ district: 'kadıköy' });      // ters sorgu: ilçenin posta kodları
tr.bank('0064').name;                         // 'T. İş Bankası A.Ş.'
tr.validateIban('TR42 0001 0000 ...');        // mod-97 IBAN doğrulama
tr.bankFromIban('TR42 0001 0000 ...').code;   // '0010' (Ziraat)
tr.provincesMatching('ist');                  // autocomplete: [İstanbul]
```

- **Çevrimdışı**: API yok, ağ isteği yok. Veri paketle gelir (~600 KB).
- **Türkçe-duyarlı arama**: İ/ı dönüşümü doğru ele alınır.
- **TypeScript**: tip tanımları (`index.d.ts`) dahildir; CommonJS + ESM.

Dokümantasyon, veri kaynakları ve Python paketi: [github.com/mumeyyizbuyuk/turkiye-data](https://github.com/mumeyyizbuyuk/turkiye-data)

Lisans: MIT. İdari veriler [ubeydeozdmr/turkiye-api](https://github.com/ubeydeozdmr/turkiye-api) (MIT) projesinden türetilmiştir; banka kodları kamuya açık TCMB listesinden derlenmiştir.

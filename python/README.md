# turkiye-data

**Türkiye'nin idari ve finansal referans verileri — çevrimdışı, sıfır bağımlılık.**

81 il · 973 ilçe · 32.000+ mahalle · Posta kodları · TCMB banka/EFT kodları

```bash
pip install turkiye-data
```

## Kullanım

```python
import turkiye_data as tr

tr.province("istanbul")["phone_area_codes"]   # [212, 216] — 'İSTANBUL' da çalışır
tr.province(6)["name"]                        # 'Ankara'
tr.districts(province="adana")                # 15 ilçe
tr.neighborhoods(province="istanbul", district="kadıköy")
tr.postal_code("34710")                       # -> il + ilçe bilgisi
tr.postal_codes(district="kadıköy", province="istanbul")  # ters sorgu
tr.bank("0064")["name"]                       # 'T. İş Bankası A.Ş.'
tr.validate_iban("TR42 0001 0000 ...")        # mod-97 IBAN doğrulama
tr.bank_from_iban("TR42 0001 0000 ...")       # IBAN'dan banka çözümü
tr.provinces_matching("ist")                  # autocomplete: [İstanbul]
```

- **Çevrimdışı**: API yok, ağ isteği yok. Veri paketle gelir (~600 KB).
- **Türkçe-duyarlı arama**: İ/ı dönüşümü doğru ele alınır (`'İSTANBUL'.lower()` tuzağı yok).
- **Sıfır bağımlılık**: yalnızca standart kütüphane; Python ≥ 3.9.

Dokümantasyon, veri kaynakları ve npm paketi: [github.com/mumeyyizbuyuk/turkiye-data](https://github.com/mumeyyizbuyuk/turkiye-data)

Lisans: MIT. İdari veriler [ubeydeozdmr/turkiye-api](https://github.com/ubeydeozdmr/turkiye-api) (MIT) projesinden türetilmiştir; banka kodları kamuya açık TCMB listesinden derlenmiştir.

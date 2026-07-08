"""turkiye-data: Türkiye'nin idari ve finansal referans verileri.

81 il (plaka kodu, alan kodu, bölge, nüfus), 973 ilçe, 32.000+ mahalle
(posta kodlarıyla) ve TCMB banka/EFT kodları — tek pakette, çevrimdışı.

    >>> import turkiye_data as tr
    >>> tr.province("istanbul")["phone_area_codes"]
    [212, 216]
    >>> tr.bank("0064")["name"]
    'T. İş Bankası A.Ş.'
    >>> tr.postal_code("34710")

Not: Dönen listeler her çağrıda yeni oluşturulur; içlerindeki dict'ler ise
paket içi önbellekle paylaşılır — salt-okunur kabul edin, yerinde değiştirmeyin.
"""

from __future__ import annotations

import gzip
import json
from functools import lru_cache
from importlib import resources

__version__ = "0.2.0"

# ---------------------------------------------------------------------------
# Yükleyiciler (lazy + cache)
# ---------------------------------------------------------------------------

def _read(name: str):
    ref = resources.files("turkiye_data").joinpath("data", name)
    raw = ref.read_bytes()
    if name.endswith(".gz"):
        raw = gzip.decompress(raw)
    return json.loads(raw.decode("utf-8"))


@lru_cache(maxsize=None)
def _provinces() -> list[dict]:
    return _read("provinces.json")


@lru_cache(maxsize=None)
def _districts() -> list[dict]:
    return _read("districts.json")


@lru_cache(maxsize=None)
def _all_neighborhoods() -> list[dict]:
    return _read("neighborhoods.json.gz")


@lru_cache(maxsize=None)
def _postal_index() -> dict:
    return _read("postal_codes.json.gz")


@lru_cache(maxsize=None)
def _banks() -> list[dict]:
    return _read("banks.json")["banks"]


# ---------------------------------------------------------------------------
# Toplu erişim
# ---------------------------------------------------------------------------

def provinces() -> list[dict]:
    """81 ilin tam listesi (id = plaka kodu)."""
    return list(_provinces())


def districts(province: int | str | None = None) -> list[dict]:
    """İlçeler; province ile filtrelenebilir (id, ad veya slug)."""
    data = _districts()
    if province is None:
        return list(data)
    pid = _resolve_province_id(province)
    return [d for d in data if d["province_id"] == pid]


def neighborhoods(
    province: int | str | None = None,
    district: int | str | None = None,
) -> list[dict]:
    """Mahalleler; il ve/veya ilçe ile filtrelenebilir."""
    data = _all_neighborhoods()
    if province is None and district is None:
        return list(data)
    if province is not None:
        pid = _resolve_province_id(province)
        data = [n for n in data if n["province_id"] == pid]
    if district is not None:
        if isinstance(district, int):
            data = [n for n in data if n["district_id"] == district]
        else:
            ids = {d["id"] for d in _district_candidates(district, province)}
            data = [n for n in data if n["district_id"] in ids]
    return list(data)


def banks() -> list[dict]:
    """TCMB ödeme sistemleri katılımcıları (EFT kodları)."""
    return list(_banks())


# ---------------------------------------------------------------------------
# Tekil sorgular
# ---------------------------------------------------------------------------

def province(key: int | str) -> dict | None:
    """Plaka kodu, ad veya slug ile il bulur ('istanbul', 34, 'İSTANBUL')."""
    if isinstance(key, int) or (isinstance(key, str) and key.isdigit()):
        pid = int(key)
        return next((p for p in _provinces() if p["id"] == pid), None)
    folded = _tr_fold(key)
    return next(
        (
            p
            for p in _provinces()
            if p["slug"] == folded or _tr_fold(p["name"]) == folded
        ),
        None,
    )


def district(key: int | str, province_key: int | str | None = None) -> dict | None:
    """Ad/slug/id ile ilçe bulur; ad çakışmalarında province_key ile daraltın.

    Aynı ada sahip birden çok ilçe varsa ilki döner; tüm adayları görmek
    için districts_matching() kullanın.
    """
    pool = districts(province_key) if province_key is not None else _districts()
    if isinstance(key, int) or (isinstance(key, str) and key.isdigit()):
        did = int(key)
        return next((d for d in pool if d["id"] == did), None)
    folded = _tr_fold(key)
    return next(
        (d for d in pool if d["slug"] == folded or _tr_fold(d["name"]) == folded),
        None,
    )


def postal_code(code: str | int) -> dict | None:
    """Posta kodundan il/ilçe bilgisi döner.

    Returns:
        {"postal_code", "province": {...}, "districts": [...]} veya None.
    """
    code = str(code).zfill(5)
    entry = _postal_index().get(code)
    if entry is None:
        return None
    prov = province(entry["province_id"])
    dists = [district(d) for d in entry["district_ids"]]
    return {"postal_code": code, "province": prov, "districts": dists}


def postal_codes(
    province: int | str | None = None,
    district: int | str | None = None,
) -> list[dict]:
    """Ters sorgu: il ve/veya ilçeye ait posta kodlarını listeler.

    Returns:
        [{"postal_code", "province_id", "district_ids"}, ...]
    """
    pid = _resolve_province_id(province) if province is not None else None
    dids: set[int] | None = None
    if district is not None:
        if isinstance(district, int):
            dids = {district}
        else:
            dids = {d["id"] for d in _district_candidates(district, province)}
    out = []
    for code, entry in _postal_index().items():
        if pid is not None and entry["province_id"] != pid:
            continue
        if dids is not None and dids.isdisjoint(entry["district_ids"]):
            continue
        out.append(
            {
                "postal_code": code,
                "province_id": entry["province_id"],
                "district_ids": list(entry["district_ids"]),
            }
        )
    return out


def bank(key: str) -> dict | None:
    """EFT kodu ('0064' veya '64') ya da ada göre banka bulur.

    Ad araması tam eşleşme > baştan eşleşme > içeren önceliğiyle çalışır;
    sonuç tekil değilse None döner ('türkiye' gibi çok bankayla eşleşen
    sorgular için banks_matching() kullanın).
    """
    k = str(key).strip()
    if k.isdigit():
        k = k.zfill(4)
        return next((b for b in _banks() if b["code"] == k), None)
    folded = _tr_fold(k)
    names = [(b, _tr_fold(b["name"])) for b in _banks()]
    exact = [b for b, n in names if n == folded]
    if exact:
        return exact[0]
    prefix = [b for b, n in names if n.startswith(folded)]
    if prefix:
        return prefix[0] if len(prefix) == 1 else None
    contains = [b for b, n in names if folded in n]
    return contains[0] if len(contains) == 1 else None


def validate_iban(iban: str) -> bool:
    """TR IBAN'ın biçimini ve mod-97 sağlamasını (ISO 7064) doğrular."""
    v = str(iban).replace(" ", "").replace("-", "").upper()
    if len(v) != 26 or not v.startswith("TR") or not v[2:].isdigit():
        return False
    # İlk 4 karakter sona taşınır, T=29 R=27 dönüşümüyle mod 97 == 1 olmalı.
    return int(v[4:] + "2927" + v[2:4]) % 97 == 1


def bank_from_iban(iban: str) -> dict | None:
    """TR IBAN'dan bankayı çözer (5-9. haneler banka kodudur).

    IBAN mod-97 sağlaması geçmiyorsa None döner.
    """
    if not validate_iban(iban):
        return None
    v = str(iban).replace(" ", "").replace("-", "").upper()
    code = str(int(v[4:9])).zfill(4)
    return bank(code)


# ---------------------------------------------------------------------------
# Arama / otomatik tamamlama
# ---------------------------------------------------------------------------

def provinces_matching(query: str) -> list[dict]:
    """Adı veya slug'ı query ile başlayan illeri listeler ('ist' -> İstanbul)."""
    q = _tr_fold(query)
    if not q:
        return []
    return [
        p
        for p in _provinces()
        if p["slug"].startswith(q) or _tr_fold(p["name"]).startswith(q)
    ]


def districts_matching(query: str, province: int | str | None = None) -> list[dict]:
    """Adı veya slug'ı query ile başlayan ilçeleri listeler; il ile daraltılabilir."""
    q = _tr_fold(query)
    if not q:
        return []
    pool = districts(province) if province is not None else _districts()
    return [
        d
        for d in pool
        if d["slug"].startswith(q) or _tr_fold(d["name"]).startswith(q)
    ]


def banks_matching(query: str) -> list[dict]:
    """Unvanı query'yi içeren tüm bankaları listeler ('türkiye' -> çok sonuç)."""
    q = _tr_fold(query)
    if not q:
        return []
    return [b for b in _banks() if q in _tr_fold(b["name"])]


# ---------------------------------------------------------------------------
# Türkçe-duyarlı normalizasyon
# ---------------------------------------------------------------------------

_TR_MAP = str.maketrans(
    "çğıöşüÇĞİÖŞÜI", "cgiosucgiosui"
)


def _tr_fold(s: str) -> str:
    """Türkçe karakterleri sadeleştirip küçük harfe çevirir.

    Standart lower() Türkçe'de 'I'->'i' dönüşümünü yanlış yapar;
    burada önce harita uygulanır.
    """
    return s.strip().translate(_TR_MAP).lower()


def _resolve_province_id(key: int | str) -> int:
    if isinstance(key, int):
        return key
    if key.isdigit():
        return int(key)
    p = province(key)
    if p is None:
        raise ValueError(f"İl bulunamadı: {key!r}")
    return p["id"]


def _district_candidates(key: str, province_key: int | str | None) -> list[dict]:
    """Ad/slug tam eşleşen ilçeler; province_key verilirse o ille sınırlı."""
    folded = _tr_fold(key)
    pool = districts(province_key) if province_key is not None else _districts()
    return [d for d in pool if d["slug"] == folded or _tr_fold(d["name"]) == folded]


__all__ = [
    "provinces",
    "districts",
    "neighborhoods",
    "banks",
    "province",
    "district",
    "postal_code",
    "postal_codes",
    "bank",
    "bank_from_iban",
    "validate_iban",
    "provinces_matching",
    "districts_matching",
    "banks_matching",
    "__version__",
]

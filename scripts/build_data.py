#!/usr/bin/env python3
"""Upstream kaynaklardan kanonik turkiye-data JSON'larını üretir.

Kaynaklar:
- ubeydeozdmr/turkiye-api (MIT) — il/ilçe/mahalle (datasets/2025)
- TCMB Ödeme Sistemleri Katılımcıları (2025) — banka kodları (elle işlenmiş)

Kullanım:
    python scripts/build_data.py <turkiye-api-repo-yolu>

Çıktılar data/ altına yazılır, ardından python/ ve js/ paketlerine kopyalanır.
"""

from __future__ import annotations

import gzip
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(src: Path, name: str):
    with open(src / "datasets" / "2025" / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def build_provinces(raw: list) -> list:
    out = []
    for p in raw:
        out.append(
            {
                "id": p["id"],  # = plaka kodu
                "name": p["name"],
                "slug": p["slug"],
                "region": p["region"],
                "population": p.get("population"),
                "area_km2": (p.get("area") or {}).get("value"),
                "altitude_m": (p.get("altitude") or {}).get("value"),
                "phone_area_codes": p.get("phoneAreaCodes", []),
                "is_metropolitan": p.get("isMetropolitan", False),
                "is_coastal": p.get("isCoastal", False),
                "coordinates": p.get("coordinates"),
                "district_count": (p.get("stats") or {}).get("districtCount"),
            }
        )
    return sorted(out, key=lambda x: x["id"])


def build_districts(raw: list) -> list:
    out = []
    for d in raw:
        out.append(
            {
                "id": d["id"],
                "name": d["name"],
                "slug": d["slug"],
                "province_id": d["provinceId"],
                "population": d.get("population"),
                "area_km2": (d.get("area") or {}).get("value"),
            }
        )
    return sorted(out, key=lambda x: (x["province_id"], x["slug"]))


def build_neighborhoods(raw: list) -> list:
    out = []
    for n in raw:
        out.append(
            {
                "id": n["id"],
                "name": n["name"],
                "slug": n["slug"],
                "province_id": n["provinceId"],
                "district_id": n["districtId"],
                "population": n.get("population"),
                "postal_code": n.get("postalCode"),
            }
        )
    return sorted(out, key=lambda x: x["id"])


def build_postal_codes(neighborhoods: list) -> dict:
    """posta kodu -> {province_id, district_ids} indeksi."""
    idx: dict[str, dict] = {}
    for n in neighborhoods:
        code = n.get("postal_code")
        if not code:
            continue
        entry = idx.setdefault(
            code, {"province_id": n["province_id"], "district_ids": []}
        )
        if n["district_id"] not in entry["district_ids"]:
            entry["district_ids"].append(n["district_id"])
    return dict(sorted(idx.items()))


def write_json(path: Path, obj, gz: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    if gz:
        with gzip.open(path, "wt", encoding="utf-8", compresslevel=9) as f:
            f.write(payload)
    else:
        path.write_text(payload, encoding="utf-8")
    print(f"  {path.relative_to(ROOT)}  ({path.stat().st_size/1024:.0f} KB)")


def sync_to_packages():
    """Kanonik veriyi Python ve JS paketlerine kopyalar."""
    targets = [
        ROOT / "python" / "src" / "turkiye_data" / "data",
        ROOT / "js" / "data",
    ]
    for t in targets:
        t.mkdir(parents=True, exist_ok=True)
        for f in DATA.iterdir():
            if f.suffix in (".json", ".gz"):
                shutil.copy2(f, t / f.name)
        print(f"  senkronize: {t.relative_to(ROOT)}")


def main():
    if len(sys.argv) != 2:
        sys.exit("Kullanım: python scripts/build_data.py <turkiye-api-repo-yolu>")
    src = Path(sys.argv[1])

    print("Kanonik veri üretiliyor:")
    provinces = build_provinces(load(src, "provinces"))
    districts = build_districts(load(src, "districts"))
    neighborhoods = build_neighborhoods(load(src, "neighborhoods"))
    postal_codes = build_postal_codes(neighborhoods)

    assert len(provinces) == 81, f"81 il bekleniyordu: {len(provinces)}"
    assert len(districts) > 900, f"ilçe sayısı şüpheli: {len(districts)}"

    write_json(DATA / "provinces.json", provinces)
    write_json(DATA / "districts.json", districts)
    write_json(DATA / "neighborhoods.json.gz", neighborhoods, gz=True)
    write_json(DATA / "postal_codes.json.gz", postal_codes, gz=True)

    print("Paketlere kopyalanıyor:")
    sync_to_packages()
    print("Tamam.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Veri tutarlılık kontrolü (CI'da çalışır).

Kontroller:
1. data/ altındaki tüm JSON'lar geçerli ve beklenen kayıt sayılarında.
2. python/ ve js/ paketlerine kopyalanan veriler kanonik data/ ile birebir aynı
   (build_data.py sync'i unutulmamış).
3. Posta kodu indeksi tutarlı: kodlar 5 haneli, il/ilçe referansları geçerli.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MIRRORS = [
    ROOT / "python" / "src" / "turkiye_data" / "data",
    ROOT / "js" / "data",
]
FILES = [
    "provinces.json",
    "districts.json",
    "neighborhoods.json.gz",
    "postal_codes.json.gz",
    "banks.json",
]

errors: list[str] = []


def load(path: Path):
    raw = path.read_bytes()
    if path.suffix == ".gz":
        raw = gzip.decompress(raw)
    return json.loads(raw.decode("utf-8"))


def check_counts():
    provinces = load(DATA / "provinces.json")
    districts = load(DATA / "districts.json")
    neighborhoods = load(DATA / "neighborhoods.json.gz")
    banks = load(DATA / "banks.json")["banks"]
    postal = load(DATA / "postal_codes.json.gz")

    if len(provinces) != 81:
        errors.append(f"81 il bekleniyordu: {len(provinces)}")
    if not 900 < len(districts) < 1100:
        errors.append(f"ilçe sayısı şüpheli: {len(districts)}")
    if len(neighborhoods) < 30000:
        errors.append(f"mahalle sayısı şüpheli: {len(neighborhoods)}")
    if len(banks) < 50:
        errors.append(f"banka sayısı şüpheli: {len(banks)}")

    pids = {p["id"] for p in provinces}
    dids = {d["id"] for d in districts}
    for code, entry in postal.items():
        if len(code) != 5 or not code.isdigit():
            errors.append(f"geçersiz posta kodu: {code!r}")
        if entry["province_id"] not in pids:
            errors.append(f"posta kodu {code}: bilinmeyen il {entry['province_id']}")
        for did in entry["district_ids"]:
            if did not in dids:
                errors.append(f"posta kodu {code}: bilinmeyen ilçe {did}")

    codes = [b["code"] for b in banks]
    if len(codes) != len(set(codes)):
        errors.append("banka kodlarında tekrar var")
    for c in codes:
        if len(c) != 4 or not c.isdigit():
            errors.append(f"geçersiz banka kodu: {c!r}")

    print(f"  sayımlar: {len(provinces)} il, {len(districts)} ilçe, "
          f"{len(neighborhoods)} mahalle, {len(postal)} posta kodu, {len(banks)} banka")


def check_sync():
    for name in FILES:
        canonical = hashlib.sha256((DATA / name).read_bytes()).hexdigest()
        for mirror in MIRRORS:
            target = mirror / name
            if not target.exists():
                errors.append(f"eksik kopya: {target.relative_to(ROOT)}")
                continue
            if hashlib.sha256(target.read_bytes()).hexdigest() != canonical:
                errors.append(
                    f"senkron dışı: {target.relative_to(ROOT)} != data/{name} "
                    "(scripts/build_data.py yeniden çalıştırılmalı)"
                )
    print("  paket kopyaları kanonik veriyle karşılaştırıldı")


def main():
    print("Veri tutarlılık kontrolü:")
    check_counts()
    check_sync()
    if errors:
        print("\nHATALAR:")
        for e in errors:
            print(f"  ✗ {e}")
        sys.exit(1)
    print("✓ Tüm veri kontrolleri geçti")


if __name__ == "__main__":
    main()

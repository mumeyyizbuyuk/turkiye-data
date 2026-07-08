import pytest

import turkiye_data as tr


class TestProvinces:
    def test_81_provinces(self):
        assert len(tr.provinces()) == 81

    def test_lookup_by_plate_code(self):
        assert tr.province(34)["name"] == "İstanbul"
        assert tr.province("06")["name"] == "Ankara"

    def test_lookup_turkish_insensitive(self):
        # 'İSTANBUL'.lower() Python'da 'i̇stanbul' üretir — klasik tuzak
        for key in ["istanbul", "İstanbul", "İSTANBUL", "ISTANBUL"]:
            p = tr.province(key)
            assert p is not None and p["id"] == 34, key

    def test_area_codes(self):
        assert set(tr.province("istanbul")["phone_area_codes"]) == {212, 216}

    def test_metropolitan_count(self):
        assert sum(1 for p in tr.provinces() if p["is_metropolitan"]) == 30

    def test_unknown_returns_none(self):
        assert tr.province("atlantis") is None


class TestDistricts:
    def test_total_count(self):
        assert len(tr.districts()) == 973

    def test_filter_by_province(self):
        adana = tr.districts(province="adana")
        assert len(adana) == 15
        assert all(d["province_id"] == 1 for d in adana)

    def test_lookup_with_province_scope(self):
        d = tr.district("kadıköy", province_key="istanbul")
        assert d is not None and d["province_id"] == 34


class TestNeighborhoods:
    def test_bulk_load(self):
        assert len(tr.neighborhoods()) > 30000

    def test_filter_chain(self):
        n = tr.neighborhoods(province="istanbul", district="kadıköy")
        assert len(n) > 10
        assert all(x["province_id"] == 34 for x in n)

    def test_has_postal_codes(self):
        sample = tr.neighborhoods(province=34)[0]
        assert "postal_code" in sample


class TestPostalCodes:
    def test_lookup(self):
        hit = tr.postal_code("34710")  # Kadıköy bölgesi
        assert hit is not None
        assert hit["province"]["id"] == 34

    def test_int_input_padded(self):
        # 01xxx kodları int verildiğinde başındaki sıfır korunmalı
        hit = tr.postal_code(1722)
        assert hit is not None and hit["province"]["id"] == 1

    def test_unknown(self):
        assert tr.postal_code("00000") is None

    def test_reverse_by_district(self):
        codes = tr.postal_codes(province="istanbul", district="kadıköy")
        assert len(codes) > 0
        assert all(c["province_id"] == 34 for c in codes)
        assert any(c["postal_code"] == "34710" for c in codes)

    def test_reverse_by_province(self):
        codes = tr.postal_codes(province="adana")
        assert len(codes) > 10
        assert all(c["province_id"] == 1 for c in codes)


class TestBanks:
    def test_known_codes(self):
        assert tr.bank("0064")["name"].startswith("T. İş Bankası")
        assert tr.bank("64")["code"] == "0064"
        assert tr.bank("0010")["name"].startswith("T.C. Ziraat")

    def test_lookup_by_name(self):
        assert tr.bank("kuveyt türk")["code"] == "0205"

    def test_ambiguous_name_returns_none(self):
        # 'türkiye' birden çok banka unvanında geçer — sessiz ilk-eşleşme yerine None
        assert tr.bank("türkiye") is None
        assert tr.bank("banka") is None

    def test_banks_matching_lists_all(self):
        assert len(tr.banks_matching("türkiye")) == 2
        assert len(tr.banks_matching("banka")) > 30
        assert len(tr.banks_matching("kuveyt")) == 1
        assert tr.banks_matching("") == []

    def test_type_classification(self):
        assert tr.bank("0205")["type"] == "katilim"
        assert tr.bank("0014")["type"] == "kalkinma"


class TestIban:
    def test_validate_iban(self):
        assert tr.validate_iban("TR42 0001 0000 0000 0000 0000 01") is True
        assert tr.validate_iban("TR12 0001 0000 0000 0000 0000 01") is False  # yanlış checksum
        assert tr.validate_iban("DE89370400440532013000") is False
        assert tr.validate_iban("TR42") is False

    def test_bank_from_iban(self):
        # IBAN'da banka alanı 5 hane (00010), TCMB kodu 4 hane (0010)
        assert tr.bank_from_iban("TR42 0001 0000 0000 0000 0000 01")["code"] == "0010"
        assert tr.bank_from_iban("TR95 0006 4000 0000 0000 0000 02")["code"] == "0064"

    def test_invalid_checksum_returns_none(self):
        assert tr.bank_from_iban("TR12 0001 0000 0000 0000 0000 01") is None

    def test_invalid_iban(self):
        assert tr.bank_from_iban("DE89370400440532013000") is None


class TestMatching:
    def test_provinces_matching(self):
        assert any(p["id"] == 34 for p in tr.provinces_matching("ist"))
        assert any(p["id"] == 34 for p in tr.provinces_matching("İST"))
        assert tr.provinces_matching("") == []

    def test_districts_matching(self):
        assert any(d["slug"] == "kadikoy" for d in tr.districts_matching("kadı"))
        scoped = tr.districts_matching("kadı", province="istanbul")
        assert all(d["province_id"] == 34 for d in scoped)


class TestCacheIsolation:
    def test_mutating_returned_list_does_not_corrupt_cache(self):
        tr.provinces().append({"id": 999})
        assert len(tr.provinces()) == 81
        tr.banks().pop()
        assert tr.bank("0064") is not None
        tr.districts().clear()
        assert len(tr.districts()) == 973

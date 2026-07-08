/**
 * turkiye-data: Türkiye'nin idari ve finansal referans verileri.
 * 81 il, 973 ilçe, 32.000+ mahalle (posta kodlu), TCMB banka/EFT kodları.
 *
 *   const tr = require('turkiye-data');
 *   tr.province('istanbul').phone_area_codes  // [212, 216]
 *   tr.bank('0064').name                      // 'T. İş Bankası A.Ş.'
 *
 * Dönen diziler her çağrıda yeni oluşturulur; içlerindeki nesneler paket içi
 * önbellekle paylaşılır — salt-okunur kabul edin, yerinde değiştirmeyin.
 */

'use strict';

const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const DATA_DIR = path.join(__dirname, 'data');
const cache = new Map();

function read(name) {
  if (cache.has(name)) return cache.get(name);
  let buf = fs.readFileSync(path.join(DATA_DIR, name));
  if (name.endsWith('.gz')) buf = zlib.gunzipSync(buf);
  const obj = JSON.parse(buf.toString('utf-8'));
  cache.set(name, obj);
  return obj;
}

// Türkçe-duyarlı normalizasyon: 'İ'.toLowerCase() sorunlarını baypas eder.
const TR_MAP = { ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u',
                 Ç: 'c', Ğ: 'g', İ: 'i', Ö: 'o', Ş: 's', Ü: 'u', I: 'i' };
function trFold(s) {
  return String(s).trim().replace(/[çğıöşüÇĞİÖŞÜI]/g, (c) => TR_MAP[c]).toLowerCase();
}

// --- toplu erişim -----------------------------------------------------------

function provinces() { return read('provinces.json').slice(); }

function districts(province) {
  const all = read('districts.json');
  if (province == null) return all.slice();
  const pid = resolveProvinceId(province);
  return all.filter((d) => d.province_id === pid);
}

function neighborhoods(opts = {}) {
  let data = read('neighborhoods.json.gz');
  if (opts.province == null && opts.district == null) return data.slice();
  if (opts.province != null) {
    const pid = resolveProvinceId(opts.province);
    data = data.filter((n) => n.province_id === pid);
  }
  if (opts.district != null) {
    if (typeof opts.district === 'number') {
      data = data.filter((n) => n.district_id === opts.district);
    } else {
      const ids = new Set(districtCandidates(opts.district, opts.province).map((d) => d.id));
      data = data.filter((n) => ids.has(n.district_id));
    }
  }
  return data.slice();
}

function banks() { return read('banks.json').banks.slice(); }

// --- tekil sorgular ----------------------------------------------------------

function province(key) {
  if (typeof key === 'number' || /^\d+$/.test(key)) {
    const pid = Number(key);
    return read('provinces.json').find((p) => p.id === pid) || null;
  }
  const folded = trFold(key);
  return read('provinces.json')
    .find((p) => p.slug === folded || trFold(p.name) === folded) || null;
}

/**
 * Ad/slug/id ile ilçe bulur; ad çakışmalarında provinceKey ile daraltın.
 * Aynı ada sahip birden çok ilçe varsa ilki döner; tüm adayları görmek için
 * districtsMatching() kullanın.
 */
function district(key, provinceKey) {
  const pool = provinceKey != null ? districts(provinceKey) : read('districts.json');
  if (typeof key === 'number' || /^\d+$/.test(key)) {
    const did = Number(key);
    return pool.find((d) => d.id === did) || null;
  }
  const folded = trFold(key);
  return pool.find((d) => d.slug === folded || trFold(d.name) === folded) || null;
}

function postalCode(code) {
  const c = String(code).padStart(5, '0');
  const entry = read('postal_codes.json.gz')[c];
  if (!entry) return null;
  return {
    postal_code: c,
    province: province(entry.province_id),
    districts: entry.district_ids.map((id) => district(id)),
  };
}

/**
 * Ters sorgu: il ve/veya ilçeye ait posta kodlarını listeler.
 * Dönüş: [{postal_code, province_id, district_ids}, ...]
 */
function postalCodes(opts = {}) {
  const index = read('postal_codes.json.gz');
  const pid = opts.province != null ? resolveProvinceId(opts.province) : null;
  let dids = null;
  if (opts.district != null) {
    if (typeof opts.district === 'number') {
      dids = new Set([opts.district]);
    } else {
      dids = new Set(districtCandidates(opts.district, opts.province).map((d) => d.id));
    }
  }
  const out = [];
  for (const [code, entry] of Object.entries(index)) {
    if (pid != null && entry.province_id !== pid) continue;
    if (dids != null && !entry.district_ids.some((id) => dids.has(id))) continue;
    out.push({
      postal_code: code,
      province_id: entry.province_id,
      district_ids: entry.district_ids.slice(),
    });
  }
  return out;
}

/**
 * EFT kodu ('0064' veya '64') ya da ada göre banka bulur.
 * Ad araması tam eşleşme > baştan eşleşme > içeren önceliğiyle çalışır;
 * sonuç tekil değilse null döner ('türkiye' gibi çok bankayla eşleşen
 * sorgular için banksMatching() kullanın).
 */
function bank(key) {
  const k = String(key).trim();
  if (/^\d+$/.test(k)) {
    const code = k.padStart(4, '0');
    return read('banks.json').banks.find((b) => b.code === code) || null;
  }
  const folded = trFold(k);
  const names = read('banks.json').banks.map((b) => [b, trFold(b.name)]);
  const exact = names.filter(([, n]) => n === folded);
  if (exact.length) return exact[0][0];
  const prefix = names.filter(([, n]) => n.startsWith(folded));
  if (prefix.length) return prefix.length === 1 ? prefix[0][0] : null;
  const contains = names.filter(([, n]) => n.includes(folded));
  return contains.length === 1 ? contains[0][0] : null;
}

/** TR IBAN'ın biçimini ve mod-97 sağlamasını (ISO 7064) doğrular. */
function validateIban(iban) {
  const v = String(iban).replace(/[\s\-]/g, '').toUpperCase();
  if (v.length !== 26 || !v.startsWith('TR') || !/^\d{24}$/.test(v.slice(2))) return false;
  // İlk 4 karakter sona taşınır, T=29 R=27 dönüşümüyle mod 97 == 1 olmalı.
  const rearranged = v.slice(4) + '2927' + v.slice(2, 4);
  let rem = 0;
  for (const ch of rearranged) rem = (rem * 10 + (ch.charCodeAt(0) - 48)) % 97;
  return rem === 1;
}

/**
 * TR IBAN'dan bankayı çözer (5-9. haneler banka kodudur).
 * IBAN mod-97 sağlaması geçmiyorsa null döner.
 */
function bankFromIban(iban) {
  if (!validateIban(iban)) return null;
  const v = String(iban).replace(/[\s\-]/g, '').toUpperCase();
  const code = String(Number(v.slice(4, 9))).padStart(4, '0');
  return bank(code);
}

// --- arama / otomatik tamamlama ----------------------------------------------

/** Adı veya slug'ı query ile başlayan illeri listeler ('ist' -> İstanbul). */
function provincesMatching(query) {
  const q = trFold(query);
  if (!q) return [];
  return read('provinces.json')
    .filter((p) => p.slug.startsWith(q) || trFold(p.name).startsWith(q));
}

/** Adı veya slug'ı query ile başlayan ilçeleri listeler; il ile daraltılabilir. */
function districtsMatching(query, province) {
  const q = trFold(query);
  if (!q) return [];
  const pool = province != null ? districts(province) : read('districts.json');
  return pool.filter((d) => d.slug.startsWith(q) || trFold(d.name).startsWith(q));
}

/** Unvanı query'yi içeren tüm bankaları listeler ('türkiye' -> çok sonuç). */
function banksMatching(query) {
  const q = trFold(query);
  if (!q) return [];
  return read('banks.json').banks.filter((b) => trFold(b.name).includes(q));
}

// --- yardımcılar --------------------------------------------------------------

function resolveProvinceId(key) {
  if (typeof key === 'number') return key;
  if (/^\d+$/.test(key)) return Number(key);
  const p = province(key);
  if (!p) throw new Error(`İl bulunamadı: ${key}`);
  return p.id;
}

// Ad/slug tam eşleşen ilçeler; provinceKey verilirse o ille sınırlı.
function districtCandidates(key, provinceKey) {
  const folded = trFold(key);
  const pool = provinceKey != null ? districts(provinceKey) : read('districts.json');
  return pool.filter((d) => d.slug === folded || trFold(d.name) === folded);
}

module.exports = {
  provinces, districts, neighborhoods, banks,
  province, district, postalCode, postalCodes,
  bank, bankFromIban, validateIban,
  provincesMatching, districtsMatching, banksMatching,
};

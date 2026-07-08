/**
 * turkiye-data — Türkiye'nin idari ve finansal referans verileri.
 * Dönen diziler her çağrıda yenidir; içlerindeki nesneler paket önbelleğiyle
 * paylaşılır — salt-okunur kabul edin.
 */

export interface Province {
  /** Plaka kodu (1-81). */
  id: number;
  name: string;
  slug: string;
  region: { tr: string; en: string };
  population: number | null;
  area_km2: number | null;
  altitude_m: number | null;
  phone_area_codes: number[];
  is_metropolitan: boolean;
  is_coastal: boolean;
  coordinates: { latitude: number; longitude: number } | null;
  district_count: number | null;
}

export interface District {
  id: number;
  name: string;
  slug: string;
  province_id: number;
  population: number | null;
  area_km2: number | null;
}

export interface Neighborhood {
  id: number;
  name: string;
  slug: string;
  province_id: number;
  district_id: number;
  population: number | null;
  postal_code: string | null;
}

export interface Bank {
  /** 4 haneli TCMB EFT/katılımcı kodu, örn. '0064'. */
  code: string;
  name: string;
  /** 'mevduat' | 'katilim' | 'yatirim' | 'kalkinma' | 'merkez' | 'altyapi' vb. */
  type: string;
}

export interface PostalCodeResult {
  postal_code: string;
  province: Province | null;
  districts: (District | null)[];
}

export interface PostalCodeEntry {
  postal_code: string;
  province_id: number;
  district_ids: number[];
}

/** İl anahtarı: plaka kodu (34 veya '34'), ad ('İstanbul') veya slug ('istanbul'). */
export type ProvinceKey = number | string;
/** İlçe anahtarı: id, ad veya slug. */
export type DistrictKey = number | string;

/** 81 ilin tam listesi (id = plaka kodu). */
export function provinces(): Province[];
/** İlçeler; province ile filtrelenebilir (id, ad veya slug). */
export function districts(province?: ProvinceKey): District[];
/** Mahalleler; il ve/veya ilçe ile filtrelenebilir. */
export function neighborhoods(opts?: {
  province?: ProvinceKey;
  district?: DistrictKey;
}): Neighborhood[];
/** TCMB ödeme sistemleri katılımcıları (EFT kodları). */
export function banks(): Bank[];

/** Plaka kodu, ad veya slug ile il bulur ('istanbul', 34, 'İSTANBUL'). */
export function province(key: ProvinceKey): Province | null;
/**
 * Ad/slug/id ile ilçe bulur; ad çakışmalarında provinceKey ile daraltın.
 * Çoklu eşleşmede ilki döner — tüm adaylar için districtsMatching().
 */
export function district(key: DistrictKey, provinceKey?: ProvinceKey): District | null;
/** Posta kodundan il/ilçe bilgisi döner. */
export function postalCode(code: string | number): PostalCodeResult | null;
/** Ters sorgu: il ve/veya ilçeye ait posta kodlarını listeler. */
export function postalCodes(opts?: {
  province?: ProvinceKey;
  district?: DistrictKey;
}): PostalCodeEntry[];
/**
 * EFT kodu ('0064' veya '64') ya da ada göre banka bulur.
 * Ad araması tam > baştan > içeren önceliğiyle; tekil değilse null.
 */
export function bank(key: string | number): Bank | null;
/** TR IBAN'dan bankayı çözer; mod-97 sağlaması geçmiyorsa null. */
export function bankFromIban(iban: string): Bank | null;
/** TR IBAN'ın biçimini ve mod-97 sağlamasını (ISO 7064) doğrular. */
export function validateIban(iban: string): boolean;

/** Adı veya slug'ı query ile başlayan iller ('ist' -> İstanbul). */
export function provincesMatching(query: string): Province[];
/** Adı veya slug'ı query ile başlayan ilçeler; il ile daraltılabilir. */
export function districtsMatching(query: string, province?: ProvinceKey): District[];
/** Unvanı query'yi içeren tüm bankalar ('türkiye' -> çok sonuç). */
export function banksMatching(query: string): Bank[];

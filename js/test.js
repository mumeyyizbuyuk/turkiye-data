const assert = require('assert');
const tr = require('./index.js');

// --- iller -------------------------------------------------------------------
assert.strictEqual(tr.provinces().length, 81);
assert.strictEqual(tr.province(34).name, 'İstanbul');
assert.strictEqual(tr.province('İSTANBUL').id, 34);   // Türkçe İ tuzağı
assert.strictEqual(tr.province('ISTANBUL').id, 34);
assert.deepStrictEqual(tr.province('istanbul').phone_area_codes, [212, 216]);

// --- ilçe & mahalle ------------------------------------------------------------
assert.strictEqual(tr.districts().length, 973);
assert.strictEqual(tr.districts('adana').length, 15);
assert.strictEqual(tr.district('kadıköy', 'istanbul').province_id, 34);
assert.ok(tr.neighborhoods({ province: 'istanbul', district: 'kadıköy' }).length > 10);

// --- posta kodları -------------------------------------------------------------
assert.strictEqual(tr.postalCode('34710').province.id, 34);
assert.strictEqual(tr.postalCode(1722).province.id, 1); // baştaki sıfır korunmalı
assert.strictEqual(tr.postalCode('00000'), null);

// ters sorgu
const kadikoyCodes = tr.postalCodes({ province: 'istanbul', district: 'kadıköy' });
assert.ok(kadikoyCodes.length > 0);
assert.ok(kadikoyCodes.every((c) => c.province_id === 34));
assert.ok(kadikoyCodes.some((c) => c.postal_code === '34710'));
assert.ok(tr.postalCodes({ province: 'adana' }).length > 10);

// --- bankalar -------------------------------------------------------------------
assert.ok(tr.bank('0064').name.startsWith('T. İş Bankası'));
assert.strictEqual(tr.bank('kuveyt türk').code, '0205');
assert.strictEqual(tr.bank('türkiye'), null);          // 2 banka eşleşir -> null
assert.strictEqual(tr.banksMatching('türkiye').length, 2); // liste için banksMatching
assert.ok(tr.banksMatching('banka').length > 30);
assert.strictEqual(tr.banksMatching('kuveyt').length, 1);

// --- IBAN ------------------------------------------------------------------------
assert.strictEqual(tr.validateIban('TR42 0001 0000 0000 0000 0000 01'), true);
assert.strictEqual(tr.validateIban('TR12 0001 0000 0000 0000 0000 01'), false); // yanlış checksum
assert.strictEqual(tr.validateIban('DE89370400440532013000'), false);
assert.strictEqual(tr.bankFromIban('TR42 0001 0000 0000 0000 0000 01').code, '0010'); // Ziraat
assert.strictEqual(tr.bankFromIban('TR95 0006 4000 0000 0000 0000 02').code, '0064'); // İş Bankası
assert.strictEqual(tr.bankFromIban('TR12 0001 0000 0000 0000 0000 01'), null); // checksum hatası
assert.strictEqual(tr.bankFromIban('DE89370400440532013000'), null);

// --- arama / autocomplete ---------------------------------------------------------
assert.ok(tr.provincesMatching('ist').some((p) => p.id === 34));
assert.ok(tr.provincesMatching('İST').some((p) => p.id === 34));
assert.strictEqual(tr.provincesMatching('').length, 0);
assert.ok(tr.districtsMatching('kadı').some((d) => d.slug === 'kadikoy'));
assert.ok(tr.districtsMatching('kadı', 'istanbul').every((d) => d.province_id === 34));

// --- önbellek izolasyonu ------------------------------------------------------------
tr.provinces().push({ id: 999 });
assert.strictEqual(tr.provinces().length, 81);
const bankCount = tr.banks().length;
tr.banks().pop();
assert.strictEqual(tr.banks().length, bankCount);
assert.ok(tr.bank('0064') !== null);

console.log('✓ Tüm JS testleri geçti');

// ESM sarmalayıcı — CommonJS çekirdeğini adlandırılmış export'larla sunar.
import mod from './index.js';

export default mod;
export const {
  provinces, districts, neighborhoods, banks,
  province, district, postalCode, postalCodes,
  bank, bankFromIban, validateIban,
  provincesMatching, districtsMatching, banksMatching,
} = mod;

#pragma once
/* Provide both hooks in the board port. No silent no-op fallback.
 * pmic: new = (old & ~(mask << shift)) | (value << shift)
 * rt5081: new = (old & ~mask) | value
 * Supply the power operations in the order recorded in the LK.
 */
void panel_pmic_write(unsigned reg, unsigned value, unsigned mask, unsigned shift);
void panel_rt5081_update(unsigned reg, unsigned value, unsigned mask);

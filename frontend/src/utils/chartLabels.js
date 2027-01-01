export const HOUR_TICKS = Array.from({ length: 24 }, (_, hour) => hour);

export const MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export function monthLabel(value) {
  const index = Number(value) - 1;
  return MONTH_NAMES[index] || String(value);
}

export function formatHoldoutTick(value) {
  if (!value) return '';
  const text = String(value);
  return text.length >= 13 ? text.slice(5, 13) : text;
}

export function formatINR(amount) {
  if (amount === null || amount === undefined) return "Not disclosed";
  return `INR ${(Number(amount) / 100000).toFixed(1)}L`;
}

export function formatPercent(value) {
  if (value === null || value === undefined) return "0%";
  return `${Number(value).toFixed(1)}%`;
}

export function formatShortDate(isoDate) {
  if (!isoDate) return "--";
  return new Date(isoDate).toLocaleDateString();
}

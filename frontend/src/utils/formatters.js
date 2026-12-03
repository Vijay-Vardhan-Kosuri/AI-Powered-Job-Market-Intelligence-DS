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

export function truncateText(text, maxLength = 120) {
  if (!text || text.length <= maxLength) return text || "";
  return `${text.slice(0, maxLength).trim()}...`;
}

export function getInitials(fullName) {
  const parts = (fullName || "").trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return "CS";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

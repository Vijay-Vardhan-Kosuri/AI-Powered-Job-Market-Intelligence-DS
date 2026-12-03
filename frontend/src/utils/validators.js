export function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test((email || "").trim());
}

export function validatePasswordStrength(password) {
  if (!password || password.length < 8) return "Password must be at least 8 characters.";
  return "";
}

export function validateResumeFile(file) {
  if (!file) return "Please select a file.";
  const name = (file.name || "").toLowerCase();
  if (!name.endsWith(".pdf") && !name.endsWith(".docx")) {
    return "Only PDF and DOCX files are supported.";
  }
  if (file.size > 5 * 1024 * 1024) {
    return "File size must be 5 MB or less.";
  }
  return "";
}

export const ROLE_LABELS = {
  super_admin: "Super Admin",
  platform_admin: "Platform Admin",
  institution_admin: "Institution Admin",
  career_counselor: "Career Counselor",
  recruiter: "Recruiter / Employer",
  market_analyst: "Market Intelligence Analyst",
  candidate: "Student / Candidate",
};

export function formatRoleName(roleCode) {
  return ROLE_LABELS[roleCode] || "User";
}

export function isAdminRole(roleCode) {
  return roleCode === "super_admin" || roleCode === "platform_admin";
}

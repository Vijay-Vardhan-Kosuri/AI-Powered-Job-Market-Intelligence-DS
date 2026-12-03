import api from "./api";

export const adminService = {
  getUsers: (params) => api.get("/admin/users/", { params }),
  getRbacMatrix: () => api.get("/admin/rbac/"),
  getAnalytics: () => api.get("/admin/analytics/"),
  getAuditLogs: () => api.get("/admin/audit-logs/"),
  getSecuritySummary: () => api.get("/admin/security/"),
};

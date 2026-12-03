import api from "./api";

export const candidateService = {
  getDashboard: () => api.get("/candidate/dashboard/"),
  getProfile: () => api.get("/candidate/profile/"),
  updateProfile: (payload) => api.patch("/candidate/profile/", payload),
  getRecommendations: () => api.get("/recommendations/"),
  getSkillGap: (roleId) => api.get("/skill-gap/", { params: roleId ? { role_id: roleId } : {} }),
  getLearningPath: (roleId) => api.get("/learning-paths/", { params: roleId ? { role_id: roleId } : {} }),
};

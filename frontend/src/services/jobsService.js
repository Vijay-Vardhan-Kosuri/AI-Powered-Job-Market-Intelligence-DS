import api from "./api";

export const jobsService = {
  searchJobs: (params) => api.get("/public/jobs/", { params }),
  getJobRoles: (params) => api.get("/public/job-roles/", { params }),
  toggleSaveJob: (jobId) => api.post(`/saved-jobs/${jobId}/`),
  applyToJob: (jobId, coverNote = "") => api.post(`/jobs/${jobId}/apply/`, { cover_note: coverNote }),
  getApplications: () => api.get("/applications/"),
};

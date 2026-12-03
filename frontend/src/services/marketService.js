import api from "./api";

export const marketService = {
  getOverview: (params) => api.get("/public/market-intelligence/", { params }),
  getDatasets: () => api.get("/market/datasets/"),
  runClustering: (nClusters = 5) => api.post("/market/datasets/", { action: "run_clustering", n_clusters: nClusters }),
};

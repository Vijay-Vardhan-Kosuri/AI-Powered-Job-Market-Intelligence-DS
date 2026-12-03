import React from "react";
import StatusBadge from "../../components/ui/StatusBadge";

const STATUS_TONE = {
  applied: "info",
  under_review: "info",
  shortlisted: "success",
  interview: "success",
  offered: "success",
  rejected: "danger",
  withdrawn: "neutral",
};

export default function ApplicationStatusPill({ status }) {
  const label = (status || "applied").replace(/_/g, " ");
  return <StatusBadge label={label} tone={STATUS_TONE[status] || "neutral"} />;
}

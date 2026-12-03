import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import ApplicationStatusPill from "../features/jobs/ApplicationStatusPill";
import DatasetMetaBanner from "../features/market/DatasetMetaBanner";
import ActiveFiltersBar from "../features/jobs/ActiveFiltersBar";
import ClusterInsightCard from "../features/market/ClusterInsightCard";
import ConsentToggleRow from "../features/candidate/ConsentToggleRow";

describe("Domain Feature Components", () => {
  it("renders ApplicationStatusPill, DatasetMetaBanner, and ActiveFiltersBar", () => {
    const onClear = vi.fn();
    render(
      <div>
        <ApplicationStatusPill status="under_review" />
        <DatasetMetaBanner meta={{ name: "Sample 2026", period: "May-Oct 2026", is_sample_data: true }} />
        <ActiveFiltersBar filters={{ q: "Python", sort: "date" }} onClearKey={onClear} />
      </div>
    );
    expect(screen.getByText("under review")).toBeInTheDocument();
    expect(screen.getByText("Labeled Sample Dataset")).toBeInTheDocument();
    fireEvent.click(screen.getByText(/q: Python/i));
    expect(onClear).toHaveBeenCalledWith("q");
  });

  it("renders ClusterInsightCard and ConsentToggleRow", () => {
    const onToggle = vi.fn();
    render(
      <div>
        <ClusterInsightCard cluster={{ cluster_label: "Data & BI Track", size_count: 12, summary_text: "Analytics track", top_skills: ["SQL", "Power BI"] }} />
        <ConsentToggleRow title="Search Visibility" description="Allow discovery" enabled={true} onToggle={onToggle} />
      </div>
    );
    expect(screen.getByText("Data & BI Track")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Enabled" }));
    expect(onToggle).toHaveBeenCalled();
  });
});

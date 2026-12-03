import React from "react";
import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import StatusBadge from "../components/ui/StatusBadge";
import EmptyState from "../components/ui/EmptyState";
import ProgressBar from "../components/ui/ProgressBar";
import SkillChip from "../components/ui/SkillChip";
import CompatibilityBreakdownCard from "../features/recommendations/CompatibilityBreakdownCard";

describe("Reusable UI & Recommendation Components", () => {
  it("renders StatusBadge, EmptyState, ProgressBar, and SkillChip", () => {
    render(
      <div>
        <StatusBadge label="Shortlisted" tone="success" />
        <EmptyState title="No Applications" description="Apply to jobs to track status." />
        <ProgressBar value={82} label="Readiness" />
        <SkillChip name="Python" variant="matched" />
      </div>
    );
    expect(screen.getByText("Shortlisted")).toBeInTheDocument();
    expect(screen.getByText("No Applications")).toBeInTheDocument();
    expect(screen.getByText("82%")).toBeInTheDocument();
    expect(screen.getByText("Python")).toBeInTheDocument();
  });

  it("renders CompatibilityBreakdownCard with matched and missing skills", () => {
    render(
      <CompatibilityBreakdownCard
        recommendation={{
          role_title: "Data Analyst",
          compatibility_score: 85,
          matched_skills: ["Python", "SQL"],
          missing_required_skills: ["Power BI"],
        }}
      />
    );
    expect(screen.getByText("Data Analyst")).toBeInTheDocument();
    expect(screen.getByText("85%")).toBeInTheDocument();
    expect(screen.getByText("Power BI")).toBeInTheDocument();
  });
});

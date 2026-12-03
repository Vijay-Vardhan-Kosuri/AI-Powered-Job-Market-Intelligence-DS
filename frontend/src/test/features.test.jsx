import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import ApplicationStatusPill from "../features/jobs/ApplicationStatusPill";
import DatasetMetaBanner from "../features/market/DatasetMetaBanner";
import ActiveFiltersBar from "../features/jobs/ActiveFiltersBar";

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
});

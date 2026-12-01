import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "../App";
import api from "../services/api";

vi.mock("../services/api", () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
  },
}));

describe("CareerScope Frontend Suite", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
    api.get.mockResolvedValue({
      data: {
        stats: { active_jobs: 54, job_roles: 32, standardized_skills: 105 },
        trending_searches: ["Data Analyst", "Python Developer"],
        popular_categories: [{ category: "Data & Analytics", count: 12 }],
        trending_skills: ["Python", "SQL"],
        recent_jobs: [],
      },
    });
  });

  it("renders public homepage hero and navigation links", async () => {
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>
    );

    expect(screen.getByText("Find the right career. Build the skills to get there.")).toBeInTheDocument();
    expect(screen.getAllByText("Find Jobs").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Explore Careers").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Career Insights").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Skill Trends").length).toBeGreaterThan(0);
    expect(screen.getAllByText("For Employers").length).toBeGreaterThan(0);
    await waitFor(() => expect(api.get).toHaveBeenCalledWith("/public/overview/"));
  });

  it("redirects unauthenticated user away from protected dashboard to login", () => {
    render(
      <MemoryRouter initialEntries={["/dashboard/candidate"]}>
        <App />
      </MemoryRouter>
    );

    expect(screen.getByText("Sign In to CareerScope")).toBeInTheDocument();
  });

  it("validates registration password length before submission", async () => {
    render(
      <MemoryRouter initialEntries={["/register"]}>
        <App />
      </MemoryRouter>
    );

    const inputs = document.querySelectorAll("input");
    fireEvent.change(inputs[0], { target: { value: "Test Candidate" } });
    fireEvent.change(inputs[1], { target: { value: "cand@test.com" } });
    fireEvent.change(inputs[2], { target: { value: "short" } });
    fireEvent.click(screen.getByRole("button", { name: /Get Started/i }));

    expect(await screen.findByText(/Password must be at least 8 characters long/i)).toBeInTheDocument();
    expect(api.post).not.toHaveBeenCalled();
  });

  it("renders role-specific candidate dashboard navigation when authenticated", async () => {
    localStorage.setItem("cs_access_token", "fake-jwt");
    api.get.mockImplementation((url) => {
      if (url === "/auth/me/") {
        return Promise.resolve({
          data: {
            id: 1,
            email: "candidate1@careerscope.demo",
            full_name: "Aarav Sharma",
            primary_role_code: "candidate",
            initials: "AS",
            is_super_admin: false,
          },
        });
      }
      if (url === "/notifications/") return Promise.resolve({ data: [] });
      if (url === "/candidate/dashboard/") {
        return Promise.resolve({
          data: {
            profile_completion_pct: 85,
            resume_analysis_status: "Analyzed",
            total_extracted_skills: 9,
            recommended_roles_count: 5,
            average_job_compatibility: 78.5,
            missing_skills_count: 2,
            missing_skills: ["Power BI", "Statistics"],
            saved_jobs_count: 3,
            applied_jobs_count: 1,
            career_readiness_score: 79.2,
            top_recommended_roles: [],
          },
        });
      }
      return Promise.resolve({ data: [] });
    });

    render(
      <MemoryRouter initialEntries={["/dashboard/candidate"]}>
        <App />
      </MemoryRouter>
    );

    expect(await screen.findByText("Resume Analysis")).toBeInTheDocument();
    expect(screen.getByText("Skill Gap Analysis")).toBeInTheDocument();
    expect(screen.getByText("Learning Paths")).toBeInTheDocument();
    expect(screen.getByText(/Career Readiness Score: 79.2%/i)).toBeInTheDocument();
  });
});

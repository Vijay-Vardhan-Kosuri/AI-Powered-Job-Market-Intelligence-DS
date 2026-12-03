import { describe, expect, it } from "vitest";
import { formatINR, formatPercent, getInitials, truncateText } from "../utils/formatters";
import { isValidEmail, validatePasswordStrength, validateResumeFile } from "../utils/validators";
import { formatRoleName, isAdminRole } from "../utils/roles";

describe("Frontend Utilities", () => {
  it("formats INR salaries, percentages, text, and initials", () => {
    expect(formatINR(850000)).toBe("INR 8.5L");
    expect(formatPercent(79.23)).toBe("79.2%");
    expect(getInitials("Aarav Sharma")).toBe("AS");
    expect(truncateText("Hello World", 5)).toBe("Hello...");
  });

  it("validates email, password strength, resume files, and roles", () => {
    expect(isValidEmail("user@careerscope.demo")).toBe(true);
    expect(validatePasswordStrength("short")).toContain("8 characters");
    expect(validateResumeFile({ name: "cv.pdf", size: 1024 })).toBe("");
    expect(validateResumeFile({ name: "cv.exe", size: 1024 })).toContain("Only PDF and DOCX");
    expect(formatRoleName("super_admin")).toBe("Super Admin");
    expect(isAdminRole("platform_admin")).toBe(true);
  });
});

import axe from "axe-core";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { AppShell } from "./app-shell";

describe("AppShell", () => {
  it("provides semantic navigation and content landmarks", () => {
    render(<AppShell healthPanel={<p>Health panel</p>} />);

    expect(
      screen.getByRole("link", { name: "Skip to content" }),
    ).toHaveAttribute("href", "#main-content");
    expect(
      screen.getByRole("navigation", { name: "Primary navigation" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Overview" })).toHaveAttribute(
      "aria-current",
      "page",
    );
    expect(screen.getAllByText("Tasks")[0]).toHaveAttribute(
      "aria-disabled",
      "true",
    );
    expect(screen.getByRole("main")).toHaveAttribute("id", "main-content");
    expect(
      screen.getByRole("heading", {
        level: 1,
        name: "Your local intelligence workspace.",
      }),
    ).toBeInTheDocument();
  });

  it("has no automatically detectable accessibility violations", async () => {
    const { container } = render(
      <AppShell healthPanel={<p>Health panel</p>} />,
    );

    const results = await axe.run(container);
    expect(results.violations).toEqual([]);
  });
});

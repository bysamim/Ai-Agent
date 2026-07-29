import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import HomePage from "./page";

describe("HomePage", () => {
  it("presents the dashboard foundation status accessibly", () => {
    render(<HomePage />);

    expect(screen.getByRole("main")).toBeInTheDocument();
    expect(
      screen.getByRole("heading", {
        level: 1,
        name: "Your AI-OS dashboard is ready.",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Frontend foundation operational"),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/frontend workspace is installed, typed, tested/i),
    ).toBeInTheDocument();
  });
});

import axe from "axe-core";
import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import ErrorPage from "./error";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("ErrorPage", () => {
  it("explains the failure safely and retries on request", () => {
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    const reset = vi.fn();

    render(<ErrorPage error={new Error("private detail")} reset={reset} />);

    expect(
      screen.getByRole("heading", { name: "Dashboard unavailable" }),
    ).toBeInTheDocument();
    expect(screen.queryByText("private detail")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(reset).toHaveBeenCalledOnce();
  });

  it("has no automatically detectable accessibility violations", async () => {
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    const { container } = render(
      <ErrorPage error={new Error("failure")} reset={vi.fn()} />,
    );

    const results = await axe.run(container);
    expect(results.violations).toEqual([]);
  });
});

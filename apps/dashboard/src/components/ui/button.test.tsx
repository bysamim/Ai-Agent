import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { Button } from "./button";

describe("Button", () => {
  it("renders a native button by default", () => {
    render(<Button type="button">Run task</Button>);
    expect(
      screen.getByRole("button", { name: "Run task" }),
    ).toBeInTheDocument();
  });

  it("supports accessible child composition", () => {
    render(
      <Button asChild>
        <a href="#destination">Open destination</a>
      </Button>,
    );

    expect(
      screen.getByRole("link", { name: "Open destination" }),
    ).toHaveAttribute("href", "#destination");
  });
});

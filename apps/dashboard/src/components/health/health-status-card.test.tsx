import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { HealthStatusCard } from "./health-status-card";

describe("HealthStatusCard", () => {
  it("renders a meaningful loading state", () => {
    render(<HealthStatusCard status={{ state: "loading" }} />);

    expect(screen.getByRole("status")).toHaveTextContent(
      "Checking the local API connection",
    );
    expect(screen.getByText("Local API").closest("section")).toHaveAttribute(
      "aria-busy",
      "true",
    );
  });

  it("renders online service details", () => {
    render(
      <HealthStatusCard
        status={{ state: "online", service: "aios-api", version: "0.1.0" }}
      />,
    );

    expect(screen.getByText("Online")).toBeInTheDocument();
    expect(screen.getByText("aios-api")).toBeInTheDocument();
    expect(screen.getByText("0.1.0")).toBeInTheDocument();
  });

  it("renders a safe offline state", () => {
    render(<HealthStatusCard status={{ state: "offline" }} />);

    expect(screen.getByText("Unavailable")).toBeInTheDocument();
    expect(screen.getByText(/start the local API/i)).toBeInTheDocument();
  });
});

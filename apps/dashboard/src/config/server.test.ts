import { describe, expect, it } from "vitest";

import { getDashboardServerConfig, parseApiBaseUrl } from "./server";

describe("parseApiBaseUrl", () => {
  it.each([
    "http://127.0.0.1:8000",
    "http://localhost:8000/",
    "http://[::1]:8000",
  ])("accepts loopback URL %s", (value) => {
    expect(parseApiBaseUrl(value)).toBeInstanceOf(URL);
  });

  it.each([
    "https://127.0.0.1:8000",
    "http://192.168.1.10:8000",
    "http://example.com",
    "http://user:password@localhost:8000",
    "http://localhost:8000?debug=true",
    "http://localhost:8000#fragment",
  ])("rejects unsafe URL %s", (value) => {
    expect(() => parseApiBaseUrl(value)).toThrow();
  });

  it("removes trailing slashes", () => {
    expect(parseApiBaseUrl("http://localhost:8000///").toString()).toBe(
      "http://localhost:8000/",
    );
  });
});

describe("getDashboardServerConfig", () => {
  it("uses a safe loopback default", () => {
    expect(getDashboardServerConfig({}).apiBaseUrl.toString()).toBe(
      "http://127.0.0.1:8000/",
    );
  });

  it("reads the server-only environment value", () => {
    const config = getDashboardServerConfig({
      AIOS_DASHBOARD_API_URL: "http://localhost:9000",
    });

    expect(config.apiBaseUrl.port).toBe("9000");
  });
});

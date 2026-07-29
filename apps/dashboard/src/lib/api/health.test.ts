import { describe, expect, it, vi } from "vitest";

import { getApiHealth, HealthClientError, type HealthFetcher } from "./health";

const validHealth = {
  status: "ok",
  service: "aios-api",
  version: "0.1.0",
  checks: [],
};

function createFetcher(response: Response): HealthFetcher {
  return vi.fn<HealthFetcher>().mockResolvedValue(response);
}

describe("getApiHealth", () => {
  it("fetches and validates API liveness without caching", async () => {
    const fetcher = createFetcher(Response.json(validHealth));

    await expect(
      getApiHealth({
        apiBaseUrl: new URL("http://127.0.0.1:8000"),
        fetcher,
        timeoutMilliseconds: 250,
      }),
    ).resolves.toEqual(validHealth);

    expect(fetcher).toHaveBeenCalledOnce();
    expect(fetcher).toHaveBeenCalledWith(
      new URL("http://127.0.0.1:8000/api/v1/health/live"),
      expect.objectContaining({
        method: "GET",
        headers: { Accept: "application/json" },
        cache: "no-store",
        signal: expect.any(AbortSignal),
      }),
    );
  });

  it("classifies non-success HTTP responses", async () => {
    const promise = getApiHealth({
      apiBaseUrl: new URL("http://127.0.0.1:8000"),
      fetcher: createFetcher(new Response(null, { status: 503 })),
    });

    await expect(promise).rejects.toMatchObject({
      name: "HealthClientError",
      code: "http",
    });
  });

  it("classifies invalid response contracts", async () => {
    const promise = getApiHealth({
      apiBaseUrl: new URL("http://127.0.0.1:8000"),
      fetcher: createFetcher(Response.json({ status: "ok" })),
    });

    await expect(promise).rejects.toMatchObject({ code: "contract" });
  });

  it("classifies transport and JSON failures without leaking details", async () => {
    const fetcher = vi
      .fn<HealthFetcher>()
      .mockRejectedValue(new Error("secret upstream detail"));

    const promise = getApiHealth({
      apiBaseUrl: new URL("http://127.0.0.1:8000"),
      fetcher,
    });

    await expect(promise).rejects.toEqual(new HealthClientError("transport"));
    await expect(promise).rejects.not.toThrow(/secret upstream detail/);
  });
});

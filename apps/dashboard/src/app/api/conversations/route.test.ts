import { afterEach, describe, expect, it, vi } from "vitest";

import { GET, POST } from "./[[...path]]/route";

vi.mock("@/config/server", () => ({
  getDashboardServerConfig: () => ({
    apiBaseUrl: new URL("http://127.0.0.1:8000"),
  }),
}));

afterEach(() => vi.unstubAllGlobals());

describe("conversation proxy", () => {
  it("forwards paths, queries, and streaming bodies", async () => {
    const upstream = vi.fn().mockResolvedValue(
      new Response("event: done\ndata: {}\n\n", {
        headers: { "Content-Type": "text/event-stream" },
      }),
    );
    vi.stubGlobal("fetch", upstream);
    const request = new Request(
      "http://localhost/api/conversations/id/messages?q=1",
      {
        method: "POST",
        headers: {
          Accept: "text/event-stream",
          "Content-Type": "application/json",
        },
        body: '{"content":"hello"}',
      },
    );

    const response = await POST(request, {
      params: Promise.resolve({ path: ["id", "messages"] }),
    });

    expect(await response.text()).toContain("event: done");
    expect(upstream).toHaveBeenCalledWith(
      new URL("http://127.0.0.1:8000/api/v1/conversations/id/messages?q=1"),
      expect.objectContaining({
        method: "POST",
        body: expect.any(ArrayBuffer),
      }),
    );
  });

  it("forwards collection GET requests without a body", async () => {
    const upstream = vi.fn().mockResolvedValue(Response.json({ items: [] }));
    vi.stubGlobal("fetch", upstream);

    await GET(new Request("http://localhost/api/conversations"), {
      params: Promise.resolve({}),
    });

    expect(upstream).toHaveBeenCalledWith(
      new URL("http://127.0.0.1:8000/api/v1/conversations"),
      expect.not.objectContaining({ body: expect.anything() }),
    );
  });

  it("returns a safe 503 when the backend is unreachable", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("private")));

    const response = await GET(
      new Request("http://localhost/api/conversations"),
      { params: Promise.resolve({}) },
    );

    expect(response.status).toBe(503);
    await expect(response.json()).resolves.toMatchObject({
      error: { code: "proxy.unavailable" },
    });
  });
});

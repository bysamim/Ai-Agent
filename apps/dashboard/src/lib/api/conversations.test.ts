import { afterEach, describe, expect, it, vi } from "vitest";

import {
  ConversationClientError,
  createConversation,
  deleteConversation,
  getConversation,
  listConversations,
  renameConversation,
  streamMessage,
} from "./conversations";

const id = "00000000-0000-4000-8000-000000000001";
const requestId = "00000000-0000-4000-8000-000000000002";
const conversation = {
  id,
  title: "Local chat",
  created_at: "2026-07-30T00:00:00Z",
  updated_at: "2026-07-30T00:00:00Z",
};

afterEach(() => vi.unstubAllGlobals());

describe("conversation client", () => {
  it("validates list, detail, and create responses", async () => {
    const fetcher = vi
      .fn()
      .mockResolvedValueOnce(Response.json({ items: [conversation] }))
      .mockResolvedValueOnce(
        Response.json({
          ...conversation,
          messages: [
            {
              id: requestId,
              position: 0,
              role: "user",
              content: "Hello",
              created_at: "2026-07-30T00:00:00Z",
            },
          ],
        }),
      )
      .mockResolvedValueOnce(Response.json(conversation));
    vi.stubGlobal("fetch", fetcher);

    await expect(listConversations()).resolves.toEqual([conversation]);
    await expect(getConversation(id)).resolves.toMatchObject({
      messages: [{ content: "Hello" }],
    });
    await expect(createConversation("Local chat")).resolves.toEqual(
      conversation,
    );

    expect(fetcher).toHaveBeenLastCalledWith(
      "/api/conversations",
      expect.objectContaining({
        method: "POST",
        body: '{"title":"Local chat"}',
      }),
    );
  });

  it("searches, renames, and deletes conversations", async () => {
    const renamed = { ...conversation, title: "Renamed" };
    const fetcher = vi
      .fn()
      .mockResolvedValueOnce(Response.json({ items: [conversation] }))
      .mockResolvedValueOnce(Response.json(renamed))
      .mockResolvedValueOnce(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetcher);

    await expect(listConversations(" local notes ")).resolves.toHaveLength(1);
    await expect(renameConversation(id, "Renamed")).resolves.toEqual(renamed);
    await expect(deleteConversation(id)).resolves.toBeUndefined();

    expect(fetcher.mock.calls[0]?.[0]).toBe(
      "/api/conversations?q=local%20notes",
    );
    expect(fetcher.mock.calls[1]?.[1]).toMatchObject({ method: "PATCH" });
    expect(fetcher.mock.calls[2]?.[1]).toMatchObject({ method: "DELETE" });
  });

  it("normalizes delete HTTP and transport failures", async () => {
    const fetcher = vi
      .fn()
      .mockResolvedValueOnce(new Response(null, { status: 500 }))
      .mockRejectedValueOnce(new Error("private"));
    vi.stubGlobal("fetch", fetcher);

    await expect(deleteConversation(id)).rejects.toMatchObject({
      code: "http",
    });
    await expect(deleteConversation(id)).rejects.toMatchObject({
      code: "transport",
    });
  });

  it.each([
    [new Response(null, { status: 503 }), "http"],
    [Response.json({ unexpected: true }), "contract"],
  ] as const)("normalizes invalid responses", async (response, code) => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response));

    await expect(listConversations()).rejects.toMatchObject({ code });
  });

  it("normalizes transport errors", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("private")));

    await expect(listConversations()).rejects.toEqual(
      new ConversationClientError("transport"),
    );
  });

  it("decodes fragmented SSE frames in order", async () => {
    const encoder = new TextEncoder();
    const body = new ReadableStream({
      start(controller) {
        controller.enqueue(
          encoder.encode(
            `event: generation.started\ndata: {"request_id":"${requestId}","sequence":0,"profile":"balanced"}\n\nevent: token.delta\ndata: {"request_id":"${requestId}",`,
          ),
        );
        controller.enqueue(
          encoder.encode(
            `"sequence":1,"text":"Ready"}\n\nevent: generation.completed\ndata: {"request_id":"${requestId}","sequence":2,"finish_reason":"stop","usage":{"input_tokens":1,"output_tokens":1}}`,
          ),
        );
        controller.close();
      },
    });
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(body, {
          headers: { "Content-Type": "text/event-stream" },
        }),
      ),
    );
    const events: string[] = [];

    await streamMessage(id, "Hello", (event) => events.push(event.type));

    expect(events).toEqual([
      "generation.started",
      "token.delta",
      "generation.completed",
    ]);
  });

  it("rejects failed HTTP, missing streams, and invalid events", async () => {
    const fetcher = vi
      .fn()
      .mockResolvedValueOnce(new Response(null, { status: 500 }))
      .mockResolvedValueOnce({ ok: true, body: null })
      .mockResolvedValueOnce(new Response("event: unknown\ndata: {}\n\n"));
    vi.stubGlobal("fetch", fetcher);

    await expect(streamMessage(id, "one", vi.fn())).rejects.toMatchObject({
      code: "http",
    });
    await expect(streamMessage(id, "two", vi.fn())).rejects.toMatchObject({
      code: "stream",
    });
    await expect(streamMessage(id, "three", vi.fn())).rejects.toMatchObject({
      code: "contract",
    });
  });

  it("normalizes streaming transport errors", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("private")));

    await expect(streamMessage(id, "hello", vi.fn())).rejects.toMatchObject({
      code: "transport",
    });
  });

  it("passes cancellation and validates generation failures", async () => {
    const controller = new AbortController();
    const body = `event: generation.failed\ndata: {"request_id":"${requestId}","sequence":1,"error_code":"timeout","message":"The local model request timed out.","retryable":true}\n\n`;
    const fetcher = vi.fn().mockResolvedValue(new Response(body));
    vi.stubGlobal("fetch", fetcher);
    const events: string[] = [];

    await streamMessage(
      id,
      "hello",
      (event) => events.push(event.type),
      controller.signal,
    );

    expect(events).toEqual(["generation.failed"]);
    expect(fetcher).toHaveBeenCalledWith(
      expect.any(String),
      expect.objectContaining({ signal: controller.signal }),
    );
  });
});

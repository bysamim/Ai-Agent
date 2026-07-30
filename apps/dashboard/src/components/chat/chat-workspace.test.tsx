import axe from "axe-core";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import {
  createConversation,
  getConversation,
  listConversations,
  streamMessage,
} from "@/lib/api/conversations";

import { ChatWorkspace } from "./chat-workspace";

vi.mock("@/lib/api/conversations", () => ({
  createConversation: vi.fn(),
  getConversation: vi.fn(),
  listConversations: vi.fn(),
  streamMessage: vi.fn(),
}));

const id = "00000000-0000-4000-8000-000000000001";
const conversation = {
  id,
  title: "First chat",
  created_at: "2026-07-30T00:00:00Z",
  updated_at: "2026-07-30T00:00:00Z",
};

beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(listConversations).mockResolvedValue([]);
  vi.mocked(getConversation).mockResolvedValue({
    ...conversation,
    messages: [],
  });
  vi.mocked(createConversation).mockResolvedValue(conversation);
  vi.mocked(streamMessage).mockResolvedValue();
});

describe("ChatWorkspace", () => {
  it("shows an accessible empty state", async () => {
    const { container } = render(<ChatWorkspace />);

    expect(await screen.findByText("How can I help?")).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: "Message" })).toBeEnabled();
    expect((await axe.run(container)).violations).toEqual([]);
  });

  it("loads and selects durable conversation history", async () => {
    vi.mocked(listConversations).mockResolvedValue([conversation]);
    vi.mocked(getConversation).mockResolvedValue({
      ...conversation,
      messages: [
        {
          id: "00000000-0000-4000-8000-000000000002",
          position: 0,
          role: "assistant",
          content: "Stored answer",
          created_at: "2026-07-30T00:00:00Z",
        },
      ],
    });

    render(<ChatWorkspace />);

    expect(await screen.findByText("Stored answer")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "First chat" })).toHaveAttribute(
      "aria-current",
      "page",
    );
  });

  it("creates a conversation and renders streamed assistant text", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations)
      .mockResolvedValueOnce([])
      .mockResolvedValueOnce([conversation]);
    vi.mocked(getConversation).mockResolvedValue({
      ...conversation,
      messages: [
        {
          id: "00000000-0000-4000-8000-000000000003",
          position: 0,
          role: "user",
          content: "Hello",
          created_at: "2026-07-30T00:00:00Z",
        },
        {
          id: "00000000-0000-4000-8000-000000000004",
          position: 1,
          role: "assistant",
          content: "Local answer",
          created_at: "2026-07-30T00:00:01Z",
        },
      ],
    });
    vi.mocked(streamMessage).mockImplementation(
      async (_id, _content, onEvent) => {
        onEvent({
          type: "token.delta",
          data: {
            request_id: "00000000-0000-4000-8000-000000000005",
            sequence: 1,
            text: "Local answer",
          },
        });
      },
    );
    render(<ChatWorkspace />);
    await screen.findByText("How can I help?");

    await user.type(screen.getByRole("textbox", { name: "Message" }), "Hello");
    await user.click(screen.getByRole("button", { name: "Send message" }));

    expect(await screen.findByText("Local answer")).toBeInTheDocument();
    expect(createConversation).toHaveBeenCalledWith("Hello");
    expect(streamMessage).toHaveBeenCalledWith(
      id,
      "Hello",
      expect.any(Function),
    );
  });

  it("keeps the saved user message visible when generation fails", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations).mockResolvedValue([conversation]);
    vi.mocked(streamMessage).mockImplementation(
      async (_id, _content, onEvent) => {
        onEvent({
          type: "generation.failed",
          data: {
            request_id: "00000000-0000-4000-8000-000000000005",
            sequence: 1,
            error_code: "provider_unavailable",
            message: "The local model service is unavailable.",
            retryable: true,
          },
        });
      },
    );
    render(<ChatWorkspace />);
    await screen.findByText("How can I help?");

    await user.type(
      screen.getByRole("textbox", { name: "Message" }),
      "Keep me",
    );
    await user.keyboard("{Enter}");

    expect(await screen.findByText("Keep me")).toBeInTheDocument();
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The local model service is unavailable.",
    );
    await waitFor(() =>
      expect(screen.getByRole("textbox", { name: "Message" })).toBeEnabled(),
    );
  });

  it("creates an explicitly empty conversation", async () => {
    const user = userEvent.setup();
    render(<ChatWorkspace />);
    await screen.findByText("How can I help?");

    await user.click(screen.getByRole("button", { name: "New conversation" }));

    expect(createConversation).toHaveBeenCalledWith("New conversation");
    expect(
      await screen.findByRole("button", { name: "First chat" }),
    ).toBeInTheDocument();
  });

  it("retries an initial connection failure", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations)
      .mockRejectedValueOnce(new Error("offline"))
      .mockResolvedValueOnce([]);
    render(<ChatWorkspace />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Could not connect",
    );
    await user.click(screen.getByRole("button", { name: "Retry" }));

    expect(await screen.findByText("How can I help?")).toBeInTheDocument();
    expect(listConversations).toHaveBeenCalledTimes(2);
  });

  it("switches conversations and reports history failures", async () => {
    const user = userEvent.setup();
    const second = {
      ...conversation,
      id: "00000000-0000-4000-8000-000000000006",
      title: "Second",
    };
    vi.mocked(listConversations).mockResolvedValue([conversation, second]);
    vi.mocked(getConversation)
      .mockResolvedValueOnce({ ...conversation, messages: [] })
      .mockRejectedValueOnce(new Error("missing"));
    render(<ChatWorkspace />);
    await screen.findByText("How can I help?");

    await user.click(screen.getByRole("button", { name: "Second" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "This conversation could not be loaded.",
    );
  });

  it("reports conversation creation failures", async () => {
    const user = userEvent.setup();
    vi.mocked(createConversation).mockRejectedValue(new Error("database"));
    render(<ChatWorkspace />);
    await screen.findByText("How can I help?");

    await user.click(screen.getByRole("button", { name: "New conversation" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "A new conversation could not be created.",
    );
  });

  it("uses a bounded title and preserves Shift+Enter", async () => {
    const user = userEvent.setup();
    const longPrompt = "x".repeat(55);
    vi.mocked(getConversation).mockResolvedValue({
      ...conversation,
      messages: [],
    });
    render(<ChatWorkspace />);
    await screen.findByText("How can I help?");
    const textbox = screen.getByRole("textbox", { name: "Message" });

    await user.type(textbox, "line one{Shift>}{Enter}{/Shift}line two");
    expect(textbox).toHaveValue("line one\nline two");
    await user.clear(textbox);
    await user.type(textbox, longPrompt);
    await user.click(screen.getByRole("button", { name: "Send message" }));

    expect(createConversation).toHaveBeenCalledWith(`${"x".repeat(45)}…`);
  });

  it("shows a generic error for an unexpected stream failure", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations).mockResolvedValue([conversation]);
    vi.mocked(streamMessage).mockRejectedValue(new Error("private"));
    render(<ChatWorkspace />);
    await screen.findByText("How can I help?");

    await user.type(screen.getByRole("textbox", { name: "Message" }), "Hello");
    await user.click(screen.getByRole("button", { name: "Send message" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The response could not be completed.",
    );
  });
});

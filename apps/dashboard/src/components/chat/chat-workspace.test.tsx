import axe from "axe-core";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import {
  createConversation,
  deleteConversation,
  getConversation,
  listConversations,
  renameConversation,
  streamMessage,
} from "@/lib/api/conversations";

import { ChatWorkspace } from "./chat-workspace";

vi.mock("@/lib/api/conversations", () => ({
  createConversation: vi.fn(),
  deleteConversation: vi.fn(),
  getConversation: vi.fn(),
  listConversations: vi.fn(),
  renameConversation: vi.fn(),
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
  vi.mocked(deleteConversation).mockResolvedValue();
  vi.mocked(renameConversation).mockResolvedValue(conversation);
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

  it("debounces conversation search", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations)
      .mockResolvedValueOnce([conversation])
      .mockResolvedValueOnce([]);
    render(<ChatWorkspace />);
    await screen.findByRole("button", { name: "First chat" });

    await user.type(
      screen.getByRole("searchbox", { name: "Search conversations" }),
      "invoice",
    );

    await waitFor(() =>
      expect(listConversations).toHaveBeenLastCalledWith("invoice"),
    );
    expect(
      await screen.findByText("No conversations yet."),
    ).toBeInTheDocument();
  });

  it("renames a conversation inline", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations).mockResolvedValue([conversation]);
    vi.mocked(renameConversation).mockResolvedValue({
      ...conversation,
      title: "Renamed chat",
    });
    render(<ChatWorkspace />);
    await screen.findByRole("button", { name: "First chat" });

    await user.click(screen.getByRole("button", { name: "Rename First chat" }));
    const title = screen.getByRole("textbox", { name: "Conversation title" });
    await user.clear(title);
    await user.type(title, "Renamed chat");
    await user.click(
      screen.getByRole("button", { name: "Save conversation title" }),
    );

    expect(
      await screen.findByRole("button", { name: "Renamed chat" }),
    ).toBeInTheDocument();
    expect(renameConversation).toHaveBeenCalledWith(id, "Renamed chat");
  });

  it("requires confirmation before deleting the selected conversation", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations).mockResolvedValue([conversation]);
    render(<ChatWorkspace />);
    await screen.findByRole("button", { name: "First chat" });

    await user.click(screen.getByRole("button", { name: "Delete First chat" }));
    expect(screen.getByRole("alertdialog")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Delete First chat" }));
    await user.click(screen.getByRole("button", { name: "Delete" }));

    await waitFor(() => expect(deleteConversation).toHaveBeenCalledWith(id));
    expect(
      await screen.findByText("No conversations yet."),
    ).toBeInTheDocument();
    expect(screen.getByText("How can I help?")).toBeInTheDocument();
  });

  it("reports rename, delete, and search failures", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations)
      .mockResolvedValueOnce([conversation])
      .mockRejectedValueOnce(new Error("search"));
    vi.mocked(renameConversation).mockRejectedValue(new Error("rename"));
    vi.mocked(deleteConversation).mockRejectedValue(new Error("delete"));
    render(<ChatWorkspace />);
    await screen.findByRole("button", { name: "First chat" });

    await user.click(screen.getByRole("button", { name: "Rename First chat" }));
    await user.click(
      screen.getByRole("button", { name: "Save conversation title" }),
    );
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "could not be renamed",
    );
    await user.click(screen.getByRole("button", { name: "Cancel rename" }));
    await user.click(screen.getByRole("button", { name: "Delete First chat" }));
    await user.click(screen.getByRole("button", { name: "Delete" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "could not be deleted",
    );
    await user.type(
      screen.getByRole("searchbox", { name: "Search conversations" }),
      "x",
    );
    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(
        "Conversation search is unavailable.",
      ),
    );
  });

  it("supports rename keyboard controls and rejects a blank title", async () => {
    const user = userEvent.setup();
    vi.mocked(listConversations).mockResolvedValue([conversation]);
    render(<ChatWorkspace />);
    await screen.findByRole("button", { name: "First chat" });

    await user.click(screen.getByRole("button", { name: "Rename First chat" }));
    let title = screen.getByRole("textbox", { name: "Conversation title" });
    await user.clear(title);
    await user.keyboard("{Enter}");
    expect(renameConversation).not.toHaveBeenCalled();
    await user.keyboard("{Escape}");
    expect(
      screen.queryByRole("textbox", { name: "Conversation title" }),
    ).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Rename First chat" }));
    title = screen.getByRole("textbox", { name: "Conversation title" });
    await user.clear(title);
    await user.type(title, "Keyboard title{Enter}");
    await waitFor(() =>
      expect(renameConversation).toHaveBeenCalledWith(id, "Keyboard title"),
    );
  });

  it("deletes an unselected conversation without clearing current history", async () => {
    const user = userEvent.setup();
    const second = {
      ...conversation,
      id: "00000000-0000-4000-8000-000000000006",
      title: "Second",
    };
    vi.mocked(listConversations).mockResolvedValue([conversation, second]);
    vi.mocked(getConversation).mockResolvedValue({
      ...conversation,
      messages: [
        {
          id: "00000000-0000-4000-8000-000000000007",
          position: 0,
          role: "assistant",
          content: "Keep history",
          created_at: "2026-07-30T00:00:00Z",
        },
      ],
    });
    render(<ChatWorkspace />);
    await screen.findByText("Keep history");

    await user.click(screen.getByRole("button", { name: "Delete Second" }));
    await user.click(screen.getByRole("button", { name: "Delete" }));

    await waitFor(() =>
      expect(deleteConversation).toHaveBeenCalledWith(second.id),
    );
    expect(screen.getByText("Keep history")).toBeInTheDocument();
  });
});

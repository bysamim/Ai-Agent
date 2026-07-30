"use client";

import {
  AlertCircle,
  Bot,
  Check,
  LoaderCircle,
  Pencil,
  Plus,
  Search,
  Send,
  Sparkles,
  Trash2,
  User,
  X,
} from "lucide-react";
import { FormEvent, KeyboardEvent, useEffect, useRef, useState } from "react";

import { Button } from "@/components/ui/button";
import {
  Conversation,
  ConversationMessage,
  createConversation,
  deleteConversation,
  getConversation,
  listConversations,
  renameConversation,
  streamMessage,
} from "@/lib/api/conversations";
import { cn } from "@/lib/utils";

interface DisplayMessage {
  readonly id: string;
  readonly role: "system" | "user" | "assistant";
  readonly content: string;
}

const toDisplayMessage = (message: ConversationMessage): DisplayMessage => ({
  id: message.id,
  role: message.role,
  content: message.content,
});

export function ChatWorkspace() {
  const [conversations, setConversations] = useState<readonly Conversation[]>(
    [],
  );
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [messages, setMessages] = useState<readonly DisplayMessage[]>([]);
  const [prompt, setPrompt] = useState("");
  const [search, setSearch] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editingTitle, setEditingTitle] = useState("");
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const searchReady = useRef(false);

  useEffect(() => {
    async function initialize() {
      setLoading(true);
      setError(null);
      try {
        const items = await listConversations();
        setConversations(items);
        if (items[0]) {
          setSelectedId(items[0].id);
          const detail = await getConversation(items[0].id);
          setMessages(detail.messages.map(toDisplayMessage));
        }
      } catch {
        setError("Could not connect to the local AI service.");
      } finally {
        setLoading(false);
      }
    }

    void initialize();
  }, []);

  useEffect(() => {
    if (!searchReady.current) {
      searchReady.current = true;
      return;
    }
    const timer = window.setTimeout(() => {
      void (async () => {
        try {
          setConversations(await listConversations(search));
        } catch {
          setError("Conversation search is unavailable.");
        }
      })();
    }, 250);
    return () => window.clearTimeout(timer);
  }, [search]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function loadConversations() {
    setLoading(true);
    setError(null);
    try {
      const items = await listConversations();
      setConversations(items);
      if (items[0]) await selectConversation(items[0].id);
    } catch {
      setError("Could not connect to the local AI service.");
    } finally {
      setLoading(false);
    }
  }

  async function selectConversation(id: string) {
    setSelectedId(id);
    setLoading(true);
    setError(null);
    try {
      const detail = await getConversation(id);
      setMessages(detail.messages.map(toDisplayMessage));
    } catch {
      setError("This conversation could not be loaded.");
      setMessages([]);
    } finally {
      setLoading(false);
    }
  }

  async function newConversation() {
    if (streaming) return;
    setError(null);
    try {
      const created = await createConversation("New conversation");
      setConversations((current) => [created, ...current]);
      setSelectedId(created.id);
      setMessages([]);
    } catch {
      setError("A new conversation could not be created.");
    }
  }

  function beginRename(conversation: Conversation) {
    setDeletingId(null);
    setEditingId(conversation.id);
    setEditingTitle(conversation.title);
  }

  async function saveRename() {
    const title = editingTitle.trim();
    if (!editingId || !title) return;
    try {
      const renamed = await renameConversation(editingId, title);
      setConversations((current) =>
        current.map((item) => (item.id === renamed.id ? renamed : item)),
      );
      setEditingId(null);
    } catch {
      setError("The conversation could not be renamed.");
    }
  }

  async function confirmDelete() {
    if (!deletingId) return;
    try {
      await deleteConversation(deletingId);
      setConversations((current) =>
        current.filter((item) => item.id !== deletingId),
      );
      if (selectedId === deletingId) {
        setSelectedId(null);
        setMessages([]);
      }
      setDeletingId(null);
    } catch {
      setError("The conversation could not be deleted.");
    }
  }

  async function submit(event?: FormEvent) {
    event?.preventDefault();
    const content = prompt.trim();
    if (!content || streaming) return;

    setError(null);
    setStreaming(true);
    setPrompt("");
    let conversationId = selectedId;
    try {
      if (!conversationId) {
        const title =
          content.length > 48 ? `${content.slice(0, 45)}…` : content;
        const created = await createConversation(title);
        conversationId = created.id;
        setSelectedId(created.id);
        setConversations((current) => [created, ...current]);
      }

      const userId = `user-${crypto.randomUUID()}`;
      const assistantId = `assistant-${crypto.randomUUID()}`;
      setMessages((current) => [
        ...current,
        { id: userId, role: "user", content },
        { id: assistantId, role: "assistant", content: "" },
      ]);

      await streamMessage(conversationId, content, (streamEvent) => {
        if (streamEvent.type === "token.delta") {
          setMessages((current) =>
            current.map((message) =>
              message.id === assistantId
                ? {
                    ...message,
                    content: message.content + streamEvent.data.text,
                  }
                : message,
            ),
          );
        }
        if (streamEvent.type === "generation.failed") {
          throw new Error(streamEvent.data.message);
        }
      });

      const detail = await getConversation(conversationId);
      setMessages(detail.messages.map(toDisplayMessage));
      const items = await listConversations();
      setConversations(items);
    } catch (caught: unknown) {
      setMessages((current) =>
        current.filter(
          (message) =>
            !message.id.startsWith("assistant-") || message.content.length > 0,
        ),
      );
      setError(
        caught instanceof Error && caught.message.startsWith("The local model")
          ? caught.message
          : "The response could not be completed. Your message was saved.",
      );
    } finally {
      setStreaming(false);
    }
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void submit();
    }
  }

  return (
    <div className="grid min-h-[calc(100svh-4rem)] lg:grid-cols-[18rem_1fr]">
      <aside className="border-border bg-sidebar/50 border-b p-4 lg:border-r lg:border-b-0">
        <Button
          className="w-full justify-start"
          onClick={() => void newConversation()}
        >
          <Plus aria-hidden="true" className="size-4" />
          New conversation
        </Button>
        <div className="mt-5">
          <p className="text-muted-foreground px-2 text-xs font-semibold tracking-wider uppercase">
            Recent
          </p>
          <label className="border-border bg-background mt-3 flex items-center gap-2 rounded-lg border px-3">
            <Search
              aria-hidden="true"
              className="text-muted-foreground size-4"
            />
            <span className="sr-only">Search conversations</span>
            <input
              type="search"
              value={search}
              maxLength={200}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search conversations"
              className="h-9 min-w-0 flex-1 bg-transparent text-sm outline-none"
            />
          </label>
          <nav
            aria-label="Conversations"
            className="mt-2 flex gap-2 overflow-x-auto lg:grid"
          >
            {conversations.map((conversation) => (
              <div
                key={conversation.id}
                className={cn(
                  "group flex min-w-56 items-center rounded-lg lg:min-w-0",
                  selectedId === conversation.id
                    ? "bg-sidebar-accent text-sidebar-accent-foreground"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground",
                )}
              >
                {editingId === conversation.id ? (
                  <div className="flex min-w-0 flex-1 items-center gap-1 p-1">
                    <input
                      aria-label="Conversation title"
                      value={editingTitle}
                      maxLength={200}
                      autoFocus
                      onChange={(event) => setEditingTitle(event.target.value)}
                      onKeyDown={(event) => {
                        if (event.key === "Enter") void saveRename();
                        if (event.key === "Escape") setEditingId(null);
                      }}
                      className="bg-background h-8 min-w-0 flex-1 rounded-md px-2 text-sm outline-none"
                    />
                    <button
                      type="button"
                      aria-label="Save conversation title"
                      onClick={() => void saveRename()}
                      className="rounded-md p-2"
                    >
                      <Check aria-hidden="true" className="size-3.5" />
                    </button>
                    <button
                      type="button"
                      aria-label="Cancel rename"
                      onClick={() => setEditingId(null)}
                      className="rounded-md p-2"
                    >
                      <X aria-hidden="true" className="size-3.5" />
                    </button>
                  </div>
                ) : (
                  <>
                    <button
                      type="button"
                      aria-current={
                        selectedId === conversation.id ? "page" : undefined
                      }
                      onClick={() => void selectConversation(conversation.id)}
                      className="focus-visible:ring-ring min-w-0 flex-1 truncate px-3 py-2.5 text-left text-sm font-medium outline-none focus-visible:ring-2"
                    >
                      {conversation.title}
                    </button>
                    <button
                      type="button"
                      aria-label={`Rename ${conversation.title}`}
                      onClick={() => beginRename(conversation)}
                      className="rounded-md p-2 opacity-70 hover:opacity-100"
                    >
                      <Pencil aria-hidden="true" className="size-3.5" />
                    </button>
                    <button
                      type="button"
                      aria-label={`Delete ${conversation.title}`}
                      onClick={() => {
                        setEditingId(null);
                        setDeletingId(conversation.id);
                      }}
                      className="rounded-md p-2 opacity-70 hover:opacity-100"
                    >
                      <Trash2 aria-hidden="true" className="size-3.5" />
                    </button>
                  </>
                )}
              </div>
            ))}
            {!loading && conversations.length === 0 ? (
              <p className="text-muted-foreground px-2 py-3 text-sm">
                No conversations yet.
              </p>
            ) : null}
          </nav>
          {deletingId ? (
            <div
              role="alertdialog"
              aria-labelledby="delete-title"
              className="border-border bg-card mt-3 rounded-lg border p-3"
            >
              <p id="delete-title" className="text-sm font-semibold">
                Delete this conversation?
              </p>
              <p className="text-muted-foreground mt-1 text-xs">
                Its message history will also be removed.
              </p>
              <div className="mt-3 flex gap-2">
                <Button size="sm" onClick={() => void confirmDelete()}>
                  Delete
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => setDeletingId(null)}
                >
                  Cancel
                </Button>
              </div>
            </div>
          ) : null}
        </div>
      </aside>

      <section
        aria-label="Chat"
        className="flex min-h-[calc(100svh-4rem)] min-w-0 flex-col"
      >
        <div className="border-border flex h-16 shrink-0 items-center border-b px-5">
          <div>
            <h1 className="font-semibold">Local assistant</h1>
            <p className="text-muted-foreground text-xs">
              Qwen · Private on this Mac
            </p>
          </div>
        </div>

        <div
          aria-live="polite"
          className="flex-1 overflow-y-auto px-4 py-6 sm:px-8"
        >
          <div className="mx-auto max-w-3xl space-y-6">
            {loading ? (
              <div className="text-muted-foreground flex justify-center gap-2 py-16 text-sm">
                <LoaderCircle
                  aria-hidden="true"
                  className="size-4 animate-spin"
                />
                Loading conversation
              </div>
            ) : messages.length === 0 ? (
              <div className="mx-auto grid max-w-lg place-items-center py-16 text-center">
                <span className="bg-accent text-accent-foreground grid size-12 place-items-center rounded-2xl">
                  <Sparkles aria-hidden="true" className="size-5" />
                </span>
                <h2 className="mt-5 text-xl font-semibold">How can I help?</h2>
                <p className="text-muted-foreground mt-2 text-sm leading-6">
                  Ask a question or start working on an idea. Everything stays
                  local.
                </p>
              </div>
            ) : (
              messages.map((message) => (
                <article
                  key={message.id}
                  className={cn(
                    "flex gap-3",
                    message.role === "user" && "justify-end",
                  )}
                >
                  {message.role !== "user" ? (
                    <span className="bg-accent text-accent-foreground grid size-8 shrink-0 place-items-center rounded-lg">
                      <Bot aria-hidden="true" className="size-4" />
                    </span>
                  ) : null}
                  <div
                    className={cn(
                      "max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-6 whitespace-pre-wrap",
                      message.role === "user"
                        ? "bg-primary text-primary-foreground rounded-br-md"
                        : "bg-muted rounded-bl-md",
                    )}
                  >
                    {message.content || (
                      <span
                        className="flex gap-1 py-2"
                        aria-label="Assistant is responding"
                      >
                        <i className="bg-muted-foreground size-1.5 animate-pulse rounded-full" />
                        <i className="bg-muted-foreground size-1.5 animate-pulse rounded-full [animation-delay:150ms]" />
                        <i className="bg-muted-foreground size-1.5 animate-pulse rounded-full [animation-delay:300ms]" />
                      </span>
                    )}
                  </div>
                  {message.role === "user" ? (
                    <span className="bg-secondary grid size-8 shrink-0 place-items-center rounded-lg">
                      <User aria-hidden="true" className="size-4" />
                    </span>
                  ) : null}
                </article>
              ))
            )}
            <div ref={bottomRef} />
          </div>
        </div>

        <div className="border-border bg-background/90 shrink-0 border-t p-4 backdrop-blur sm:px-8">
          <div className="mx-auto max-w-3xl">
            {error ? (
              <div
                role="alert"
                className="text-status-warning mb-3 flex items-center gap-2 text-sm"
              >
                <AlertCircle aria-hidden="true" className="size-4 shrink-0" />
                <span>{error}</span>
                {!selectedId ? (
                  <button
                    className="underline"
                    onClick={() => void loadConversations()}
                  >
                    Retry
                  </button>
                ) : null}
              </div>
            ) : null}
            <form onSubmit={(event) => void submit(event)}>
              <div className="border-border bg-card focus-within:ring-ring flex items-end gap-2 rounded-2xl border p-2 shadow-sm focus-within:ring-2">
                <textarea
                  aria-label="Message"
                  value={prompt}
                  onChange={(event) => setPrompt(event.target.value)}
                  onKeyDown={handleKeyDown}
                  disabled={streaming}
                  rows={1}
                  placeholder="Message your local assistant…"
                  className="max-h-40 min-h-10 flex-1 resize-none bg-transparent px-2 py-2 text-sm outline-none"
                />
                <Button
                  type="submit"
                  size="icon"
                  disabled={!prompt.trim() || streaming}
                  aria-label="Send message"
                  className="rounded-xl"
                >
                  {streaming ? (
                    <LoaderCircle
                      aria-hidden="true"
                      className="size-4 animate-spin"
                    />
                  ) : (
                    <Send aria-hidden="true" className="size-4" />
                  )}
                </Button>
              </div>
            </form>
            <p className="text-muted-foreground mt-2 text-center text-xs">
              Local models can make mistakes. Verify important information.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}

import { z } from "zod";

const conversationSchema = z
  .object({
    id: z.string().uuid(),
    title: z.string().min(1),
    created_at: z.string(),
    updated_at: z.string(),
  })
  .strict();

const messageSchema = z
  .object({
    id: z.string().uuid(),
    position: z.number().int().nonnegative(),
    role: z.enum(["system", "user", "assistant"]),
    content: z.string().min(1),
    created_at: z.string(),
  })
  .strict();

const conversationListSchema = z
  .object({ items: z.array(conversationSchema) })
  .strict();

const conversationDetailSchema = conversationSchema
  .extend({ messages: z.array(messageSchema) })
  .strict();

const startedSchema = z
  .object({
    request_id: z.string().uuid(),
    sequence: z.number().int().nonnegative(),
    profile: z.string(),
  })
  .strict();

const deltaSchema = z
  .object({
    request_id: z.string().uuid(),
    sequence: z.number().int().nonnegative(),
    text: z.string().min(1),
  })
  .strict();

const completedSchema = z
  .object({
    request_id: z.string().uuid(),
    sequence: z.number().int().nonnegative(),
    finish_reason: z.enum(["stop", "length"]),
    usage: z
      .object({
        input_tokens: z.number().int().nonnegative(),
        output_tokens: z.number().int().nonnegative(),
      })
      .strict(),
  })
  .strict();

const failedSchema = z
  .object({
    request_id: z.string().uuid(),
    sequence: z.number().int().nonnegative(),
    error_code: z.string(),
    message: z.string().min(1),
    retryable: z.boolean(),
  })
  .strict();

export type Conversation = z.infer<typeof conversationSchema>;
export type ConversationMessage = z.infer<typeof messageSchema>;
export type ConversationDetail = z.infer<typeof conversationDetailSchema>;

export type GenerationEvent =
  | {
      readonly type: "generation.started";
      readonly data: z.infer<typeof startedSchema>;
    }
  | { readonly type: "token.delta"; readonly data: z.infer<typeof deltaSchema> }
  | {
      readonly type: "generation.completed";
      readonly data: z.infer<typeof completedSchema>;
    }
  | {
      readonly type: "generation.failed";
      readonly data: z.infer<typeof failedSchema>;
    };

export class ConversationClientError extends Error {
  constructor(
    readonly code: "transport" | "http" | "contract" | "stream",
    message = "The local conversation service is unavailable.",
  ) {
    super(message);
    this.name = "ConversationClientError";
  }
}

async function jsonRequest<T>(
  path: string,
  schema: z.ZodType<T>,
  init?: RequestInit,
): Promise<T> {
  try {
    const response = await fetch(path, {
      ...init,
      headers: { Accept: "application/json", ...init?.headers },
      cache: "no-store",
    });
    if (!response.ok) throw new ConversationClientError("http");
    const parsed = schema.safeParse(await response.json());
    if (!parsed.success) throw new ConversationClientError("contract");
    return parsed.data;
  } catch (error: unknown) {
    if (error instanceof ConversationClientError) throw error;
    throw new ConversationClientError("transport");
  }
}

export function listConversations(
  search?: string,
): Promise<readonly Conversation[]> {
  const query = search?.trim();
  const path = query
    ? `/api/conversations?q=${encodeURIComponent(query)}`
    : "/api/conversations";
  return jsonRequest(path, conversationListSchema).then(({ items }) => items);
}

export function getConversation(id: string): Promise<ConversationDetail> {
  return jsonRequest(
    `/api/conversations/${encodeURIComponent(id)}`,
    conversationDetailSchema,
  );
}

export function createConversation(title: string): Promise<Conversation> {
  return jsonRequest("/api/conversations", conversationSchema, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
}

export function renameConversation(
  id: string,
  title: string,
): Promise<Conversation> {
  return jsonRequest(
    `/api/conversations/${encodeURIComponent(id)}`,
    conversationSchema,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title }),
    },
  );
}

export async function deleteConversation(id: string): Promise<void> {
  try {
    const response = await fetch(
      `/api/conversations/${encodeURIComponent(id)}`,
      { method: "DELETE", cache: "no-store" },
    );
    if (!response.ok) throw new ConversationClientError("http");
  } catch (error: unknown) {
    if (error instanceof ConversationClientError) throw error;
    throw new ConversationClientError("transport");
  }
}

export async function streamMessage(
  id: string,
  content: string,
  onEvent: (event: GenerationEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  let response: Response;
  try {
    response = await fetch(
      `/api/conversations/${encodeURIComponent(id)}/messages`,
      {
        method: "POST",
        headers: {
          Accept: "text/event-stream",
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ content }),
        ...(signal ? { signal } : {}),
      },
    );
  } catch {
    throw new ConversationClientError("transport");
  }
  if (!response.ok) throw new ConversationClientError("http");
  if (!response.body) throw new ConversationClientError("stream");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { done, value } = await reader.read();
    buffer += decoder.decode(value, { stream: !done });
    const frames = buffer.split(/\r?\n\r?\n/);
    buffer = frames.pop() ?? "";
    for (const frame of frames) onEvent(parseFrame(frame));
    if (done) break;
  }
  if (buffer.trim()) onEvent(parseFrame(buffer));
}

function parseFrame(frame: string): GenerationEvent {
  const lines = frame.split(/\r?\n/);
  const type = lines
    .find((line) => line.startsWith("event:"))
    ?.slice(6)
    .trim();
  const rawData = lines
    .filter((line) => line.startsWith("data:"))
    .map((line) => line.slice(5).trimStart())
    .join("\n");

  try {
    const data: unknown = JSON.parse(rawData);
    if (type === "generation.started")
      return { type, data: startedSchema.parse(data) };
    if (type === "token.delta") return { type, data: deltaSchema.parse(data) };
    if (type === "generation.completed")
      return { type, data: completedSchema.parse(data) };
    if (type === "generation.failed")
      return { type, data: failedSchema.parse(data) };
  } catch {
    throw new ConversationClientError("contract");
  }
  throw new ConversationClientError("contract");
}

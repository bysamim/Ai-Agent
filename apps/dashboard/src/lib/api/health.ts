import { z } from "zod";

const healthCheckSchema = z
  .object({
    name: z.string().min(1),
    status: z.enum(["ready", "not_ready"]),
    message: z.string(),
  })
  .strict();

const healthResponseSchema = z
  .object({
    status: z.enum(["ok", "ready", "not_ready"]),
    service: z.string().min(1),
    version: z.string().min(1),
    checks: z.array(healthCheckSchema),
  })
  .strict();

export type HealthResponse = z.infer<typeof healthResponseSchema>;
export type HealthFailureCode = "transport" | "http" | "contract";

export class HealthClientError extends Error {
  readonly code: HealthFailureCode;

  constructor(code: HealthFailureCode) {
    super("The local API health check is unavailable.");
    this.name = "HealthClientError";
    this.code = code;
  }
}

export type HealthFetcher = (
  input: string | URL | Request,
  init?: RequestInit,
) => Promise<Response>;

export interface GetApiHealthOptions {
  readonly apiBaseUrl: URL;
  readonly fetcher?: HealthFetcher;
  readonly timeoutMilliseconds?: number;
}

export async function getApiHealth({
  apiBaseUrl,
  fetcher = fetch,
  timeoutMilliseconds = 1_500,
}: GetApiHealthOptions): Promise<HealthResponse> {
  const endpoint = new URL("/api/v1/health/live", apiBaseUrl);

  try {
    const response = await fetcher(endpoint, {
      method: "GET",
      headers: { Accept: "application/json" },
      cache: "no-store",
      signal: AbortSignal.timeout(timeoutMilliseconds),
    });

    if (!response.ok) {
      throw new HealthClientError("http");
    }

    const parsed = healthResponseSchema.safeParse(await response.json());
    if (!parsed.success) {
      throw new HealthClientError("contract");
    }

    return parsed.data;
  } catch (error: unknown) {
    if (error instanceof HealthClientError) {
      throw error;
    }
    throw new HealthClientError("transport");
  }
}

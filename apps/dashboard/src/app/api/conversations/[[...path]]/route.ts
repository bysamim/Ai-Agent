import { getDashboardServerConfig } from "@/config/server";

interface RouteContext {
  readonly params: Promise<{ readonly path?: readonly string[] }>;
}

async function proxy(
  request: Request,
  context: RouteContext,
): Promise<Response> {
  const { path = [] } = await context.params;
  const { apiBaseUrl } = getDashboardServerConfig();
  const endpoint = new URL(
    `/api/v1/conversations${path.length ? `/${path.map(encodeURIComponent).join("/")}` : ""}`,
    apiBaseUrl,
  );
  endpoint.search = new URL(request.url).search;

  try {
    const upstream = await fetch(endpoint, {
      method: request.method,
      headers: {
        Accept: request.headers.get("accept") ?? "application/json",
        ...(request.headers.has("content-type")
          ? { "Content-Type": request.headers.get("content-type")! }
          : {}),
      },
      ...(request.method === "GET" || request.method === "HEAD"
        ? {}
        : { body: await request.arrayBuffer() }),
      cache: "no-store",
      signal: request.signal,
    });

    return new Response(upstream.body, {
      status: upstream.status,
      headers: {
        "Content-Type":
          upstream.headers.get("content-type") ?? "application/json",
        "Cache-Control": "no-store",
      },
    });
  } catch {
    return Response.json(
      {
        error: {
          code: "proxy.unavailable",
          message: "The local API is unavailable",
        },
      },
      { status: 503 },
    );
  }
}

export const dynamic = "force-dynamic";
export const GET = proxy;
export const POST = proxy;
export const PATCH = proxy;
export const DELETE = proxy;

import { z } from "zod";

const loopbackHosts = new Set(["127.0.0.1", "localhost", "[::1]"]);

const apiUrlSchema = z
  .string()
  .url()
  .transform((value, context) => {
    const url = new URL(value);

    if (url.protocol !== "http:") {
      context.addIssue({
        code: "custom",
        message: "API URL must use HTTP",
      });
      return z.NEVER;
    }
    if (!loopbackHosts.has(url.hostname)) {
      context.addIssue({
        code: "custom",
        message: "API URL must use a loopback host",
      });
      return z.NEVER;
    }
    if (url.username || url.password || url.search || url.hash) {
      context.addIssue({
        code: "custom",
        message: "API URL cannot contain credentials, query, or fragment",
      });
      return z.NEVER;
    }

    url.pathname = url.pathname.replace(/\/+$/, "");
    return url;
  });

export interface DashboardServerConfig {
  readonly apiBaseUrl: URL;
}

export function parseApiBaseUrl(value: string): URL {
  return apiUrlSchema.parse(value);
}

export function getDashboardServerConfig(
  environment: Readonly<Record<string, string | undefined>> = process.env,
): DashboardServerConfig {
  return {
    apiBaseUrl: parseApiBaseUrl(
      environment.AIOS_DASHBOARD_API_URL ?? "http://127.0.0.1:8000",
    ),
  };
}

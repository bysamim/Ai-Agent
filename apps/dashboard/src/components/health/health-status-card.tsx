import { CircleAlert, LoaderCircle, Radio } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export type HealthStatus =
  | { readonly state: "loading" }
  | {
      readonly state: "online";
      readonly service: string;
      readonly version: string;
    }
  | { readonly state: "offline" };

export interface HealthStatusCardProps {
  readonly status: HealthStatus;
}

export function HealthStatusCard({ status }: HealthStatusCardProps) {
  const isLoading = status.state === "loading";
  const titleId = `api-health-${status.state}`;

  return (
    <Card aria-labelledby={titleId} aria-busy={isLoading || undefined}>
      <CardHeader className="flex grid-cols-[1fr_auto] items-start">
        <div className="grid gap-1">
          <CardTitle id={titleId}>Local API</CardTitle>
          <CardDescription>FastAPI service connection</CardDescription>
        </div>
        {status.state === "online" ? (
          <Badge variant="success">
            <Radio aria-hidden="true" className="size-3" />
            Online
          </Badge>
        ) : status.state === "offline" ? (
          <Badge variant="warning">
            <CircleAlert aria-hidden="true" className="size-3" />
            Unavailable
          </Badge>
        ) : (
          <Badge variant="secondary">
            <LoaderCircle
              aria-hidden="true"
              className="size-3 motion-safe:animate-spin"
            />
            Checking
          </Badge>
        )}
      </CardHeader>
      <CardContent>
        {status.state === "online" ? (
          <dl className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <dt className="text-muted-foreground">Service</dt>
              <dd className="mt-1 font-medium">{status.service}</dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Version</dt>
              <dd className="mt-1 font-mono text-xs">{status.version}</dd>
            </div>
          </dl>
        ) : status.state === "offline" ? (
          <p className="text-muted-foreground text-sm leading-6">
            Start the local API to enable dashboard connectivity. The dashboard
            remains available.
          </p>
        ) : (
          <p className="text-muted-foreground text-sm leading-6" role="status">
            Checking the local API connection…
          </p>
        )}
      </CardContent>
    </Card>
  );
}

import { Suspense } from "react";

import { AppShell } from "@/components/app-shell";
import { ApiHealthPanel } from "@/components/health/api-health-panel";
import { HealthStatusCard } from "@/components/health/health-status-card";

export const dynamic = "force-dynamic";

export default function HomePage() {
  return (
    <AppShell
      healthPanel={
        <Suspense fallback={<HealthStatusCard status={{ state: "loading" }} />}>
          <ApiHealthPanel />
        </Suspense>
      }
    />
  );
}

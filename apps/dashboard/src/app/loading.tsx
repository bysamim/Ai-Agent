import { AppShell } from "@/components/app-shell";
import { HealthStatusCard } from "@/components/health/health-status-card";

export default function Loading() {
  return (
    <AppShell
      healthPanel={<HealthStatusCard status={{ state: "loading" }} />}
    />
  );
}

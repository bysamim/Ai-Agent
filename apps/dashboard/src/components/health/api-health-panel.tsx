import {
  HealthStatusCard,
  type HealthStatus,
} from "@/components/health/health-status-card";
import { getDashboardServerConfig } from "@/config/server";
import { getApiHealth } from "@/lib/api/health";

export async function ApiHealthPanel() {
  let status: HealthStatus;

  try {
    const config = getDashboardServerConfig();
    const health = await getApiHealth({ apiBaseUrl: config.apiBaseUrl });
    status = {
      state: "online",
      service: health.service,
      version: health.version,
    };
  } catch {
    status = { state: "offline" };
  }

  return <HealthStatusCard status={status} />;
}

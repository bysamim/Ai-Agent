import { LoaderCircle } from "lucide-react";

import { AppShell } from "@/components/app-shell";

export default function Loading() {
  return (
    <AppShell>
      <div
        role="status"
        className="text-muted-foreground flex min-h-[calc(100svh-4rem)] items-center justify-center gap-2 text-sm"
      >
        <LoaderCircle aria-hidden="true" className="size-4 animate-spin" />
        Checking the local API connection
      </div>
    </AppShell>
  );
}

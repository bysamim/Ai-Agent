import { AppShell } from "@/components/app-shell";
import { ChatWorkspace } from "@/components/chat/chat-workspace";

export const dynamic = "force-dynamic";

export default function HomePage() {
  return (
    <AppShell>
      <ChatWorkspace />
    </AppShell>
  );
}

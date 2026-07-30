import {
  BrainCircuit,
  FileText,
  MessageSquare,
  Settings,
  Sparkles,
} from "lucide-react";
import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

const navigation = [
  { label: "Chat", icon: MessageSquare, active: true },
  { label: "Documents", icon: FileText, active: false },
  { label: "Memory", icon: BrainCircuit, active: false },
  { label: "Settings", icon: Settings, active: false },
] as const;

export interface AppShellProps {
  readonly children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  return (
    <div className="bg-background text-foreground min-h-svh">
      <a
        href="#main-content"
        className="bg-primary text-primary-foreground fixed top-3 left-3 z-50 -translate-y-20 rounded-lg px-4 py-2 text-sm font-semibold transition-transform focus:translate-y-0"
      >
        Skip to content
      </a>

      <aside className="border-border bg-sidebar md:fixed md:inset-y-0 md:left-0 md:w-56 md:border-r">
        <div className="border-border flex h-16 items-center gap-3 border-b px-5">
          <span className="bg-primary text-primary-foreground grid size-9 place-items-center rounded-xl shadow-sm">
            <Sparkles aria-hidden="true" className="size-4" />
          </span>
          <div>
            <p className="text-sm font-bold tracking-tight">AI-OS</p>
            <p className="text-muted-foreground text-xs">Local assistant</p>
          </div>
        </div>

        <nav
          aria-label="Primary navigation"
          className="flex gap-1 overflow-x-auto p-3 md:grid md:overflow-visible"
        >
          {navigation.map(({ active, icon: Icon, label }) =>
            active ? (
              <a
                key={label}
                href="#chat"
                aria-current="page"
                className="bg-sidebar-accent text-sidebar-accent-foreground focus-visible:ring-ring flex shrink-0 items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium outline-none focus-visible:ring-2"
              >
                <Icon aria-hidden="true" className="size-4" />
                {label}
              </a>
            ) : (
              <span
                key={label}
                aria-disabled="true"
                className={cn(
                  "text-muted-foreground flex shrink-0 cursor-not-allowed items-center gap-3 rounded-lg px-3 py-2.5 text-sm opacity-60",
                )}
                title="Available in a future milestone"
              >
                <Icon aria-hidden="true" className="size-4" />
                {label}
              </span>
            ),
          )}
        </nav>
      </aside>

      <div className="md:pl-56">
        <header className="border-border bg-background/85 flex h-16 items-center justify-between border-b px-5 backdrop-blur md:px-6">
          <div>
            <p className="text-muted-foreground text-xs font-medium">
              Workspace
            </p>
            <p className="text-sm font-semibold">Personal AI</p>
          </div>
          <Badge variant="outline">
            <span
              aria-hidden="true"
              className="bg-status-success size-1.5 rounded-full"
            />
            Local mode
          </Badge>
        </header>

        <main id="main-content">
          <div id="chat">{children}</div>
        </main>
      </div>
    </div>
  );
}

import {
  Bot,
  BrainCircuit,
  FileText,
  LayoutDashboard,
  ListTodo,
  Settings,
  Sparkles,
  Workflow,
} from "lucide-react";
import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

const navigation = [
  { label: "Overview", icon: LayoutDashboard, active: true },
  { label: "Tasks", icon: ListTodo, active: false },
  { label: "Agents", icon: Bot, active: false },
  { label: "Documents", icon: FileText, active: false },
  { label: "Memory", icon: BrainCircuit, active: false },
  { label: "Automation", icon: Workflow, active: false },
  { label: "Settings", icon: Settings, active: false },
] as const;

export interface AppShellProps {
  readonly healthPanel: ReactNode;
}

export function AppShell({ healthPanel }: AppShellProps) {
  return (
    <div className="bg-background text-foreground min-h-svh">
      <a
        href="#main-content"
        className="bg-primary text-primary-foreground fixed top-3 left-3 z-50 -translate-y-20 rounded-lg px-4 py-2 text-sm font-semibold transition-transform focus:translate-y-0"
      >
        Skip to content
      </a>

      <aside className="border-border bg-sidebar md:fixed md:inset-y-0 md:left-0 md:w-64 md:border-r">
        <div className="border-border flex h-16 items-center gap-3 border-b px-5">
          <span className="bg-primary text-primary-foreground grid size-9 place-items-center rounded-xl shadow-sm">
            <Sparkles aria-hidden="true" className="size-4" />
          </span>
          <div>
            <p className="text-sm font-bold tracking-tight">AI-OS</p>
            <p className="text-muted-foreground text-xs">Local control plane</p>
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
                href="#overview"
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

      <div className="md:pl-64">
        <header className="border-border bg-background/85 flex min-h-16 items-center justify-between border-b px-5 backdrop-blur md:px-8">
          <div>
            <p className="text-muted-foreground text-xs font-medium">
              Workspace
            </p>
            <p className="text-sm font-semibold">Personal AI operations</p>
          </div>
          <Badge variant="outline">
            <span
              aria-hidden="true"
              className="bg-status-success size-1.5 rounded-full"
            />
            Local mode
          </Badge>
        </header>

        <main id="main-content" className="p-5 md:p-8">
          <div id="overview" className="mx-auto grid max-w-6xl gap-8">
            <section aria-labelledby="overview-title">
              <p className="text-primary mb-2 text-xs font-semibold tracking-[0.16em] uppercase">
                System overview
              </p>
              <h1
                id="overview-title"
                className="max-w-3xl text-3xl font-bold tracking-tight text-balance md:text-5xl"
              >
                Your local intelligence workspace.
              </h1>
              <p className="text-muted-foreground mt-4 max-w-2xl text-base leading-7">
                A private control plane for agents, knowledge, and automated
                work—built to run on this Mac.
              </p>
            </section>

            <section
              aria-labelledby="services-title"
              className="grid gap-4 md:grid-cols-2"
            >
              <div className="md:col-span-2">
                <h2 id="services-title" className="text-sm font-semibold">
                  System services
                </h2>
                <p className="text-muted-foreground mt-1 text-sm">
                  Live status from local AI-OS processes.
                </p>
              </div>
              {healthPanel}
              <div className="border-border bg-muted/20 rounded-2xl border border-dashed p-5">
                <Badge variant="secondary">Next milestone</Badge>
                <h3 className="mt-4 text-sm font-semibold">Model runtime</h3>
                <p className="text-muted-foreground mt-2 text-sm leading-6">
                  Ollama and local model status will appear after the model
                  gateway is implemented.
                </p>
              </div>
            </section>
          </div>
        </main>
      </div>
    </div>
  );
}

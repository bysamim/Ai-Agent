"use client";

import { CircleAlert } from "lucide-react";
import { useEffect } from "react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

interface ErrorPageProps {
  readonly error: Error & { readonly digest?: string };
  readonly reset: () => void;
}

export default function ErrorPage({ error, reset }: ErrorPageProps) {
  useEffect(() => {
    console.error("Dashboard route failed", { name: error.name });
  }, [error]);

  return (
    <main className="bg-background grid min-h-svh place-items-center p-5">
      <Card className="w-full max-w-lg" aria-labelledby="route-error-title">
        <CardHeader>
          <span className="bg-status-warning/10 text-status-warning mb-2 grid size-10 place-items-center rounded-xl">
            <CircleAlert aria-hidden="true" className="size-5" />
          </span>
          <CardTitle id="route-error-title">Dashboard unavailable</CardTitle>
          <CardDescription>
            The local dashboard could not finish loading. Your data was not
            changed.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Button type="button" onClick={reset}>
            Try again
          </Button>
        </CardContent>
      </Card>
    </main>
  );
}

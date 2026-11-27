import { Compass, Home, LayoutGrid } from "lucide-react";
import { LinkButton } from "../components/ui";

export function NotFound() {
  return (
    <div className="flex min-h-[65vh] flex-col items-center justify-center text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-3xl border border-white/10 bg-white/[0.04] text-accent">
        <Compass className="h-7 w-7" />
      </div>
      <p className="mt-6 font-mono text-[11px] uppercase tracking-[0.28em] text-slate-500">404 · off the path</p>
      <h1 className="mt-2 text-3xl font-semibold tracking-tight text-white">This page is not part of the route</h1>
      <p className="mt-2 max-w-md text-sm leading-6 text-slate-400">
        The link may be old or mistyped. Your progress is safe — pick up from the dashboard or jump back into the curriculum.
      </p>
      <div className="mt-6 flex flex-wrap items-center justify-center gap-2.5">
        <LinkButton to="/dashboard" variant="primary" icon={<Home className="h-4 w-4" />}>
          Go to dashboard
        </LinkButton>
        <LinkButton to="/curriculum" variant="secondary" icon={<LayoutGrid className="h-4 w-4" />}>
          Open curriculum
        </LinkButton>
      </div>
    </div>
  );
}

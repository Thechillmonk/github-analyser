"use client";

import { ReactNode, useState } from "react";

export function SectionHeader({ children }: { children: ReactNode }) {
  return (
    <h2 className="font-grotesk mb-4 text-xl font-semibold text-zinc-200">{children}</h2>
  );
}

export function StatCard({ label, value, sub }: { label: string; value: ReactNode; sub?: string }) {
  return (
    <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
      <div className="text-[0.7rem] font-medium uppercase tracking-[0.1em] text-zinc-500">{label}</div>
      <div className="font-grotesk mt-1 text-3xl font-bold text-amber-400">{value}</div>
      {sub ? <div className="mt-1 text-xs text-zinc-500">{sub}</div> : null}
    </div>
  );
}

export function ScoreBar({
  label,
  value,
  max,
  detail,
}: {
  label: string;
  value: number;
  max: number;
  detail?: string;
}) {
  return (
    <div className="w-full">
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-zinc-300">{label}</span>
        <span className="text-xs text-zinc-500">
          {value}/{max}
        </span>
      </div>
      <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-zinc-800">
        <div
          className="h-full rounded-full bg-amber-400 transition-all"
          style={{ width: `${Math.min(100, (value / max) * 100)}%` }}
        />
      </div>
      {detail ? <div className="mt-1 text-xs text-zinc-500">{detail}</div> : null}
    </div>
  );
}

export function Avatar({
  url,
  username,
  className = "",
}: {
  url: string;
  username: string;
  className?: string;
}) {
  const [index, setIndex] = useState(0);
  const [broken, setBroken] = useState(false);
  const candidates = [
    url,
    `https://avatars.githubusercontent.com/${username}`,
    `https://github.com/${username}.png`,
  ].filter((value, i, all) => value && all.indexOf(value) === i);

  if (broken) {
    return (
      <div
        className={`flex items-center justify-center rounded-full border border-zinc-700 bg-zinc-800 font-grotesk font-bold text-amber-400 ${className}`}
      >
        {(username[0] ?? "?").toUpperCase()}
      </div>
    );
  }

  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={candidates[index]}
      alt={username}
      className={`object-cover ${className}`}
      onError={() => {
        if (index < candidates.length - 1) setIndex(index + 1);
        else setBroken(true);
      }}
    />
  );
}

export function UserCard({
  avatarUrl,
  name,
  username,
  bio,
  followers,
  following,
  publicRepos,
}: {
  avatarUrl: string;
  name: string;
  username: string;
  bio: string;
  followers: number;
  following: number;
  publicRepos: number;
}) {
  return (
    <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
      <div className="flex items-start gap-4">
        <Avatar url={avatarUrl} username={username} className="h-16 w-16 rounded-full border border-zinc-700" />
        <div>
          <div className="font-grotesk text-xl font-bold">{name || username}</div>
          <div className="text-sm text-zinc-500">@{username}</div>
          {bio ? <p className="mt-1 max-w-[520px] text-sm text-zinc-400">{bio}</p> : null}
          <div className="mt-2 text-xs text-zinc-500">
            {followers} followers · {following} following · {publicRepos} public repos
          </div>
        </div>
      </div>
    </div>
  );
}

export function Pill({ children }: { children: ReactNode }) {
  return (
    <span className="rounded-full bg-amber-400/10 px-3 py-1 text-xs font-medium text-amber-300">
      {children}
    </span>
  );
}

const PRIORITY_COLORS: Record<string, string> = {
  high: "bg-red-400/10 text-red-300",
  medium: "bg-amber-400/10 text-amber-300",
  low: "bg-zinc-400/10 text-zinc-300",
  info: "bg-emerald-400/10 text-emerald-300",
};

export function PriorityPill({ priority }: { priority: string }) {
  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-medium ${PRIORITY_COLORS[priority] ?? PRIORITY_COLORS.info}`}
    >
      {priority}
    </span>
  );
}

export function ErrorBox({ message }: { message: string }) {
  return (
    <div className="my-4 flex w-full items-center gap-2 rounded-xl border border-red-800/60 bg-red-950/40 px-4 py-3 text-sm text-red-300">
      <svg viewBox="0 0 24 24" className="h-4 w-4 shrink-0 fill-current" aria-hidden>
        <path d="M12 2 1 21h22L12 2Zm1 14h-2v2h2v-2Zm0-6h-2v4h2v-4Z" />
      </svg>
      {message}
    </div>
  );
}

export function LoadingBox() {
  return (
    <div className="flex items-center justify-center gap-3 py-12 text-zinc-400">
      <svg className="h-5 w-5 animate-spin text-amber-400" viewBox="0 0 24 24" fill="none" aria-hidden>
        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 0 1 8-8v4a4 4 0 0 0-4 4H4z" />
      </svg>
      Analyzing on GitHub…
    </div>
  );
}

export function EmptyBox({ message }: { message: string }) {
  return <div className="py-12 text-center text-zinc-500">{message}</div>;
}

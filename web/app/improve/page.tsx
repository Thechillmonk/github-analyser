"use client";

import { useState } from "react";

import { ApiError, GAP_LABELS, ImprovePayload, getImprovement, validateUsername } from "@/lib/api";
import { EmptyBox, ErrorBox, LoadingBox, Pill, PriorityPill, SectionHeader, StatCard, UserCard } from "@/components/ui";

export default function ImprovePage() {
  const [username, setUsername] = useState("");
  const [data, setData] = useState<ImprovePayload | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function run() {
    const issue = validateUsername(username);
    if (issue) {
      setError(issue);
      return;
    }
    setLoading(true);
    setError("");
    try {
      setData(await getImprovement(username));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  const user = data?.user;

  return (
    <>
      <SectionHeader>Profile Improvement</SectionHeader>
      <div className="flex gap-3">
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && run()}
          placeholder="GitHub username"
          className="w-72 rounded-xl border border-zinc-800 bg-zinc-900 px-4 py-2 text-sm outline-none focus:border-amber-400"
        />
        <button
          onClick={run}
          className="rounded-xl bg-amber-500 px-5 py-2 text-sm font-semibold text-black hover:bg-amber-400"
        >
          Analyze
        </button>
      </div>

      {error ? <ErrorBox message={error} /> : null}
      {loading ? (
        <LoadingBox />
      ) : !data || !user ? (
        <EmptyBox message={!error ? "No analysis yet — enter a username to see improvement opportunities." : ""} />
      ) : (
        <div className="mt-6 flex flex-col gap-4">
          <div className="grid gap-4 lg:grid-cols-3">
            <div className="lg:col-span-1">
              <UserCard
                avatarUrl={user.avatar_url}
                name={user.name || user.username}
                username={user.username}
                bio={user.bio}
                followers={user.followers}
                following={user.following}
                publicRepos={user.public_repos}
              />
            </div>
            <StatCard label="Improvement Score" value={data.improvement_score} sub="vs top-developer benchmarks" />
            <StatCard label="Developer Score" value={user.score} />
          </div>

          <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
            <SectionHeader>Gap Analysis vs Top Developers</SectionHeader>
            <div className="flex flex-col gap-4">
              {Object.entries(data.gaps).map(([key, gap]) => (
                <div key={key}>
                  <div className="flex items-center justify-between text-sm">
                    <span className="font-medium text-zinc-300">{GAP_LABELS[key] ?? key}</span>
                    <span className="text-xs text-zinc-500">{gap.pct}% of benchmark</span>
                  </div>
                  <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-zinc-800">
                    <div
                      className="h-full rounded-full bg-amber-400"
                      style={{ width: `${Math.min(100, gap.pct)}%` }}
                    />
                  </div>
                  <div className="mt-1 text-xs text-zinc-500">
                    You: {gap.user} · Benchmark: {gap.benchmark} · Gap: {gap.gap}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
              <SectionHeader>Top Developer Benchmarks</SectionHeader>
              {data.benchmarks.map((b) => (
                <div key={b.username} className="flex items-center gap-3 border-b border-zinc-800 py-2.5 last:border-b-0">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={b.avatar_url}
                    alt={b.username}
                    className="h-8 w-8 rounded-full border border-zinc-700"
                  />
                  <div>
                    <div className="text-sm font-medium text-zinc-200">{b.username}</div>
                    <div className="text-xs text-zinc-500">
                      {b.followers} followers · {b.score} score
                    </div>
                  </div>
                  <span className="ml-auto rounded-full bg-amber-400/10 px-3 py-1 text-xs font-medium text-amber-300">
                    {b.score}
                  </span>
                </div>
              ))}
            </div>

            <div className="flex flex-col gap-3">
              <SectionHeader>Improvement Roadmap</SectionHeader>
              {data.suggestions.map((s) => (
                <div key={s.title} className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
                  <div className="flex gap-2">
                    <Pill>{s.category}</Pill>
                    <PriorityPill priority={s.priority} />
                  </div>
                  <h3 className="font-grotesk mt-3 text-lg font-semibold">{s.title}</h3>
                  <p className="mt-1 text-sm text-zinc-400">Current: {s.current}</p>
                  <p className="text-sm text-amber-300">Target: {s.target}</p>
                  <div className="mt-3">
                    <div className="text-sm font-semibold text-zinc-300">Tips</div>
                    <ul className="mt-1 space-y-1">
                      {s.tips.map((tip) => (
                        <li key={tip} className="flex items-start gap-2 text-sm text-zinc-400">
                          <svg viewBox="0 0 24 24" className="mt-0.5 h-4 w-4 shrink-0 fill-emerald-400" aria-hidden>
                            <path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm-1.2 14.5-4-4 1.4-1.4 2.6 2.6 5.6-5.6 1.4 1.4-7 7Z" />
                          </svg>
                          {tip}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
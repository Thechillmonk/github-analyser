"use client";

import { useState } from "react";

import { ApiError, ReposPayload, computeRepoStats, getRepositories, validateUsername } from "@/lib/api";
import { EmptyBox, ErrorBox, LoadingBox, SectionHeader, StatCard } from "@/components/ui";
import { LanguageDonut, ReposBarChart } from "@/components/charts";

export default function RepositoriesPage() {
  const [username, setUsername] = useState("");
  const [data, setData] = useState<ReposPayload | null>(null);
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
      setData(await getRepositories(username));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  const repos = data?.repositories ?? [];
  const stats = data ? computeRepoStats(data) : null;

  return (
    <>
      <SectionHeader>Repository Analytics</SectionHeader>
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
      ) : !data || !stats ? (
        <EmptyBox message={!error ? "No analysis yet — enter a username and hit Analyze." : ""} />
      ) : (
        <div className="mt-6 flex flex-col gap-4">
          <div className="grid gap-4 sm:grid-cols-3">
            <StatCard label="Repositories" value={stats.total} />
            <StatCard label="Total Stars" value={stats.stars} />
            <StatCard label="Languages" value={stats.languages} />
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
              <SectionHeader>Stars vs Forks</SectionHeader>
              <ReposBarChart repos={repos} />
            </div>
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
              <SectionHeader>Language Distribution</SectionHeader>
              <LanguageDonut repos={repos} />
            </div>
          </div>
          <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
            <SectionHeader>Repository Details</SectionHeader>
            {repos.map((r) => (
              <div
                key={r.name}
                className="flex items-center justify-between gap-4 border-b border-zinc-800 py-3 last:border-b-0"
              >
                <div>
                  <div className="font-medium text-zinc-200">{r.name}</div>
                  <div className="text-xs text-zinc-500">{r.language ?? "unknown"}</div>
                </div>
                <div className="text-xs text-zinc-400">
                  {r.stars} ★ · {r.forks} forks · {r.commits} commits · {r.contributors} contributors
                </div>
                <span className="rounded-full bg-amber-400/10 px-3 py-1 text-xs font-medium text-amber-300">
                  Q {r.quality_score}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </>
  );
}
"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";

import {
  ApiError,
  ComparePayload,
  communityStats,
  factorWinners,
  getCompare,
  languageSets,
  validateUsername,
} from "@/lib/api";
import { EmptyBox, ErrorBox, LoadingBox, Pill, SectionHeader, UserCard } from "@/components/ui";
import { CompareRadarChart } from "@/components/charts";
import FactorCompareBar from "@/components/FactorCompareBar";

const ROWS: { label: string; pick: (d: ComparePayload) => [string, string] }[] = [
  { label: "Total Score", pick: (d) => [String(d.user1.score.total_score), String(d.user2.score.total_score)] },
  { label: "Repositories", pick: (d) => [String(d.user1.repositories), String(d.user2.repositories)] },
  { label: "Followers", pick: (d) => [String(d.user1.profile.followers), String(d.user2.profile.followers)] },
  { label: "Following", pick: (d) => [String(d.user1.profile.following), String(d.user2.profile.following)] },
  { label: "Public Repos", pick: (d) => [String(d.user1.profile.public_repos), String(d.user2.profile.public_repos)] },
  { label: "Total Commits", pick: (d) => [String(communityStats(d.user1).commits), String(communityStats(d.user2).commits)] },
  { label: "Total Contributors", pick: (d) => [String(communityStats(d.user1).contributors), String(communityStats(d.user2).contributors)] },
  { label: "Avg Repo Quality", pick: (d) => [String(communityStats(d.user1).avgQuality), String(communityStats(d.user2).avgQuality)] },
  { label: "Top Repo", pick: (d) => [communityStats(d.user1).topRepo, communityStats(d.user2).topRepo] },
];

function Content() {
  const searchParams = useSearchParams();
  const paramA = searchParams.get("a") ?? "";
  const paramB = searchParams.get("b") ?? "";
  const [user1, setUser1] = useState(paramA);
  const [user2, setUser2] = useState(paramB);
  const [data, setData] = useState<ComparePayload | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  async function run(name1: string, name2: string) {
    const issue = validateUsername(name1) || validateUsername(name2);
    if (issue) {
      setError(issue);
      return;
    }
    setLoading(true);
    setError("");
    try {
      setData(await getCompare(name1, name2));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (paramA && paramB) {
      // Intentional fetch-on-param-change: deep links /compare?a=X&b=Y auto-run.
      // eslint-disable-next-line react-hooks/set-state-in-effect
      void run(paramA, paramB);
    }
  }, [paramA, paramB]);

  async function copyLink() {
    const name1 = user1.trim();
    const name2 = user2.trim();
    if (!name1 || !name2) return;
    const url = `${window.location.origin}/compare?a=${encodeURIComponent(name1)}&b=${encodeURIComponent(name2)}`;
    try {
      await navigator.clipboard.writeText(url);
      window.history.replaceState(null, "", `?a=${encodeURIComponent(name1)}&b=${encodeURIComponent(name2)}`);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      /* clipboard unavailable */
    }
  }

  const factors = data ? factorWinners(data.user1.score, data.user2.score) : [];
  const wins1 = factors.filter((f) => f.winner === 1).length;
  const wins2 = factors.filter((f) => f.winner === 2).length;
  const ties = factors.length - wins1 - wins2;
  const margin = data ? Math.abs(data.user1.score.total_score - data.user2.score.total_score) : 0;
  const verdict = data
    ? wins1 > wins2
      ? `${data.user1.username} leads ${wins1} of ${factors.length} factors · +${margin} pts`
      : wins2 > wins1
        ? `${data.user2.username} leads ${wins2} of ${factors.length} factors · +${margin} pts`
        : `Tied ${wins1}–${wins2} · ${ties} factor${ties === 1 ? "" : "s"} even`
    : "";
  const stack = data ? languageSets(data.user1, data.user2) : null;

  return (
    <>
      <SectionHeader>Developer Comparison</SectionHeader>
      <div className="flex flex-wrap items-center gap-3">
        <input
          value={user1}
          onChange={(e) => setUser1(e.target.value)}
          placeholder="Developer I"
          className="w-52 rounded-xl border border-zinc-800 bg-zinc-900 px-4 py-2 text-sm outline-none focus:border-amber-400"
        />
        <span className="text-zinc-500">vs</span>
        <input
          value={user2}
          onChange={(e) => setUser2(e.target.value)}
          placeholder="Developer II"
          className="w-52 rounded-xl border border-zinc-800 bg-zinc-900 px-4 py-2 text-sm outline-none focus:border-amber-400"
        />
        <button
          onClick={() => run(user1, user2)}
          className="rounded-xl bg-amber-500 px-5 py-2 text-sm font-semibold text-black hover:bg-amber-400"
        >
          Compare
        </button>
        <button
          onClick={copyLink}
          className="rounded-xl border border-zinc-700 px-5 py-2 text-sm font-medium text-zinc-300 transition-colors hover:border-amber-400/60 hover:text-amber-300"
        >
          {copied ? "Copied ✓" : "Copy link"}
        </button>
      </div>

      {error ? <ErrorBox message={error} /> : null}
      {loading ? (
        <LoadingBox />
      ) : !data ? (
        <EmptyBox message={!error ? "Enter two usernames to compare developers." : ""} />
      ) : (
        <div className="mt-6 flex flex-col gap-4">
          <div className="grid gap-4 lg:grid-cols-2">
            <UserCard
              avatarUrl={data.user1.profile.avatar_url}
              name={data.user1.profile.name || data.user1.username}
              username={data.user1.username}
              bio={data.user1.profile.bio}
              followers={data.user1.profile.followers}
              following={data.user1.profile.following}
              publicRepos={data.user1.profile.public_repos}
            />
            <UserCard
              avatarUrl={data.user2.profile.avatar_url}
              name={data.user2.profile.name || data.user2.username}
              username={data.user2.username}
              bio={data.user2.profile.bio}
              followers={data.user2.profile.followers}
              following={data.user2.profile.following}
              publicRepos={data.user2.profile.public_repos}
            />
          </div>
          <div className="rounded-2xl border border-amber-400/30 bg-zinc-900/60 p-5">
            <div className="flex items-center justify-between">
              <SectionHeader>Verdict</SectionHeader>
              <span className="font-grotesk text-lg font-semibold text-amber-300">{verdict}</span>
            </div>
            <div className="mt-4 flex flex-col gap-4">
              {factors.map((f) => (
                <FactorCompareBar
                  key={f.key}
                  label={f.label}
                  value1={f.value1}
                  value2={f.value2}
                  max={f.max}
                  winner={f.winner}
                />
              ))}
            </div>
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
              <SectionHeader>Score Radar</SectionHeader>
              <CompareRadarChart score1={data.user1.score} score2={data.user2.score} />
            </div>
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
              <SectionHeader>Technology Stack</SectionHeader>
              <div className="flex flex-col gap-4">
                <div>
                  <div className="text-xs uppercase tracking-wide text-zinc-500">Shared</div>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {stack && stack.shared.length > 0 ? (
                      stack.shared.map((l) => <Pill key={l}>{l}</Pill>)
                    ) : (
                      <span className="text-sm text-zinc-600">None</span>
                    )}
                  </div>
                </div>
                <div>
                  <div className="text-xs uppercase tracking-wide text-zinc-500">Unique to {data.user1.username}</div>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {stack && stack.onlyUser1.length > 0 ? (
                      stack.onlyUser1.map((l) => <Pill key={l}>{l}</Pill>)
                    ) : (
                      <span className="text-sm text-zinc-600">None</span>
                    )}
                  </div>
                </div>
                <div>
                  <div className="text-xs uppercase tracking-wide text-zinc-500">Unique to {data.user2.username}</div>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {stack && stack.onlyUser2.length > 0 ? (
                      stack.onlyUser2.map((l) => <Pill key={l}>{l}</Pill>)
                    ) : (
                      <span className="text-sm text-zinc-600">None</span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
            <SectionHeader>Head-to-Head</SectionHeader>
            {ROWS.map((row) => {
              const [a, b] = row.pick(data);
              return (
                <div
                  key={row.label}
                  className="flex items-center gap-4 border-b border-zinc-800 py-3 last:border-b-0"
                >
                  <span className="w-1/3 font-medium text-zinc-300">{row.label}</span>
                  <span className="w-1/3 truncate text-amber-400" title={a}>
                    {a}
                  </span>
                  <span className="w-1/3 truncate text-indigo-400" title={b}>
                    {b}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </>
  );
}

export default function ComparePage() {
  return (
    <Suspense fallback={null}>
      <Content />
    </Suspense>
  );
}
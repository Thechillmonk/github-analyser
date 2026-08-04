"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";

import { ApiError, ProfilePayload, getProfile, validateUsername } from "@/lib/api";
import {
  EmptyBox,
  ErrorBox,
  LoadingBox,
  Pill,
  ScoreBar,
  SectionHeader,
  StatCard,
  UserCard,
} from "@/components/ui";
import { ScoreRadarChart } from "@/components/charts";

function Content() {
  const searchParams = useSearchParams();
  const initial = searchParams.get("u") ?? "";
  const [username, setUsername] = useState(initial);
  const [data, setData] = useState<ProfilePayload | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function run(name: string) {
    const issue = validateUsername(name);
    if (issue) {
      setError(issue);
      return;
    }
    setLoading(true);
    setError("");
    try {
      setData(await getProfile(name));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (initial) {
      // Intentional fetch-on-mount: home page deep-links via /profile?u=<name>.
      // eslint-disable-next-line react-hooks/set-state-in-effect
      void run(initial);
    }
  }, [initial]);

  const score = data?.developer_score;
  const profile = data?.profile;

  return (
    <>
      <SectionHeader>Profile Analysis</SectionHeader>
      <div className="flex gap-3">
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && run(username)}
          placeholder="GitHub username"
          className="w-72 rounded-xl border border-zinc-800 bg-zinc-900 px-4 py-2 text-sm outline-none focus:border-amber-400"
        />
        <button
          onClick={() => run(username)}
          className="rounded-xl bg-amber-500 px-5 py-2 text-sm font-semibold text-black hover:bg-amber-400"
        >
          Analyze
        </button>
      </div>

      {error ? <ErrorBox message={error} /> : null}
      {loading ? (
        <LoadingBox />
      ) : !data || !score || !profile ? (
        <EmptyBox message={!error ? "No analysis yet — enter a username and hit Analyze." : ""} />
      ) : (
        <div className="mt-6 flex flex-col gap-4">
          <UserCard
            avatarUrl={profile.avatar_url}
            name={profile.name || profile.login}
            username={profile.login}
            bio={profile.bio}
            followers={profile.followers}
            following={profile.following}
            publicRepos={profile.public_repos}
          />
          <div className="grid gap-4 sm:grid-cols-3">
            <StatCard label="Total Score" value={score.total_score} sub={`out of ${score.max_score}`} />
            <StatCard label="Repositories" value={data.repositories.length} />
            <StatCard label="Languages" value={Object.keys(data.technologies).length} />
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
              <SectionHeader>Score Breakdown</SectionHeader>
              <div className="flex flex-col gap-4">
                <ScoreBar label="Repository Quality" value={score.repository_quality} max={30} detail={score.repository_quality_detail} />
                <ScoreBar label="Activity" value={score.activity} max={20} detail={score.activity_detail} />
                <ScoreBar label="Stars" value={score.stars} max={20} detail={score.stars_detail} />
                <ScoreBar label="Followers" value={score.followers} max={15} detail={score.followers_detail} />
                <ScoreBar label="Consistency" value={score.consistency} max={15} detail={score.consistency_detail} />
              </div>
            </div>
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
              <SectionHeader>Score Radar</SectionHeader>
              <ScoreRadarChart score={score} />
            </div>
          </div>
          <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
            <SectionHeader>Technology Stack</SectionHeader>
            <div className="flex flex-wrap gap-2">
              {Object.entries(data.technologies).map(([lang, count]) => (
                <Pill key={lang}>
                  {lang} · {count}
                </Pill>
              ))}
            </div>
          </div>
          <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
            <SectionHeader>Repository Quality Scores</SectionHeader>
            <div className="flex flex-col gap-3">
              {data.repositories.map((repo) => (
                <ScoreBar
                  key={repo.name}
                  label={repo.name}
                  value={repo.quality_score}
                  max={100}
                  detail={`${repo.stars} stars · ${repo.forks} forks · ${repo.language ?? "unknown"}`}
                />
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export default function ProfilePage() {
  return (
    <Suspense fallback={null}>
      <Content />
    </Suspense>
  );
}
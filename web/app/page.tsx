"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";

const FEATURES = [
  {
    title: "Profile Analysis",
    body: "Developer score, score breakdown and technology stack.",
    href: "/profile",
    icon: (
      <path d="M12 12a5 5 0 1 0 0-10 5 5 0 0 0 0 10Zm0 2c-4 0-8 2-8 5v1h16v-1c0-3-4-5-8-5Z" />
    ),
  },
  {
    title: "Repository Analytics",
    body: "Quality scores, stars vs forks and language distribution.",
    href: "/repositories",
    icon: (
      <path d="M9 3H5a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h4V3Zm2 0h5a1 1 0 0 1 1 1v7l-2-1.2L13 11V4a1 1 0 0 1 1-1Z" />
    ),
  },
  {
    title: "Developer Comparison",
    body: "Head-to-head comparison of any two developers.",
    href: "/compare",
    icon: (
      <path d="M6 21l0-9m0 0-3 3m3-3 3 3m6-3L12 3l-3 3m9 3 3-3m-3 3-3-3m-3 9v9m0 0 3-3m-3 3-3-3" />
    ),
  },
  {
    title: "Profile Improvement",
    body: "Gap analysis against top developers and a growth roadmap.",
    href: "/improve",
    icon: <path d="M3 17l6-6 4 4 8-8m0 0v5m0-5h-5" />,
  },
];

export default function HomePage() {
  const [username, setUsername] = useState("");
  const router = useRouter();

  const analyze = () => {
    const name = username.trim();
    if (name) router.push(`/profile?u=${encodeURIComponent(name)}`);
  };

  return (
    <div className="flex flex-col items-center gap-10">
      <section className="flex flex-col items-center gap-5 py-10 text-center">
        <span className="rounded-full bg-amber-400/10 px-3 py-1 text-xs font-medium text-amber-300">
          Developer Analytics
        </span>
        <h1 className="font-grotesk max-w-3xl text-5xl font-bold leading-tight">
          Understand any GitHub developer
        </h1>
        <p className="max-w-[560px] text-zinc-400">
          Analyze profiles, repositories, technology stacks and growth — powered by real GitHub data.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            analyze();
          }}
          className="flex gap-3"
        >
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="e.g. torvalds"
            className="w-72 rounded-xl border border-zinc-800 bg-zinc-900 px-4 py-2 text-sm outline-none transition-colors focus:border-amber-400"
          />
          <button
            type="submit"
            className="rounded-xl bg-amber-500 px-5 py-2 text-sm font-semibold text-black transition-colors hover:bg-amber-400"
          >
            Analyze
          </button>
        </form>
      </section>

      <section className="w-full">
        <h2 className="font-grotesk mb-4 text-xl font-semibold">Features</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {FEATURES.map((f) => (
            <Link
              key={f.href}
              href={f.href}
              className="group rounded-2xl border border-zinc-800 bg-zinc-900/60 p-6 transition-colors hover:border-amber-400/50"
            >
              <svg viewBox="0 0 24 24" className="h-7 w-7 fill-amber-400" aria-hidden>
                {f.icon}
              </svg>
              <h3 className="font-grotesk mt-3 text-lg font-semibold">{f.title}</h3>
              <p className="mt-1 text-sm text-zinc-400">{f.body}</p>
              <span className="mt-3 inline-block text-sm text-amber-400">Open →</span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
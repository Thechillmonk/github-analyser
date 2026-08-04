"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { DeveloperScore, RepoAnalytics, SCORE_FACTORS } from "@/lib/api";

const TOOLTIP_STYLE = {
  backgroundColor: "#18181b",
  border: "1px solid #3f3f46",
  borderRadius: "0.75rem",
  fontSize: "0.8rem",
};

export function ScoreRadarChart({ score, height = 320 }: { score: DeveloperScore; height?: number }) {
  const data = SCORE_FACTORS.map((f) => ({
    factor: f.label,
    value: score[f.key] ?? 0,
  }));
  return (
    <div style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart data={data} outerRadius="70%">
          <PolarGrid stroke="#3f3f46" />
          <PolarAngleAxis dataKey="factor" tick={{ fill: "#a1a1aa", fontSize: 12 }} />
          <PolarRadiusAxis domain={[0, 30]} tick={false} axisLine={false} />
          <Radar dataKey="value" stroke="#fbbf24" fill="#f59e0b" fillOpacity={0.35} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function ReposBarChart({ repos, height = 320 }: { repos: RepoAnalytics[]; height?: number }) {
  const data = repos.map((r) => ({ name: r.name, Stars: r.stars, Forks: r.forks }));
  return (
    <div style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ left: 8, right: 8, top: 8, bottom: 40 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
          <XAxis
            dataKey="name"
            tick={{ fill: "#a1a1aa", fontSize: 11 }}
            angle={-35}
            textAnchor="end"
            interval={0}
          />
          <YAxis tick={{ fill: "#a1a1aa", fontSize: 11 }} />
          <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: "#27272a55" }} />
          <Legend wrapperStyle={{ fontSize: "0.8rem", color: "#a1a1aa" }} />
          <Bar dataKey="Stars" fill="#f59e0b" />
          <Bar dataKey="Forks" fill="#6366f1" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

const PIE_COLORS = [
  "#f59e0b",
  "#6366f1",
  "#10b981",
  "#ef4444",
  "#06b6d4",
  "#a855f7",
  "#84cc16",
  "#f97316",
  "#ec4899",
  "#14b8a6",
];

export function LanguageDonut({ repos, height = 320 }: { repos: RepoAnalytics[]; height?: number }) {
  const counts: Record<string, number> = {};
  for (const r of repos) {
    const lang = r.language ?? "unknown";
    counts[lang] = (counts[lang] ?? 0) + 1;
  }
  const data = Object.entries(counts).map(([name, value]) => ({ name, value }));
  return (
    <div style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" innerRadius="55%" outerRadius="80%" paddingAngle={2}>
            {data.map((_, i) => (
              <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
            ))}
          </Pie>
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Legend wrapperStyle={{ fontSize: "0.8rem", color: "#a1a1aa" }} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

export function CompareRadarChart({ score1, score2, height = 340 }: { score1: DeveloperScore; score2: DeveloperScore; height?: number }) {
  const data = SCORE_FACTORS.map((f) => ({
    factor: f.label,
    "User 1": score1[f.key] ?? 0,
    "User 2": score2[f.key] ?? 0,
  }));
  return (
    <div style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart data={data} outerRadius="70%">
          <PolarGrid stroke="#3f3f46" />
          <PolarAngleAxis dataKey="factor" tick={{ fill: "#a1a1aa", fontSize: 12 }} />
          <PolarRadiusAxis domain={[0, 30]} tick={false} axisLine={false} />
          <Radar dataKey="User 1" stroke="#fbbf24" fill="#f59e0b" fillOpacity={0.25} />
          <Radar dataKey="User 2" stroke="#818cf8" fill="#6366f1" fillOpacity={0.25} />
          <Legend wrapperStyle={{ fontSize: "0.8rem", color: "#a1a1aa" }} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}

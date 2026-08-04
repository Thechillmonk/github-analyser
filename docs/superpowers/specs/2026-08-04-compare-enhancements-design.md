# Compare Section Enhancements — Design

Date: 2026-08-04
Status: Approved (chat)

## Goal

Extend the existing `/compare` page with four frontend-only features. No backend changes; all computations derive from data the compare API already returns (`ComparePayload`: two profiles, full repository lists, 5-factor developer scores).

## Features

1. **Verdict card (A1)**
   - Header strip: "X leads 3 of 5 factors · +12 pts" (tie handled: "Tied 2–2, one factor even").
   - One two-sided bar per factor (`FactorCompareBar`): amber fill for user 1 from the left, indigo fill for user 2 from the right, center divider, winner's value bolded. Values proportional to `value / (v1 + v2)`.
   - Winner determination per factor by raw value; totals computed from the same per-factor margins.

2. **Stack comparison (A2)**
   - Card with three pill groups: **Shared**, **Unique to X**, **Unique to Y**.
   - Computed from `repositories[].language` per user via a pure helper `languageSets` (set intersection / difference, case-insensitive).

3. **Shareable URL (A5)**
   - `/compare?a=X&b=Y` auto-runs the comparison on load (Suspense + `useSearchParams`, same fetch-on-mount pattern as `/profile?u=`).
   - "Copy link" button beside Compare: writes the current pair's deep-link to the clipboard and swaps the URL via `history.replaceState`.

4. **Community metrics (A6)**
   - Extend the head-to-head table with rows computed per user from their repo list: **Total Commits**, **Total Contributors**, **Avg Repo Quality** (rounded), **Top Repo** (highest stars).

## Files

- `web/lib/api.ts` — add pure helpers: `factorWinners(score1, score2)`, `languageSets(u1, u2)`, `communityStats(user)`. Reuse existing `SCORE_FACTORS` labels.
- `web/components/FactorCompareBar.tsx` — new presentational component (props: label, value1, value2, max).
- `web/app/compare/page.tsx` — wrap in Suspense, add `?a`/`?b` auto-load, verdict + stack cards, extra table rows, copy-link button.

## Error handling

Same as existing pattern: `ApiError` message in `ErrorBox`, per-run reset of data/error. Deep-link with only one of `a`/`b` present is ignored (no auto-run).

## Testing

- `tsc --noEmit` and `npm run lint` clean.
- Smoke test all pages via dev server; verify `/compare?a=torvalds&b=mojombo` renders 200 and triggers the auto-load path (API 403 expected without `GITHUB_TOKEN`).

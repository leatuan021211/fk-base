---
name: fk-next-ux
description: Optimise the user experience of a Next.js App Router frontend, covering every UI state (loading, empty, error, success), forms, perceived speed (streaming, skeletons, optimistic updates), Core Web Vitals (LCP, INP, CLS), accessibility (WCAG 2.2 AA, keyboard, screen readers), responsive layouts and EN/VI copy. Use when building or reviewing screens, when a page feels slow, janky or confusing, or before release.
---

# fk-next-ux

Measure, then fix the biggest problem first.

## States (per screen, from the UI doc)

| State | Required |
|---|---|
| Loading | `loading.tsx` or a `<Suspense>` fallback **sized like the content**, with `role="status"` |
| Empty | says what is missing and offers one next action |
| Expected error | an inline Alert with the backend `detail`, the trace id, retry where it makes sense; input kept |
| Unexpected error | `error.tsx` with a retry button that calls `retry()` (it fetches the segment again; `reset()` only re-renders the same failed payload) and the digest |
| Partial | one Suspense or error boundary per region, so a failed region shows its own Alert |
| Success | a status message after the redirect (`?status=created`), focus on the heading or the new item |
| Not found / forbidden | a localised page with a way back; controls the role cannot use are hidden |

## Forms

- Link hint and error with `aria-describedby`; set `aria-invalid`. Use `noValidate`, so messages are
  consistent and localised; the client only adds `maxLength`, `inputMode` and `autoComplete`.
- On error, focus moves to the summary and the values stay. While pending, the button is disabled
  with `aria-busy` and a "Saving…" label. Redirect after success.
- A destructive action names its object ("Delete “Tea”?") and uses the `danger` variant.

## Speed

| Metric (p75) | Good | Fixes in this stack |
|---|---|---|
| LCP | ≤ 2.5 s | stream the shell first; hero `next/image` with `loading="eager"`, `fetchPriority="high"` and `sizes` (`priority` is deprecated since Next 16); backend TTFB < 800 ms |
| INP | ≤ 200 ms | `"use client"` at the leaves; `useTransition` for heavy work; virtualise > 200 rows |
| CLS | ≤ 0.1 | real skeleton sizes; `width`/`height` on media; reserve space for async alerts |

In this order: remove waterfalls (`Promise.all`, a Suspense boundary per slow region); cut the
bundle (no barrel imports of big libraries, `next/dynamic` for charts and editors); deduplicate per
request with `cache()`, and move logging to `after()`; then re-renders (derive state instead of
syncing it with effects, memoise only when measured).

Measure with `npx next analyze` (`next build` no longer prints route sizes), Lighthouse on a
**production** build, `useReportWebVitals` for real users, and a DevTools trace for INP.

## Accessibility (WCAG 2.2 AA)

axe finds only part of the problems, so check these by hand, with keyboard and VoiceOver or NVDA:
- one `h1`, landmarks, skip link, `html lang` set to the locale;
- everything reachable with Tab in visual order, visible focus, dialogs that trap and return focus;
- names that make sense alone ("Edit Tea", not "Edit"); icons are `aria-hidden` or labelled;
- 200% zoom and 320 px width; nothing relies on colour alone; `prefers-reduced-motion`;
- targets ≥ 24 px or spaced that far apart (AA); aim for 44 px on touch screens;
- errors `role="alert"`, status `role="status"`, a focused heading after a route change.

Contrast: `fk-design-tokens`. Automated scans per state and MAN cases: `fk-test-ui`.

## Responsive, i18n and copy

- Check 360, 768 and 1440 px. A table with more than 4 columns becomes cards or scrolls inside a
  labelled region; if that differs from the WF, raise a CR.
- Vietnamese is often about 30% longer: no fixed-width buttons. Format with `useFormatter` (`VND` has
  no decimals) and sort with `Intl.Collator('vi')`.
- Copy says what happened and what to do next, with codes on a second line. Check it with
  `fk-anti-slop`.

## Review output

`P1 / P2 / P3 · screen · problem · evidence (metric, axe rule, screenshot) · fix`. P1 blocks a task
or fails WCAG A/AA: fix it now. The rest become TASKs, or CRs when the fix changes an approved design.

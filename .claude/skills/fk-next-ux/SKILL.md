---
name: fk-next-ux
description: Optimise the user experience of a Next.js App Router frontend. It covers every UI state (loading, empty, error, partial, success), perceived speed (streaming with Suspense, sized skeletons, optimistic updates, prefetching), Core Web Vitals (LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1), forms (inline errors, focus management, input kept, no double submit), accessibility (WCAG 2.2 AA, keyboard, screen readers), responsive layouts, EN/VI copy and formatting, and React performance rules (no waterfalls, small client bundles, fewer re-renders). Use when building or reviewing screens, when a page feels slow, janky or confusing, or before release.
---

# fk-next-ux

Measure, then fix the biggest problem first. Every change keeps the gates green.

## 1. States checklist (per screen, from the UI doc)

| State | Required behaviour |
|---|---|
| Loading | `loading.tsx` or a `<Suspense>` fallback **sized like the content** (no CLS), announced with `role="status"`; the page shell stays interactive |
| Empty | EmptyState says what is missing and offers the next action (one primary button) |
| Error (expected) | an inline Alert with the backend `detail` in the user's language, a reference (trace id), retry where it makes sense; input is kept |
| Error (unexpected) | `error.tsx` with a calm message, a retry button that calls `retry()` (it fetches the segment again; `reset()` only re-renders the same failed payload), and the digest for support; never a stack trace |
| Partial | the regions that loaded are shown; a failed region shows its own Alert (one Suspense or error boundary per region) |
| Success | a status message after the redirect (`?status=created`), focus on the heading or the new item, and the item visible |
| Not found / forbidden | the localised page with a way back; controls the role cannot use are hidden |

## 2. Forms

- A label on every input. The hint and error are linked with `aria-describedby`;
  `aria-invalid` is set on error.
- The backend validates. The client adds attributes that prevent impossible input
  (`maxLength`, `inputMode`, `autoComplete`), and uses `noValidate` so that messages are
  consistent and localised.
- On error:
  - focus moves to the error summary;
  - each field shows its message;
  - the values stay;
  - no page jump.
- Pending: the submit button is disabled with `aria-busy` and a "Saving…" label, which
  prevents double submits. Use post/redirect/get after success.
- Destructive actions:
  - confirm, naming the object ("Delete “Tea”?");
  - use the `danger` variant;
  - offer undo where the backend allows it.
- Long forms: group them with `fieldset`/`legend`; do not reset on error; autosave a draft
  only if the UI doc asks for it.

## 3. Perceived speed and Core Web Vitals

| Metric (p75) | Good | Typical fixes in this stack |
|---|---|---|
| LCP | ≤ 2.5 s | stream: render the shell immediately and wrap slow regions in `<Suspense>`; `next/image` with `loading="eager"`, `fetchPriority="high"` and `sizes` for the hero (`priority` is deprecated since Next 16); self-hosted fonts via `next/font` with `display: swap`; backend TTFB < 800 ms (indexes, pagination) |
| INP | ≤ 200 ms | keep `"use client"` at the leaves; move heavy work off the click path (`useTransition`, `useDeferredValue`); no large synchronous loops in handlers; `content-visibility: auto` for long lists; virtualise > 200 rows |
| CLS | ≤ 0.1 | skeletons with real dimensions; `width`/`height` or `aspect-ratio` on media; no banners inserted above content; reserve space for async alerts |

Perceived speed:
- `<Link>` prefetches visible routes.
- `useOptimistic` for instant toggles, with rollback.
- Mutations update in place with `revalidatePath` instead of a full reload.

**React and Next performance rules** (Vercel react-best-practices, by priority):
1. **Waterfalls:** use `Promise.all` for independent calls; defer `await` until the value is
   needed; give each slow region its own Suspense boundary.
2. **Bundle:**
   - no barrel imports of big libraries;
   - `next/dynamic` for heavy client-only widgets (charts, editors);
   - load third-party scripts with `next/script` `lazyOnload` (CSP nonce applies).
3. **Server:**
   - use `cache()` for per-request deduplication (current user);
   - serialise only what the client needs;
   - use `after()` for non-blocking work (logging).
4. **Re-renders:** derive state instead of syncing it with effects; no components defined
   inside components; use functional `setState`; memoise only when measured.

Measure:
- `npx next analyze` for what each route ships to the browser. `next build` no longer
  prints route sizes.
- Lighthouse or PageSpeed on a production build.
- `useReportWebVitals` to send real-user metrics.
- A performance trace in Chrome DevTools for INP.

## 4. Accessibility (WCAG 2.2 AA)

Required on every page:
- **Structure:**
  - one `h1` per page and logical heading levels;
  - landmarks (`header`, `nav` with `aria-label`, `main#main`);
  - a skip link;
  - `html lang` set to the locale.
- **Keyboard:**
  - every action is reachable with Tab;
  - focus is visible (`:focus-visible`, 3 px);
  - focus order follows the visual order;
  - dialogs trap focus and return it;
  - no keyboard traps.
- **Names:**
  - buttons and links have names that make sense out of context ("Edit Tea", not
    "Edit");
  - icons have `aria-hidden`, with text beside them or an `aria-label`.
- **Visual:**
  - contrast ≥ 4.5:1 for text and 3:1 for UI parts (`fk-design-tokens` checks this);
  - the page works at 200% zoom and 320 px width;
  - nothing relies on colour alone;
  - targets are ≥ 24 px, or spaced that far apart (AA); aim for 44 px on touch screens.
- **Motion:** respect `prefers-reduced-motion`.
- **Announcements:**
  - errors use `role="alert"`, status messages `role="status"`;
  - route changes use the Next.js announcer, plus a focused heading.

Automated checks find only part of these problems. Run axe in e2e for **every state**, and
do a manual keyboard and screen-reader pass (VoiceOver/NVDA) as MAN cases (`fk-test-ui`).

## 5. Responsive, i18n and copy

- Design mobile first. Check 360, 768 and 1440 px. Tables with more than 4 columns become
  cards or scroll horizontally inside a labelled region; record the choice as a CR if the
  WF differs.
- EN/VI:
  - Vietnamese text is often about 30% longer, so no fixed-width buttons;
  - format dates, numbers and currency with `useFormatter` (time zone from constants;
    currency `VND` without decimals);
  - sorting uses `Intl.Collator('vi')`.
- Copy:
  - say what happened and what to do next;
  - no blame, no jargon, no codes in the main sentence (the reference goes on a second
    line);
  - check it with `fk-anti-slop` (no filler, no fake numbers).

## 6. Review output

For a UX review, list findings as `P1 / P2 / P3 · screen · problem · evidence (metric,
axe rule, screenshot) · fix`. P1 means it blocks a task or fails WCAG A/AA.

Fix P1 items now. Log the rest as TASKs, or as CRs when the fix changes the approved
design.

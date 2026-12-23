---
id: UI-001
type: ui
title: <feature> UI
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, FLOW-001, TS-001]
---

# UI-001 <feature> UI

## Summary
<screens covered, main user job, platforms>

## Screens
```mermaid
flowchart LR
  S1[S-1 List] -->|tap item| S2[S-2 Detail]
  S2 -->|Edit| S3[S-3 Edit form]
  S3 -->|Save ok| S2
```

### S-1 <name>
- **Purpose / entry:** <…> / from <…>
- **Design:** `UI-001-<slug>.html` (S-1: default, empty, loading, error) · **Wireframe:** WF-001, if there is one
- **Layout:** header (title, search) · list · FAB "New"

**Data shown**
| Field | Source | Format | Empty/overflow |
|---|---|---|---|
| Title | `GET /items` → `items[].title` | text, 1 line | ellipsis |

**Actions**
| Control | Does | FLOW step | API |
|---|---|---|---|
| Item row | open S-2 | FLOW-001 #2 | — |

**States**
| State | When | User sees |
|---|---|---|
| Empty | 0 items | illustration + "Create your first item" CTA |
| Loading | fetching | 5 skeleton rows |
| Error | 5xx / network | inline banner + Retry |
| No permission | 403 | message + back link |

**Validation**
| Field | Rule | Fires on | Message |
|---|---|---|---|

**Copy**
| Key | EN | VI |
|---|---|---|
| s1.title | Items | Danh sách |

## Components
### C-1 <name>
Props: <…> · Variants: <…> · States: default/hover/focus/disabled/error

## Accessibility
- <tab order, focus, labels, contrast, announcements>

## Responsive
| Breakpoint | Change |
|---|---|
| < 640 px | single column, actions in bottom sheet |

## Open questions
1. TBD(<question>)

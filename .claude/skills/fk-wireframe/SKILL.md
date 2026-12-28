---
name: fk-wireframe
description: Sketch grey-box layouts in HTML and compare options. Use while a screen's layout is still open.
---

# fk-wireframe

A wireframe answers **where things go**, not how they look. Use it while the layout is open; the design
that gets built is the HTML of `fk-ui-design`. Keep it grey and quick to change. The md
has an EN and a VI file; the html is one file for both languages. IDs, frontmatter and `check.py`:
`fk-workspace`.

1. Make one frame per screen and per *important* state in the UI doc, named by its screen ID (S-1
   default, S-1 empty, S-1 error).
2. Copy [template.html](template.html) to `WF-xxx-<slug>.html`:
   - use its box classes only: `.box`, `.img`, `.btn`, `.input`, `.text`;
   - every visible string has both languages: `<span data-en="Save" data-vi="Lưu"></span>`;
   - mark important elements `<i class="note" data-n="1"></i>` and explain each number in the frame's
     list, in both languages;
   - frame width 375 for mobile and 1280 for desktop; grey plus one accent for the primary action;
   - no external assets, fonts or CDNs, so it opens offline.
3. In the md give the frame list, an ASCII sketch per frame (it reads in a diff), the annotations, the
   layout decisions and the alternatives.
4. For options, put A, B and C side by side in the same html, each with its trade-off, and record the
   chosen one in the md.
5. Open the html in both languages if a browser is available; otherwise say "not visually checked" and
   confirm that every `data-en` element has a `data-vi`.

**Done when** every screen and key state in the UI doc has an annotated frame.

---
name: fk-wireframe
description: Create low-fidelity wireframes in specs/design/wireframes/ as a WF-*.md (frames, annotations, decisions) plus a single static WF-*.html with grey boxes, numbered annotations and an EN/VI toggle, opened directly in a browser. Use when screens from a UI doc need a visual layout, when comparing layout options, or when asked for a wireframe or mockup.
---

# fk-wireframe

A wireframe answers **where things go and what is on each screen**, not how it looks.
Keep it grey, boxy and fast to change. Follow the `fk-workspace` conventions. The
`.md` and `.vi.md` pair is required, while the `.html` is one file serving both
languages.

## Steps

1. **Inputs.** Read the UI doc: its screens, layout regions, data, actions and states.
   Link the `UI-xxx` and the `REQ-xxx`.
2. **Frames.** Make one frame per screen and per *important* state (for example S-1
   default, S-1 empty, S-1 error). Name each frame after the UI screen ID.
3. **Build the HTML.** Copy [template.html](template.html) to
   `WF-xxx-<slug>.html`, and per frame:
   - Use the template's box classes only: `.box` for a region, `.img` for an image
     placeholder, `.btn`, `.input`, `.text` for lines of text.
   - Give every visible string both languages:
     `<span data-en="Save" data-vi="Lưu"></span>`. The toggle fills them in.
   - Mark the important elements `<i class="note" data-n="1"></i>`, then explain each
     number in the frame's annotation list (in both languages).
   - Use a fixed frame width: mobile 375, desktop 1280. Draw no colours other than
     grey, plus one accent for the primary action.
   - Use no external assets, fonts or CDNs, so the file opens offline.
4. **Write the md.** In `WF-xxx-<slug>.md` (EN) and `.vi.md`, cover the frame list, an
   ASCII sketch of each frame (so it reads in a diff or a terminal), the annotations,
   the layout decisions and the alternatives considered.
5. **Compare options.** When asked for options, put A, B and C as separate frames side
   by side in the same HTML, each with its trade-off. Record the chosen one in the md.
6. **Verify.** Open the HTML file, or at least check that it parses
   (`python3 -c "import html.parser,sys; html.parser.HTMLParser().feed(open(sys.argv[1]).read())" <file>`).
   Check that both languages render: every `data-en` element has a `data-vi`.

## Completion criterion

- Every screen and key state in the UI doc has a frame.
- Every frame has numbered annotations.
- The EN/VI toggle works with no missing strings, the html is offline-safe, the md
  pair is in sync, and `check.py` reports 0 errors.

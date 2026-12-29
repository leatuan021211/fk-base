# Style words → design decisions

Use this to turn adjectives into decisions. Rows are starting points: the product's
subject always overrides them. `preset` is the `tokens.py --preset` name (EN or VI).

## The five dials

Set each with a reason from the facts ("energy: low, because nurses read it at 3 am").

| Dial | Low end ↔ high end | Visible in |
|---|---|---|
| Energy | quiet ↔ loud | saturation, contrast, colliding elements, motion amplitude |
| Finish | raw ↔ refined | edges, grain, alignment strictness, detail density |
| Density | airy ↔ dense | whitespace scale, items per screen, grid discipline |
| Weight | light ↔ heavy | font weight, size of colour fields, shadow hardness |
| Seriousness | playful ↔ formal | radius, illustration language, copy tone, motion bounce |

Any combination can be right. The failure is a default: evidence says loud and raw,
the output is beige cards with soft shadows (the most common), or a calm product
gets grain and thick borders to look "interesting".

## Adjective catalogue

| Word (EN / VI) | Dials (E,F,D,W,S) | Colour | Type | Layout & shape | Motion | Imagery & icons | Pitfall to avoid | preset |
|---|---|---|---|---|---|---|---|---|
| Minimal / tối giản | low, high, low, light, mid | white ground, ink, one accent used < 5% of area | one family, 2 weights, ratio 1.2 | wide margins, strict grid, radius 0-4, borders not shadows | almost none, 120 ms | few, big, real photos; thin line icons | emptiness with nothing to look at; grey-on-grey low contrast | minimal |
| Bold / nổi bật | high, mid, mid, heavy, mid | large flat fields of a saturated colour, complementary accent | heavy display face, huge size jumps (1.414+) | asymmetric, full-bleed colour bands, sharp corners | snappy, one strong entrance | cropped close photos, solid icons | shouting everywhere: keep one loud element per screen | bold |
| Dynamic / năng động | high, mid, mid, mid, mid | split-complementary pair, diagonal or moving fields | condensed or wide grotesk | diagonals, overlap, staggered grid | lively, motion follows user action | action photos, motion blur; bold-weight icons | decorative animation on everything | dynamic |
| Youthful / trẻ trung | high, mid, mid, mid, low | bright analogous pair on a tinted ground | rounded or quirky sans with a characterful display | round radius 12-20, stickers, chips | lively, small bounce on press | illustration or candid photos; duotone/fill icons | childish when audience is adult; emoji as icons | youthful |
| Focused / tập trung | low, high, mid-high, light, high | near-mono, accent only for the primary action and state | one neutral text face, tabular figures | single column or master-detail, no decoration, radius 6 | calm, only state changes | none or functional only; outline icons | dashboard-card kit with KPIs nobody asked for | focused |
| Calm / yên tĩnh | low, high, low, light, mid | analogous muted hues, soft tinted ground | humanist sans or a gentle serif, airy line-height | generous spacing, soft radius | slow, eased | soft nature photography | washed-out contrast below AA | calm |
| Premium / sang trọng | low, very high, low, light, high | deep ground, one metallic or jewel accent | high-contrast serif display + quiet sans | large type, few elements, sharp corners, hairlines | slow, precise | large photography with consistent grade | cream + serif + terracotta cliché | premium |
| Friendly / thân thiện | mid, mid, mid, mid, low | warm analogous, tinted ground | rounded sans, sentence case | round radius, illustrated empty states | lively but small | people illustrations (licensed), fill icons | generic blob people everywhere | friendly |
| Trustworthy / tin cậy | low, high, mid, mid, high | one sober blue/green/teal, white ground | neutral sans, clear hierarchy | conventional, predictable nav, radius 6 | calm | real team/office photos, outline icons | stock handshake photos, fake badges | trust |
| Technical / kỹ thuật | low, high, high, light, high | mono-hue, accent for status | grotesk + mono for code/data only | dense grid, tables, sharp corners | snappy, instant | diagrams, screenshots; 1.5px stroke icons | mono labels everywhere as decoration | technical |
| Playful / vui nhộn | high, low-mid, mid, heavy, low | triadic brights | chunky display, rounded body | stickers, tilts, thick outlines, big radius | lively, bouncy | custom illustration, characters | busy noise that hides the task | playful |
| Editorial / biên tập | low-mid, high, mid, mid, high | white or paper, black ink, one spot colour | serif display + sans or serif text, ratio 1.5 | columns, rules, strong typographic hierarchy | none | large photos with captions | broadsheet cliché (hairlines + zero radius on a non-editorial product) | editorial |

## App type → sensible starting dials

| App type | Starting words | Notes |
|---|---|---|
| Admin, dashboard, B2B tool | focused, technical, trust | first screen is the work itself; data headed by its finding |
| Fintech, banking, insurance | trust, focused, premium | numbers in tabular figures; danger/success colours fully accessible |
| Health, clinic, wellbeing | calm, trust, friendly | large touch targets, high contrast, no alarming reds for normal states |
| Education, kids | youthful, playful, friendly | very clear primary action; reading level of copy |
| E-commerce, food, travel | bold or editorial, dynamic | product photos lead; price and add-to-cart always visible |
| Social, community, events | youthful, dynamic | people's own content is the imagery |
| Content, news, docs | editorial, calm | reading measure under 75 characters, type does the work |
| Developer tool | technical, minimal | real code and output as the picture |

## Vague words must be translated

| Word | Ask or decide |
|---|---|
| Modern / hiện đại | which era and which reference? Decide radius, type voice, density explicitly |
| Clean / sạch sẽ | means low density + strict alignment + few colours; still needs a signature |
| Premium / cao cấp, sang | which kind: quiet luxury (space, serif, deep tone) or tech premium (precision, glass-free darkness) |
| Professional / chuyên nghiệp | predictable structure + accessible contrast; not "corporate blue by default" |
| Simple / đơn giản | fewer elements and choices per screen, not fewer pixels of colour |
| Eye-catching / bắt mắt | one signature element and one saturated field, not many effects |

## Difference test (between directions)

Each pair differs on ≥ 3 of: palette strategy · type voice · layout skeleton ·
shape language · imagery · density. Same skeleton with another hue is not a direction.

## Signature

The one thing a user would remember, taken from the subject and shown on the first
screen: the product doing its job big (a route map, a live price, a timetable with huge
times), a type treatment, a colour field, a photograph. Not a gradient blob or a stats
row.

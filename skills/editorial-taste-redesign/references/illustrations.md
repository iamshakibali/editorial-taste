# Editorial Taste — Isometric hairline illustrations

Photography carries the brand. **Isometric hairline illustrations** explain what photos can't: a system, a platform, a process, modules, layers, a flow. They're technical drawings, not decoration. Think product spec sheet, not marketing clip art.

**Draw things people recognise.** A visitor should name every object without reading a label: a house (pitched `roof`), an apartment block (`windows`), a solar panel (`cells`), a signed contract (`sign`), coins (stacks of thin drums), a server (`slots`). Labelled abstract boxes and drums joined by arrows ("FUND" → "ACCOUNT") are diagrams, not illustrations, and they read as nonsense on a marketing page. Use a label only to add a fact (`Q4`, `42 MW`), never to explain what a shape is.

**Every illustration is drawn for its section.** Its objects, arrangement, labels, and active object come from that section's copy. The examples in `scripts/iso.py` show the vocabulary; they're never shipped, and lint rejects them. Two sections never share a drawing, and a new site never reuses another site's.

## When to use one
- **Do:** a "How it works", platform, architecture, or modules section; steps of a process; a product that is software or invisible infrastructure; an empty state; a feature with no honest photo; a pricing tier or plan comparison that's about capacity; an FAQ answer or a feature row that explains a mechanism.
- **On by default.** Every page gets illustrations unless the user asks for photo-only: the "How it works" step strip (one drawing per step), offer or plan cards (one drawing each), and an illustration split for any system or structure. `lint.py` warns when a page has none.
- **Plan them in A3.** For each section of the outline, ask: "Is this explaining how something works, how parts relate, or what an offer is?" If yes and there's no honest photo, it gets an illustration.
- **Use 1–3 per page**, each in its own section, alternating with photo sections. A row of offer cards with one small drawing per card counts as one of the three.
- **Card drawings** (`.card-offer__media`): 2–4 solids, `"aspect": 1.7`, `"padding": 20`, at most one note, no LEDs. Each card's drawing shows that card's own thing (solar rows + a battery; buildings by a rail line; a loan agreement against a borrower), so the row reads as three different ideas. The signal goes only on the featured card's drawing.
- **Don't** use one in the hero when a real photo exists, as decoration beside body text, or to replace photography of real places, products, and people.

## Compose from the section (required for every illustration)
Do this for each illustration, in writing, before running the generator:

1. **Brief.** One sentence that the drawing must make obvious, written from the section's copy: "Three storefronts settle into one payout ledger, with a 3% fee taken on the way." If you can't write it, the section doesn't need an illustration.
2. **Nouns → recognisable objects.** List the 3–8 things the sentence names and turn each into the everyday object a visitor would picture: money → coin stacks, an agreement → a signed sheet with a seal, property → a house or an apartment block, energy → a solar panel. Abstract concepts (a fund, an account, a platform) don't get a shape of their own; show what they hold or produce instead. Cover each label with your hand: if the drawing stops making sense, pick more concrete objects.
3. **Verbs → relationships.** Each verb becomes a connector (moves, feeds, sends → arrow; links, syncs → dashed line), a stack (sits on, runs on, layered → exact vertical stack), or containment (inside, part of → small solids placed on a plate).
4. **The one thing the section is about** becomes the active object and carries the signal. Planned, optional, coming-soon, or empty items become `ghost` solids.
5. **Labels.** Copy the section's own words: the step names, plan names, module names. Numbered lists in the text and the drawing use the same numbers (`01` ↔ `STEP 01`). A connector worth naming gets a ground `note` ("3% fee", "Nightly", "< 50 ms").
6. **Layout.** Place the target of the flow at the **back** (smaller x/y) and the sources in **front**, so arrowheads land on visible faces (see Flow direction). Leave gaps of at least 0.5 units, and make it read in one glance.
7. **Write the spec from scratch**, then `--check` it, render it, and **look at it** (screenshot the section). Fix overlaps, hidden arrows, crowding, and labels that don't fit, then render again.
8. **Differ from the others.** On one page, no two illustrations share a composition recipe, and their object counts and shapes differ. State in the plan which recipe each one uses and why.

## Vocabulary: what to draw for what
| The section talks about | Draw |
|---|---|
| A house, home, residential property | box with `"r": 0, "roof": 0.9` (pitched roof; `"ridge": "y"` turns it) and `"windows": [1, 1]` |
| An apartment block, office, tower, city | tall box with `"r": 0` and `"windows": [cols, rows]` |
| Money, returns, payouts, savings, revenue | stacks of thin drums (`h` 0.16, stacked 0.22 apart) as coins; rising stack heights show growth |
| A contract, agreement, signature, subscription, policy | thin sheets (`h` 0.1) stacked 0.22 apart, top one `"top": "sign"` (text lines plus a signature), a small drum resting on it as a seal |
| Storage, a database, a ledger, a balance, a reservoir, a tank | `cylinder` drum (the line style adds a rim; `"base": true` for the plate) |
| A screen, app, dashboard, inbox, tray, device | low rounded slab with `"top": "inset"` |
| Hardware, a card reader, a chip, a server, a terminal | rounded slab with `"top": "slots"` |
| Documents, records, contracts, reports, content | 2–4 thin boxes (`h` 0.15) stacked 0.35 apart, top one with `"top": "rows"` |
| A list, a queue, a log, an index | box with `"top": "rows"` |
| Capacity, units, seats, panels, a warehouse, a grid of many | box with `"top": "cells"` (`cells: [cols, rows]`), or a field of small boxes |
| Layers, a platform, a stack, a foundation | exact vertical stack of slabs with dashed corner connectors |
| Parts of one product, modules, teams, regions | 2×2 or 3×2 blocks on the ground, one active, optional `ghost` slot for "coming soon" |
| A hub, a network, distribution, an API | a central drum with small blocks around it, connectors radiating |
| A process, a pipeline, onboarding, delivery | 3–4 blocks in a line or an L, arrows between them, the last step active and taller |
| Growth, tiers, plans, levels | blocks of rising `h` side by side, the recommended one active |
| Before → after, migration | a ghost solid and a solid of the same footprint, one arrow between them |
| Security, isolation, compliance | a solid placed on a larger plate, with a ghost enclosure of the same footprint around it |
| Energy, sites, land, fields | long low boxes with `cells`, a drum for storage, arrows to it |
| An empty state | one ghost solid and a short note on the ground ("No orders yet") |

## Visual rules
The style is **outline-only line art**: thin grey hairlines, rounded slabs, dotted secondaries, no shading. Shapes are filled with the paper colour of the surface they sit on, so nearer objects hide farther ones, like a technical drawing.

| Element | Rule |
|---|---|
| Projection | True isometric, 30°. x runs down-right, y down-left, z up. No perspective and no other angles |
| Objects | Rounded slabs (`r` 0.2–0.5), drums, thin plates, and sheets. 3–12 per illustration, with generous negative space |
| Lines | 1px `--neutral-500` outlines that stay 1px at any size (`vector-effect: non-scaling-stroke`). The silhouette and the top outline are drawn; rounded corners have no vertical front edge |
| Fills | The surface's paper colour only (`--iso-paper`): white on white, `--bg-base` in panels and cards, `--dark-100` on dark. No grey faces, gradients, shadows, or textures |
| Dotted | Round-cap dots (`0 3.6`) in `--neutral-400` for anything secondary: connectors, the `base` plate an object sits on, `ghost` (planned or empty) objects, and `dotted` supporting objects |
| Top-face details | `inset` (rounded screen or tray), `rows` (text lines, the last one shorter), `cells` (a hairline grid), `slots` (a row of small pills, like ports or cards). `--neutral-400`, at most one per solid. This fine detail is what makes a drawing read as a real object, so give the main objects one |
| Base plates | `"base": true` puts a dotted rounded plate under the object. Use it on the 1–2 objects the drawing is about |
| Active object | One at most: outlines `--tone-strong` (light on dark surfaces) |
| Labels | Geist Mono 11px, uppercase, letter-spacing 1.6px, `--neutral-500`, lying on the front face in perspective. Short nouns plus a number: `FUND IV`, `SPV 02`, `STEP 03`. Optional: leave them off when the section text already names the objects |
| Notes | Geist Mono 11px uppercase, `--neutral-400`, lying flat on the ground beside a connector |
| Status LEDs | 2–6 small hollow dots under a label (filled on the active object) |
| Connectors | Dotted hairlines on the ground or between stacked layers; `arrow` adds an open chevron head. `"dashed": false` gives a solid line |
| Grid | None by default. `"grid": true` adds the faded ground grid when the drawing needs a floor |
| **Signal** | The **only** colour in the system: one `--signal` #FF4D2E dot on the active object, with a dashed ring and a slow pulse. At most one per illustration, and never used outside illustrations |
| Frame | Sits on a `--bg-base` panel, radius 10, full width of its column, aspect about 4:3 to 3:2, or directly on the page with no panel (step strips, cards). The template sets `--iso-paper` and the ink colours per surface: white, `--bg-base` in `.illo` and offer cards, dark in `.on-dark` and the featured offer card |
| Older look | `"style": "faces"` restores shaded faces (white top, grey sides), vertex dots, and the ground grid. Don't mix the two looks on one page |

### Flow direction
Anything behind a solid is hidden by it, so an arrow that points toward the viewer ends inside the target's back face and its head disappears. **Flows run front to back:** put the source at larger x/y and the target at smaller x/y, so the head lands on the target's visible right face (x = x+w) or left face (y = y+d). `iso.py --check` warns about hidden arrowheads.

## Generate with `scripts/iso.py`
```bash
python3 <skill-dir>/scripts/iso.py --list                       # vocabulary examples (study, never ship)
python3 <skill-dir>/scripts/iso.py --example storage            # print an example's JSON to learn the syntax
python3 <skill-dir>/scripts/iso.py --check iso-payouts.json     # rules: one active, one signal, overlaps, hidden arrows, copies
python3 <skill-dir>/scripts/iso.py iso-payouts.json > iso-payouts.svg
```
Spec format (written for a "How payouts work" section):
```json
{
  "id": "iso-payouts",
  "title": "Sales from three storefronts settle into one payout ledger, ledger active",
  "aspect": 1.4,
  "blocks": [
    {"shape": "cylinder", "x": 0, "y": 3, "w": 3.4, "h": 1.8, "label": "Ledger", "active": true, "signal": true, "leds": 4},
    {"x": 6.6, "y": 0,   "w": 2.6, "d": 2.6, "h": 0.9, "label": "Shop", "top": "inset"},
    {"x": 6.6, "y": 3.4, "w": 2.6, "d": 2.6, "h": 0.9, "label": "Course", "leds": 3},
    {"x": 6.6, "y": 6.8, "w": 2.6, "d": 2.6, "h": 0.9, "label": "Tips", "ghost": true}
  ],
  "paths": [
    {"points": [[6.6, 1.3, 0], [5, 1.3, 0], [5, 4.7, 0], [3.4, 4.7, 0]], "arrow": true},
    {"points": [[6.6, 4.7, 0], [5, 4.7, 0]]}
  ],
  "notes": [{"at": [4.2, 6.2, 0], "text": "3% fee"}]
}
```
- Units are grid cells. A drum's `w` is its diameter. Keep solids side by side on the ground with gaps of at least 0.5 units, or stack them exactly. Overlapping footprints at different heights won't sort correctly.
- `h` ≥ 0.9 fits a label plus LEDs; 0.5–0.8 fits a label only; thinner solids (sheets, plates) carry no label.
- Make `id` unique per page, because it prefixes the internal mask ids.
- Write `title` as the accessible description of what the drawing shows: the brief from step 1.
- Each SVG carries `data-iso-sig`, a hash of its geometry. `lint.py` fails a page that contains a rendered example (`data-iso-preset`) or the same drawing twice.

## Composition recipes
Starting shapes, not finished drawings. Change counts, sizes, details, and labels to fit the brief.
| Idea | Layout |
|---|---|
| **Modules** (a product made of parts, team pods, regions) | 2×2 or 3×2 blocks, gap 0.6, one active with a signal, one ghost for what's next |
| **Stack** (platform layers, architecture) | 3–4 slabs stacked 1.6 apart, dashed vertical connectors at the corners, the relevant layer active, a `cells` or `rows` detail on one layer |
| **Step strip** (how it works, 3 steps) | One recognisable scene per step in a 3-column row, no panels: e.g. signed contract → house, apartment block and solar panel on one dotted plate → coin stacks rising Q1–Q4. The signal goes on the last step only |
| **Flow** (process, pipeline, onboarding) | 3–4 blocks along x from front to back, gap 2, arrows, the final step taller and active |
| **Hub** (network, API, distribution) | one drum in the middle, 3–5 small blocks around it, radiating connectors |
| **Store** (data, money, inventory) | 2–3 sources in front, one drum or `rows` block at the back, arrows into it, a note on the main connector |
| **Sheets** (documents, content, records) | a stack of thin boxes beside the block they move into |
| **Field** (capacity, sites, energy) | long low `cells` boxes in rows, a drum for storage, one row active |
| **Tiers** (plans, growth, levels) | 3 blocks of rising height in a row, the recommended one active |
| **Single unit** (one device or product) | one block or drum, active, with an `inset` top, a signal, and 6 LEDs |

## Placing it in a page
```html
<section class="section" aria-labelledby="how-title">
  <div class="container illo-split">
    <div class="illo-split__text reveal"> eyebrow · H3 · body · numbered steps </div>
    <figure class="illo" data-reveal="iso"> <!-- paste the generated <svg class="iso"> inline --> </figure>
  </div>
</section>
```
- **Inline the SVG** to get the build-in animation (`data-reveal="iso"`: grid fades, blocks drop in from back to front, connectors follow, signal pulses). Used as an `<img>`, it renders statically with the pulse only.
- Pair it with a numbered list whose items match the labels in the drawing (`01` ↔ `STEP 01`).
- The Illustration split isn't the only home: a feature row, a pricing column, a 2×2 tile, an empty state, or a dark-product hero (H8) can each hold one.
- In frameworks, save the SVG as a component (`IsoPayouts.astro`, `IsoPayouts.tsx`) named after what it shows, and keep the `class` and `data-iso-*` attributes. In JSX, convert `class` to `className` and `stroke-width` to `strokeWidth`, or import the file with SVGR.

## Hand-authoring and Figma
If the generator can't express the idea, draw it by hand with the same rules:
- **SVG math:** a point (x, y, z) maps to screen `((x − y) · cos30° · u, (x + y) · 0.5 · u − z · u)`. A circle of radius r on a top face becomes an ellipse with `rx = √2 · r · cos30° · u` and `ry = √2 · r · 0.5 · u`.
- **Text on the left face:** `transform="matrix(0.866 0.5 0 1 ox oy)"`. **Text on the ground:** `matrix(0.866 0.5 -0.866 0.5 ox oy)`.
- Add a `data-iso-sig` of your own (any unique string) so lint can tell drawings apart.
- **Figma:** draw the plan view at 1×, then rotate 45°, scale height to 57.735%, and extrude the side faces. Keep strokes at 1px inside and turn on "Scale strokes: off". Build each block as a component (`Iso/Block`, `Iso/Drum` with properties for Active, Ghost, Signal, Top detail, LED count, and Label).

## Don't
Ship an example from `iso.py --list`, relabel an example or the template's drawing, reuse one drawing in two sections, draw the same composition for every site, use shading gradients, drop shadows, perspective or angles other than isometric, colored blocks, multiple signal colors, icons pasted onto faces, people or characters, or more than one active object.

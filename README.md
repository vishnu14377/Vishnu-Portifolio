# Vishnu Tallapareddy — Portfolio Site

Source for the personal portfolio of Vishnu Tallapareddy, AI/ML engineer: a single static HTML page that presents selected projects, skills, work history and contact links, served by GitHub Pages.

[![CI](https://github.com/vishnu14377/Vishnu-Portifolio/actions/workflows/ci.yml/badge.svg)](https://github.com/vishnu14377/Vishnu-Portifolio/actions/workflows/ci.yml)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-vanilla-F7DF1E?logo=javascript&logoColor=black)
![GitHub Pages](https://img.shields.io/badge/hosted%20on-GitHub%20Pages-222222?logo=github&logoColor=white)

**Live site:** https://vishnu14377.github.io/Vishnu-Portifolio/

## Overview

The whole site is one file, `index.html`, with inline CSS and inline vanilla JavaScript. There is no framework, no build step and no package dependencies; the only external requests the page makes are to Google Fonts. Page content (project cards, skill groups and the experience timeline) is kept as plain JavaScript arrays in the inline script and rendered into the DOM on load, so updating the portfolio is a matter of editing data rather than markup. The visual design uses a motorsport theme (RPM-gauge preloader, animated speedometer, race-car cursor), and every project card carries its own small canvas animation that only runs while the card is on screen.

## Key features

- **Single self-contained file.** Markup, styles, scripts and content live in `index.html`; it can be opened directly from disk or served by any static host.
- **Data-driven sections.** Three arrays in the inline script drive the page: `projects` (7 cards), `skillGroups` (6 groups) and `exps` (4 timeline entries). Renderers build the DOM from them with template strings.
- **Per-project canvas animations.** Each card's `anim` key selects one of seven canvas scenes in `createAnim` (`ontology`, `agents`, `rag`, `diffusion`, `pipeline`, `graph`, `website`). Canvases render at 2x resolution, and an `IntersectionObserver` starts each animation loop when the card enters the viewport and cancels it when it leaves.
- **Animated hero speedometer.** A 340 x 340 canvas gauge drawn with the Canvas 2D API and `requestAnimationFrame`.
- **Skill ring gauges.** Inline SVG circles whose `stroke-dashoffset` animates to each group's value when the gauge is 30% visible.
- **Scroll behaviour.** Elements marked `.reveal` and timeline items fade in on scroll; the fixed navigation bar changes style after 60 px of scroll; in-page nav links scroll smoothly to their section.
- **Custom cursor.** An inline-SVG race car follows the pointer with a 20-particle exhaust trail.
- **Responsive layout.** At widths of 960 px and below the speedometer and custom cursor are hidden, the default body cursor is restored and the project grid collapses to one column.

## Page sections

| Section | Anchor | Content | Source in `index.html` |
| --- | --- | --- | --- |
| Hero | — | Headline, short professional summary, links to Projects and GitHub, speedometer canvas | Static markup + speedometer IIFE |
| Project Lineup | `#projects` | Seven project cards with description, tech chips and a repository link where one is set | `projects` array, `createAnim` |
| Tech Garage | `#skills` | Six skill groups shown as ring gauges with tool chips | `skillGroups` array |
| Track Record | `#experience` | Four-role experience timeline followed by a certifications list | `exps` array; certifications are static markup |
| Contact | `#contact` | Email, LinkedIn, GitHub and phone links | Static markup |

Projects featured on the page: Synthetic Claims Bench, Kazu NLP Pipeline, Coder Buddy, RAG Medical Chatbot, Vertex AI ML Platform, Knowledge Graph System and Mu-Website. Related public repositories:

- [synthetic-claims-bench](https://github.com/vishnu14377/synthetic-claims-bench)
- [kazu-pipeline](https://github.com/vishnu14377/kazu-pipeline)
- [coder-buddy](https://github.com/vishnu14377/coder-buddy)
- [RAG-based-medical-chatbot-](https://github.com/vishnu14377/RAG-based-medical-chatbot-)

## Architecture

```mermaid
flowchart LR
    Author["Author"] -->|"push to main"| Repo["GitHub repository<br/>main branch"]
    Repo -->|"Pages build from repo root"| Pages["GitHub Pages"]
    Repo -->|"push and pull request"| CI["GitHub Actions CI<br/>check_html.py"]
    Visitor["Visitor browser"] -->|"GET index.html"| Pages
    Visitor -->|"font stylesheet"| Fonts["Google Fonts<br/>Orbitron, Rajdhani, Barlow Condensed"]

    subgraph Page["index.html"]
        direction TB
        CSS["Inline CSS<br/>design tokens in :root"]
        Data["Content arrays<br/>projects, skillGroups, exps"]
        Render["DOM renderers<br/>cards, gauges, timeline"]
        Anim["Canvas and cursor animations<br/>requestAnimationFrame"]
        IO["IntersectionObservers<br/>reveal, gauge fill, pause off-screen"]
        Data --> Render --> Anim
        IO --> Anim
    end

    Pages --> Page
```

| Component | Responsibility | Location |
| --- | --- | --- |
| Markup | Navigation, hero, section containers, certifications, contact, footer | `index.html` (`<body>`) |
| Styles | Design tokens as CSS custom properties, keyframe animations, 960 px breakpoint | `index.html` (`<style>`) |
| Content data | Project, skill-group and experience records | `index.html` (`projects`, `skillGroups`, `exps`) |
| Renderers | Build project cards, skill gauges and timeline items from the data arrays | `index.html` (inline `<script>`) |
| Animations | Preloader, speed lines, car cursor and exhaust, hero speedometer, per-card canvas scenes | `index.html` (`createAnim`, speedometer IIFE, `animateCar`) |
| Hosting | Serves `index.html` from the `main` branch root | GitHub Pages repository setting |
| CI | Structure, anchor and inline-JavaScript syntax checks | `.github/workflows/ci.yml`, `.github/scripts/check_html.py` |

## Page load flow

```mermaid
sequenceDiagram
    participant B as Browser
    participant GP as GitHub Pages
    participant GF as Google Fonts
    participant JS as Inline script

    B->>GP: GET /Vishnu-Portifolio/
    GP-->>B: index.html with inline CSS and JS
    B->>GF: Request font stylesheet
    GF-->>B: Font CSS and font files
    B->>JS: Execute script at end of body
    JS->>B: Create speed lines and cursor exhaust particles
    JS->>B: Render project cards, skill gauges and timeline
    JS->>B: Register IntersectionObservers
    Note over B,JS: 2.2 s after window load the preloader fades out
    B->>JS: Project card scrolls into view
    JS->>B: Start the canvas loop for that card
    B->>JS: Card leaves the viewport
    JS->>B: Cancel the animation frame for that card
```

## Tech stack

| Layer | Technology |
| --- | --- |
| Markup | HTML5, single file |
| Styling | CSS3 (custom properties, keyframe animations, `backdrop-filter`), inline |
| Scripting | Vanilla JavaScript, Canvas 2D API, `IntersectionObserver`, `requestAnimationFrame` |
| Graphics | Inline SVG (cursor, gauge rings), canvas |
| Fonts | Google Fonts: Orbitron, Rajdhani, Barlow Condensed |
| Hosting | GitHub Pages, built from the `main` branch root |
| CI | GitHub Actions; Python 3.12 standard library and Node.js 24 (`node --check`) |

## Project structure

```
.
├── index.html                    # The entire site: markup, inline CSS, inline JS and content data
├── package.json                  # Package metadata only; no scripts or dependencies
├── vercel.json                   # Legacy Vercel configuration (not used by GitHub Pages)
├── .github/
│   ├── workflows/ci.yml          # Runs the static page checks on push and pull request
│   └── scripts/check_html.py     # Structure, anchor and inline-JS syntax checks
├── .gitignore
└── README.md
```

## Getting started

### Prerequisites

- A modern browser.
- Optional: Python 3 to serve the page locally, and Python 3 plus Node.js to run the checks.

### Preview locally

The page makes no `fetch` calls and uses no ES modules, so it can be opened straight from disk:

```bash
git clone https://github.com/vishnu14377/Vishnu-Portifolio.git
cd Vishnu-Portifolio
open index.html            # macOS; use xdg-open on Linux or double-click on Windows
```

Or serve it over HTTP, which matches how GitHub Pages delivers it:

```bash
python3 -m http.server 8000
# then visit http://localhost:8000/
```

Fonts load from Google Fonts, so an internet connection is needed for the intended typography.

### Updating content

All editable content is in the inline `<script>` near the end of `index.html`:

| Array | Fields | Notes |
| --- | --- | --- |
| `projects` | `id`, `lane`, `color`, `title`, `desc`, `tech`, `gh`, `anim` | `gh` is the repository URL or `null` to hide the link. `anim` must be one of the seven keys defined in `createAnim`. |
| `skillGroups` | `title`, `pct`, `color`, `items` | `pct` sets the gauge fill and label. |
| `exps` | `co`, `role`, `when`, `desc`, `color` | Rendered top to bottom in array order. |

Certifications, contact links and the hero text are static markup in the same file.

## Deployment

GitHub Pages is configured to build from the `main` branch at the repository root, so every push to `main` republishes https://vishnu14377.github.io/Vishnu-Portifolio/. There is no build step.

`vercel.json` is left over from an earlier Vercel setup. It sets `outputDirectory` to `public/`, which does not exist in this repository (`index.html` is at the root), so it would need updating before a Vercel deployment could serve the page. It has no effect on GitHub Pages.

## Testing

There is no unit test suite; the site has no application logic beyond rendering and animation. CI runs one static check on every push and pull request to `main`:

```bash
python3 .github/scripts/check_html.py index.html
```

The script uses only the Python standard library plus `node --check`, and fails if:

- `<html lang>`, `<meta charset>`, `<meta name="viewport">` or `<title>` is missing;
- any non-void element is not explicitly closed in order (this catches a truncated file or script block);
- an in-page link such as `href="#projects"` points at an id that does not exist;
- the inline `<script>` is not syntactically valid JavaScript.

It does not check external links, accessibility, rendering or performance.

## Design decisions and tradeoffs

- **One file, no build.** Nothing to install or compile, and GitHub Pages serves the file as-is. The cost is that styles, scripts and content share one roughly 40 KB file, which makes diffs and reviews noisier.
- **Content as JavaScript data.** Adding a project or role means adding one object to an array. The tradeoff is that those sections are empty without JavaScript and are not present in the initial HTML that crawlers fetch.
- **Animate only what is visible.** Project-card canvases start and stop with an `IntersectionObserver`, so off-screen cards do not consume frames. The hero speedometer and cursor loops are not paused this way and run continuously.
- **Desktop-first effects.** At 960 px and below the custom cursor and speedometer are hidden with CSS and the default cursor is restored. Only `display` changes, so their animation loops keep running at every width.

## Known limitations

- Animations do not respect `prefers-reduced-motion`.
- The hero speedometer and cursor `requestAnimationFrame` loops run on every frame at all viewport widths, including when CSS hides them at 960 px and below, so hiding them saves no CPU or battery.
- The Mu-Website project card links to `github.com/vishnu14377/Mu-Website`, which is not a public repository; the link returns 404.
- On wide viewports the system cursor is hidden (`cursor: none`) in favour of the custom cursor. The hero and contact buttons also set `cursor: none` and are not reset by the 960 px breakpoint, so on narrow desktop windows the pointer disappears over those buttons.
- No meta description, Open Graph tags or favicon are defined.
- Projects, skills and experience are not visible to visitors or crawlers without JavaScript.
- `vercel.json` does not match the current repository layout (see [Deployment](#deployment)).

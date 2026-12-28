# RoamGate — Design System Audit

_Source of truth: Paper file `01MAYDH8DKFPVB48FJ31YERQ97` — https://app.paper.design/file/01MAYDH8DKFPVB48FJ31YERQ97_

## Kit contents (verified)

3 pages · 14 artboards · ~48 design tokens.

- **Brand** — `01 Logo & Wordmark`, `02 Color System`, `05 Logo System` (variants, clearspace, misuse), `06 Color: Semantics & Data` (semantic roles + fixed data-viz order), `07 Typography Scale`, `08 Iconography` (12-icon stroke set), `09 Voice & Motion`.
- **Product UI** — `03 Ops Console`, `11 Fan Mobile App`, `12 Live Ops Command`, `13 Component Library`.
- **Marketing** — `04 Marketing Hero`, `15 Homepage Sections`, `16 Benchmark Chart`, `17 Social / OG Card`.

## Token → code mapping

| Token | Value | Code location |
|---|---|---|
| ink / bg | `#0B1220` | `site/assets/site.css` `:root`, `demo/*.html` `<style>` |
| panel | `#111A24` / `#17222F` | same |
| chalk (text) | `#F2F5F0` | same |
| slate (muted) | `#8A97A5` | same |
| signal green | `#69BE28` | accent buttons, badges, chart bars |
| amber / danger / info | `#F5A623` / `#F87171` / `#7C9BD1` | status semantics |
| data-viz order | green → amber → blue → fog | fixed; benchmark chart + gate bars |
| type | Archivo 900 display + Inter body + mono | Google Fonts link in every page |

## Implemented screens vs. Paper

| Paper board | Code | Fidelity |
|---|---|---|
| 03 Ops Console | `demo/index.html` | Implemented (pre-kit rebuild) |
| 11 Fan Mobile App | `demo/fan.html` | Implemented — phone frame, all cards, 6 locales |
| 12 Live Ops Command | `demo/ops.html` | Implemented — sidebar, KPIs, gate grid, decision log |
| 13 Component Library | — | Reference only; components used across demo pages |
| 04/15/16/17 Marketing | `site/index.html`, `site/benchmark.html`, deck | Implemented on site; OG card is Paper-only asset |

## Gaps / defects

- **OG/social card (17)** exists only in Paper — no `og:image` asset generated for the site. Low priority; Pages could host an exported PNG.
- **Component Library (13)** is a spec sheet, not a runnable page — acceptable, it documents the system.
- No light theme — intentional ("stadium ops deck" is dark-only). Documented, not a defect.
- Cannot screenshot-verify Paper boards from this environment; spacing engineered but worth a human eyeball pass.

## Compliance

- Zero NFL marks, wordmarks, or logos — §14 clean.
- Signal green is a generic sports-ops accent, not league IP.

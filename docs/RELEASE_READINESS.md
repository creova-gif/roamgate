# RoamGate — Release Readiness

_Assessed 2026-12-28 against commit `31e1dea` + pending docs branch._

## Gate scorecard

| Gate | Status | Evidence / blocker |
|---|---|---|
| 1 Product completeness | ✅ | Core workflows end-to-end; no production fake implementations (demo surfaces are labeled demos by design). |
| 2 Architecture | ✅ | Documented in `docs/PRODUCT_ARCHITECTURE.md` + ADR-001; stateless, deterministic, dependency-free. |
| 3 Brand | ✅ | Paper kit audited (`docs/DESIGN_SYSTEM_AUDIT.md`); 14 boards / ~48 tokens; all shipped screens implement the system. |
| 4 UI/UX | ✅ | Ops console, fan app, live ops, 7-page marketing site — responsive, localized, offline-capable. Human eyeball pass on Paper spacing still recommended. |
| 5 Marketing | ✅ | Site live; deck PDF + walkthrough script in `docs/submission/`; benchmark page shows verified numbers. |
| 6 Repository | ✅ | README, CONTRIBUTING, SECURITY, CHANGELOG, LICENSE, AGENTS/CLAUDE rules, CI + Pages workflows, PR template (this branch). |
| 7 Quality | ✅ | 8/8 unit tests; `node --check` on JS; Docker build verified; no TODO/FIXME/mock findings in production paths. |
| 8 Release | ⚠️ Partial | Pages deployment verified live. Open items below require humans/external accounts. |

## Verified deployment

- **Live:** https://creova-gif.github.io/roamgate/ — `/`, `/demo/`, `/demo/fan.html`, `/demo/ops.html`, `/demo/engine.js` all return 200 (verified post-deploy).
- **Auto-deploy:** push to `main` touching `site/**`, `demo/**`, `scripts/build_web.sh` triggers `deploy-pages.yml`.
- **API image:** `docker build -t roamgate .` verified; serves `/v1/*` + static in one container.

## Outstanding external dependencies (cannot be closed by code)

1. **Pitch video** — script ready at `docs/submission/WALKTHROUGH_SCRIPT.md`; needs screen recording (~2 min).
2. **Real-world validation** — Hub scoring requires proof of validation (users/pilots/metrics). Simulation benchmark exists; a campus-event or beta walkthrough would materially strengthen the application.
3. **Hosted `/v1/*` API** — needs any shell-capable Python host (Docker image ready). Optional for submission; static demo covers evaluators.
4. **OG image asset** — Paper board 17 exists; export a PNG and add `og:image` meta when convenient.

## Rollback

Pages deploys are per-commit; revert the commit and the workflow redeploys. Docker image is stateless — roll back by redeploying the prior tag.

# FINAL — 125b-writeup (22 Oct 2026 IST)
**Verdict (frozen rule): INCONCLUSIVE.** 8,400/8,400 rows, no duplicates, validate PASS; key numbers independently recomputed (match).
- H1 NOT MET: B gain (4-shot mean - 0-shot) +12.17 pp, two-way 95% CI [+6.28, +17.83], item-only [+9.89, +14.42]; B0 25.0%, B4 mean 37.2% (draws 40.8/37.3/41.2/33.2/25.2/45.3, SD 7.16).
- H2 MET (negative gain): D gain -10.97 pp, two-way [-14.69, -7.31], item-only [-14.47, -7.53]; D0 85.5% [82.7, 88.2], D4 mean 74.5% [71.1, 77.9] (SD 1.48). DISPROVEN not met (LB < +5).
- D4-B4 +37.36 pp [+31.36, +43.69]. B4 collapses onto draw-dependent classes; D4 over-predicts Business (32-43%).
- Compute: CPU, 0 CU; scoring 08:31:28-09:37:10 IST (65.7 min); waited ~11 min for RAM (another agent's llama-server).
Files: RESULTS.md (+RESULTS.build.orig.md), results/{summary.json,RESULTS_TABLES.md}, results/figures/*.png, results/diagrams/*, results/tables/*, scripts/{spotcheck,make_figures,make_diagrams}.py, issues-found/03-05 + updated index/01, parent ../issues-found/01 + README updated, /workspace/tig-posts/125b/post.md + images/, INDEX.md line.
Remaining: nothing required. No git, no push, no publishing.

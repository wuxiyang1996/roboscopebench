# <img src="site/assets/scope.svg" width="48" height="48" align="center" alt=""> RoboScopeBench

**Embodied Reasoning-Aware Long-horizon Planning and Tool Use Across Robots**

机器人能否通过写代码和做物理实验，发现工具的用途、判断自身能力，完成需要多步操作的任务？

主站：[wuxiyang1996.github.io/roboscopebench](https://wuxiyang1996.github.io/roboscopebench/)

This repository hosts the bilingual RoboScopeBench site and reference videos. The paper evaluates 246 configurations across 29 task families and nine robot platforms. Explore the paper's figures, try the verifier examples, and trace results to individual reference recordings.

- [基准设计 / Benchmark design](https://wuxiyang1996.github.io/roboscopebench/benchmark.html)
- [任务图集 / Tasks](https://wuxiyang1996.github.io/roboscopebench/tasks/)
- [RoboScopeBench 论文结果与交互图 / Interactive results](https://wuxiyang1996.github.io/roboscopebench/results.html)
- [研究问题 / Research](https://wuxiyang1996.github.io/roboscopebench/research.html)
- [失败分析 / Failure analysis](https://wuxiyang1996.github.io/roboscopebench/results.html#failures)
- [结果讨论 / Discussion](https://wuxiyang1996.github.io/roboscopebench/results.html#discussion)
- [A.2 难度与机器人 / Difficulty and robots](https://wuxiyang1996.github.io/roboscopebench/results.html#robots)
- [A.3 退出与匹配目标 / Matched exits](https://wuxiyang1996.github.io/roboscopebench/results.html#exits)
- [运行与评分 / Execution guide](https://wuxiyang1996.github.io/roboscopebench/guide.html)
- [完整安装、环境恢复与 agent 测试手册](https://github.com/wuxiyang1996/robo-si/blob/main/doc/hf-246/README-zh.md)（需要仓库权限；HF 下载另需数据集权限）

The site presents **246 recorded configurations across 29 families and six categories**. The original download lists 247 public configuration IDs. The paused F3 design remains in the source catalog. Videos are encoded at 8× and play at the browser's normal rate.

Start with one demo per category on the homepage or browse all 29 families in the gallery. Each configuration links to the six measured scores on the results page. Videos support inline controls and fullscreen, use same-origin MP4 URLs, and are prepared from the selected Nyx originals at up to 1080p. Native 720p recordings retain their original resolution.

Each of the 246 tasks lists its embodiment, tools, task features and applicable difficulty levels. A task that tests both a basic action and independent planning appears under both L1 and L2. A bilingual note explains each tag using the original scene. The 14 original tool-scene layers appear separately.

Each video presents a reference execution, with its goal, scene conditions and demonstration notes alongside it. Agent evaluations use the execution and scoring workflow in the guide.

## Site source

| Source | Purpose |
| --- | --- |
| `site/content/site.json` | Site structure, category and family metadata |
| `site/content/pages.json` | Bilingual research and installation / agent guide |
| `site/content/tasks_*.json` | Task goals, scene conditions and demonstrated scope |
| `site/content/task_facets.json` | Four-axis tags, applicable difficulty levels and their rationales, and original tool-scene layers |
| `site/assets/` | CSS, browser JavaScript and selected paper stills |
| `tools/overview.py`, `tools/research_page.py` | Interactive shelf walkthrough, family wheel and verifier exercises |
| `tools/benchmark.py`, `tools/variations.py` | Task families, robot coverage, matched exits, controlled variations, difficulty and protocol |
| `data/video-gallery.json` | Preserved video receipt and provenance; not editorial copy |
| `site/content/playback_media.json` | Same-origin browser files and their pinned release bundle |
| `site/content/leaderboard.json` | Audited 246-task result snapshot and source SHA-256 hashes |
| `tools/import_leaderboard.py` | Import a local result bundle without rerunning experiments |
| `tools/import_workspace_results.py` | Import verified native scores across all retained Astra campaigns |
| `tools/workspace_leaderboard_page.py` | Export Astra scores and verification evidence |
| `tools/benchmark_data.py`, `tools/benchmark_page.py` | Validate and render the six-system paper results and downloadable CSV |
| `tools/import_astra63.py`, `site/content/astra63-results.csv` | Reproduce the public Astra 6.3 scores and pass flags from the December 21 archive |
| `site/content/benchmark-rosters.csv` | Controlled robot rosters in paper figure order |
| `tools/build_site.py` | Generate the publishable `dist/` directory |

## Build and preview

Python 3 is required. Building and checking the site use the standard library; no package installation is needed. The first build downloads and verifies the browser-media bundle, then reuses the ignored local cache.

```sh
python tools/build_site.py
python tools/check_site.py --root dist
python tools/check_leaderboard.py
python tools/preview_site.py --port 8765
```

Open <http://127.0.0.1:8765/roboscopebench/>. Paths include the GitHub Pages project prefix `/roboscopebench/`. The Pages workflow builds and publishes `dist/`; generated files are not edited by hand.

## Current pages and source history

The published site contains task descriptions, research questions, interactive benchmark results and the usage guide. The previous leaderboard URL redirects to the results page. Old research and archive pages are no longer reproduced on the website. Known former HTML addresses redirect to the relevant current page. Original evidence and source history remain in Git; the video manifest retains the provenance and checksums of the reference recordings. Obtain execution materials through the current download guide.

See [maintenance instructions](docs/MAINTAINING.md) for content ownership, validation, provenance, and publication.

## Paper results (2026-12-21)

The [results page](https://wuxiyang1996.github.io/roboscopebench/results.html) compares the six systems with complete evaluations on all 246 configurations. Astra 6.3 passed 96 of 246 cases (39.02%). Astra 6, labeled `Astra` in earlier exports, passed 27 (10.98%). The [per-configuration CSV](https://wuxiyang1996.github.io/roboscopebench/data/roboscope-results.csv) preserves each system's native scores and pass flags separately.

## Historical result snapshot (2026-11-29)

The Astra 6 snapshot reconciles all 246 unique Astra tasks across the local campaigns, repair evaluations and archived remote results. The original remote bundle alone covered 99 tasks and omitted the subsequent local runs. The full inventory preserves each selected result's campaign, reasoning effort, source hashes, native score and 0–100 stage score where available. The counts below come from `site/content/leaderboard.json`.

Missing and invalid scores stay empty in CSV and `null` in JSON. The fraction of confirmed successes over 246 is labelled a lower bound until every task has a valid score. Stage means show their actual denominator and never fill missing values with zero. The aggregate includes different providers, high/xhigh settings and retries, and is not a fixed-budget single-pass leaderboard run.

To refresh from the workspace evidence audit:

```sh
python ../../scripts/score_workspace_246.py
python tools/import_workspace_results.py ../../results/workspace_246_20261123/audit.json
python tools/build_site.py
python tools/check_site.py --root dist
python tools/check_leaderboard.py
node --check site/assets/results.js
```

The audit verifies independent native verdicts and frozen-policy manifests. The importer checks result and native-verdict SHA-256 hashes before publishing a sanitized field allowlist. Public downloads include stage-level evidence and portable source identifiers; raw logs and credentials are excluded. All raw evidence and original attempts remain in the workspace. `tools/import_leaderboard.py` and `tools/leaderboard_page.py` retain the original bundle-only import/render implementation for historical reproducibility; the current build preserves the historical data exports.

The separate November 29 Hugging Face four-model release contains 221 attempted cases per model, ranked by retrospective stage reward on 159 shared cases with compatible rubrics. This live-action protocol differs from Astra's Codex policy-development and independent-evaluation protocol. Missing scores remain missing; the 25 cases outside the release are listed explicitly. The four-model stage reward scale is 0–1, while Astra's retained stage scores use 0–100. Rescaling alone does not make these protocols comparable.

To import the downloaded release (NumPy is required only for checking the action arrays):

```sh
python tools/import_four_model_rewards.py ../../results/four-model-rewards-20261129
```

The importer checks all eight SHA-256 manifest entries, every indexed action-array shape and control interval, all 776 canonical native verdicts and validation receipts, unique model/case keys, case-set alignment, and all published means. It does not rerun retrospective stage graders. The build exports 884 reward rows and a sanitized evidence index; original trajectory archives remain in the HF release and local results directory.

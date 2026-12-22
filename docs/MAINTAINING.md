# Maintaining the research site

GitHub Pages at <https://wuxiyang1996.github.io/roboscopebench/> is the main destination. Update this repository and its Pages workflow; do not republish a parallel Sites version as the current site.

## Edit the sources

| File | Edit here for |
| --- | --- |
| `site/content/site.json` | Branding, six categories, family membership, category sharing posters, and shared bilingual keywords |
| `site/content/pages.json` | Current research and usage guide |
| `site/content/research_interactive.json` | Three evaluation phases, seven sandbox components and their walkthrough, in both languages |
| `site/content/tasks_*.json` | Bilingual task goals, scene constraints, and demonstrated scope |
| `site/content/task_facets.json` | Four tag vocabularies, all applicable difficulty levels and their rationales, and original tool-scene layer evidence |
| `site/assets/site.css`, `site/assets/design.css` | Base layout and shared styling |
| `tools/overview.py`, `site/assets/overview.*` | Shelf walkthrough and selectable task distribution |
| `tools/benchmark.py`, `site/assets/benchmark.*` | Robot and tool groupings, platform totals and exit matches |
| `tools/variations.py`, `site/assets/variations.*` | Controlled variations, difficulty and protocol |
| `site/assets/questions.*` | RQ scenarios, keyboard navigation and verifier states |
| `site/assets/site.js` | Browser behavior |
| `tools/build_site.py` | Current-page generation and legacy redirects |
| `tools/research_page.py` | Research page composition and interactive component markup |
| `tools/check_site.py` | Static validation |
| `data/video-gallery.json` | Video provenance receipt: preserve its accepted source data |
| `site/content/playback_media.json` | Browser derivatives, original-source hashes, and the pinned media bundle |
| `tools/prepare_playback_media.py` | Rebuild and verify web videos from the selected Nyx originals |
| `tools/playback_media.py` | Verify the release bundle and copy browser media into the site |

Only `research` and `guide` in `pages.json` are rendered. Each page has `title_zh`, `title_en`, `lead_zh`, `lead_en`, and `sections`. A section has `id`, bilingual `title_*` and `body_*`, and optional `links` with `label_zh`, `label_en`, and `url`. Bodies are plain text, not HTML; separate paragraphs with `\n\n`.

Sections can also contain `blocks`. Supported block types are `code` (`language`, literal `text`), `table` (`columns_zh`, `columns_en`, `rows_zh`, `rows_en`), `list` (`items_zh`, `items_en`), and `note` or `paragraph` (`text_zh`, `text_en`). Keep bilingual arrays the same length and every table row the same width. Code is HTML-escaped when rendered and copied as literal text; do not insert HTML into command examples.

The research page has a dedicated editorial layout. Keep its existing section anchors, including `tracks`, `agent-interface` and `rq1`–`rq3`. The interactive evaluation phases live in `research_interactive.json`; update them alongside the protocol prose in `pages.json`. The sandbox diagram explains logical responsibilities and data flow, not a one-container-per-component deployment. The R1 bridge example uses H4-B01.W to explain privileged mode. All explanations are present in the HTML; JavaScript adds tabs, component selection and the manual walkthrough. Test phase arrow keys, all seven components, Previous/Next boundaries and language switching on desktop and a narrow viewport. Do not place translated attributes on a parent containing controls: language switching replaces translated elements' text content.

Task cards display `goal_zh`/`goal_en`, matching `conditions_zh`/`conditions_en` arrays, and any `scope_zh`/`scope_en` directly below the video. Describe what must happen, the scene and physical constraints, and what the recording actually demonstrates. Preserve configuration-specific simplifications, correct-exit criteria, and acceptance limits. `description_*` remains search metadata. Do not reintroduce expandable old-record panels, render version labels, or links to former task pages. A recorded reference success is not a learned agent's score, and an interface probe is not a full successful policy run.

Use direct, natural prose in both languages. State the task goal, physical setup and demonstrated behavior. Keep relevant limits specific: preconnected ropes, fixed joints, reduced goals or missing recorded states. Explain evaluation methodology in the research and usage pages, and keep repeated caveats out of individual cards. The visible `scope_*` heading is “演示说明 / About this demonstration”.

Typography is shared by all current pages in `site/assets/site.css`. Use `rem` for font sizes so browser font preferences remain effective. The default body is 18px at a 16px browser root, with most task and document text at 16–18px and secondary labels at 12–15px. Preserve the larger mobile sizes; allow navigation, filters and task labels to wrap instead of shrinking the text. Check long English labels as well as Chinese copy before publishing a typography change.

The homepage and `tasks/` share a compact task-family gallery. Six category buttons and an “All” button filter 29 representative videos. Clicking a poster plays the video in that card; a separate title and task-count link opens the family's variants. The homepage starts with one family per category. The gallery lists all 29 recorded families, and explicit category links still select their requested category. Representatives come from `family_representatives` in the original media manifest, including `TT-R-G-U` for the arm-versus-humanoid example. Category pages use the same family cards; the single-family dynamic category directly shows its tasks. The old F3 address points to the deformable objects category. The catalog preserves the paused design. The homepage links its three shelf examples to the H1 recordings and its research questions to the interactive H4 exercises.

Category controls use native buttons with `aria-pressed`; play, retry and fullscreen controls are separate from navigation links. Preserve category selection when reloading or changing language, and keep all family links usable without JavaScript. Individual task pages retain their video players, search, and task filters. Videos load only after a click, pause when filtered out or offscreen, and offer native playback controls. Never wrap a player in a navigation link or use a release-download URL as the browser media source.

The four tag axes are `embodiment`, `tools`, `task`, and `difficulty`. Their URL values are stable slugs; bilingual labels belong in `task_facets.json`. Every recording must have all four dimensions. Show every value in homepage, category and family-card summaries as well as individual task cards; wrap long labels instead of truncating them with `+N`, ellipses or hidden rows. Tools describe physical tools available in the scene, including candidates, rather than APIs or guaranteed use. The family gallery tests all selected tags against the **same recording**, not against independent family-wide unions. Selected tags carry into both the family title and task-count links. Individual cards expose the same tags as filter buttons. The six primary category buttons remain a separate filter.

Difficulty lists each capability level the original task exercises.

- **L1 · Basic execution:** direct operations or short action sequences with a clear approach.
- **L2 · Adaptation and planning:** multi-step actions under known constraints, tool or body adaptation, or coordination between robots.
- **L3 · Diagnosis, recovery and distractors:** hidden states, misleading candidates or faults that call for diagnosis, recovery or experiments to judge feasibility.

Assign each recording the applicable values from `l1`, `l2` and `l3` in ascending order. Ground each tag in an observable action or a decision required by the original scene. In `difficulty_note_zh` and `difficulty_note_en`, write one line per tag beginning with its level and a middle dot, such as “L1 · ”. Each selected level must occur exactly once. The gallery includes a task in every matching level filter.

Keep the 14 original tool-scene layer declarations separately in `source_scene_layer`, with `value` (`layer-1`, `layer-2` or `layer-3`), `note_zh`, `note_en`, and `sources`. Other records use `null`. These source layers describe the proposal's cumulative, same-seed tool scenes and appear as “原始工具场景层 / Original tool-scene layer”; they use a separate field from the task's difficulty tags. Website difficulty metadata remains separate from evaluated-agent observations and prompts. Public copies are emitted in `data/task-facets.json` and `data/task-index.json`.

Each configuration links to its measured scores via `results.html?case=<record ID>#explore`. The search view reveals 12 more matches at a time and restores the visible range from `shown`. A direct fragment must reveal and scroll to its matching configuration, including targets inside the constraints disclosure. Validate both languages and mobile category selection. Native video posters are assigned on playback. The accessible play button displays a lazy image until then.

Adjacent guide blocks that share `optional: true`, `group_zh` and `group_en` render as one disclosure. Keep required commands visible and ensure copying a command preserves the original newlines.

## Interactive paper figures

Use the figure order in the manuscript. The filenames in the paper source have a different order.

| Paper | Site | Data and stills |
| --- | --- | --- |
| 1 | `research.html#rq1` through `#rq3` | R1 examples from H4. Hypothetical decisions are separate from the measured pass flags in `model-case-results.csv`. |
| 2 | `#walkthrough` and `#atlas-wheel` | H1 reference frames from `h1_stage_walkthrough` and the H1 examples. The wheel uses every recorded family in `video-gallery.json`. |
| 3 | `benchmark.html#atlas`, `#platforms`, `#matches` | `benchmark_data.py` derives the groups and matches. Robot silhouettes and paired cabinet examples come from `roster_icons` and `m1_feasibility`. |
| 4–5 | `benchmark.html#variations`, `#difficulty` | H1, M4 and F6 source references are listed in `variations.py`. |
| 6 | `benchmark.html#protocol` | The H1S-03 camera probe and external views are separate runs from `protocol` and `protocol_external_views`. |

Only the selected browser assets are included. The build runs without a checkout of the paper. When replacing a still, check its recorded ID, simulation time, target position and any overlay coordinates in both languages.

## RoboScopeBench results

`results.html` shows the six systems with complete results for the paper's 246 configurations. The former leaderboard URL redirects to the results page. Historical score and evidence downloads remain available at their original data URLs. The site build reads the native scores and success flags from `site/content/model-case-results.csv` and `site/content/astra63-results.csv`, task labels from `task_facets.json` and ordered robot rosters from `benchmark-rosters.csv`. The roster records the controlled team, including repeated robots. A list of platform tags alone cannot recover that information.

The historical model key `Astra` refers to Astra 6. To reproduce the Astra 6.3 input, run `python tools/import_astra63.py <archive.zip>` locally with the December 21 archive. The importer verifies the SHA-256 of the aggregate and writes only case IDs, native scores and pass flags. Keep the archive outside the repository. Count a positive score as partial credit only when the recorded pass flag is false. For example, H1S-01 passes at 0.35 for Astra 6.3.

The build checks the main table, credit totals, category counts, robot groups and overlap against the paper. The export at `data/roboscope-results.csv` has one row per configuration, with 0–1 scores, explicit pass flags and pipe-separated matched IDs. The difficulty chart uses all applicable labels in `difficulty_tags`, so a case can appear in multiple groups. The export also retains `highest_difficulty`. Safe exits match feasible goals by family, roster and tool set. The multi-roster comparison only counts feasible goals.

The failure analysis at `results.html#failures` pairs reference recordings with independent measurements for the six systems. Select a specific example with `?failure=FT-L1.F#failures` or `?failure=H1S-09#failures`. The default is TT-R-U-G. Run `python tools/import_failure_metrics.py <archive.zip>` locally to rebuild `site/content/failure_metrics.json` from the December 21 archive. The program outcomes include only the 210 configurations with exit codes for all three fixed-policy systems. Keep the reference playback and the evaluated runs clearly distinguished.

The discussion at `results.html#discussion` uses `discussion_data` in `tools/benchmark_data.py`. Count an exit once if the same system also passes any matched goal. Collapse these joint passes by family, roster and tool types separately for each system before comparing the 13 groups. Three passes per system include only one group shared by all three.

Check the category plot in all three modes, including the empty categories for safe exits. Test the table switch, case search, the three expanded appendix sections at `#explore`, `#robots` and `#exits`, the older `?view=robots#explore` and `?view=exits#explore` bookmarks, keyboard access to the detail dialog and the links to reference demonstrations in both languages.

## Routes and local checks

The project prefix is `/roboscopebench/`. Current routes are:

- `index.html`, `research.html`, `benchmark.html`, `guide.html`, `results.html`
- `tasks/`
- `tasks/search.html`
- `tasks/categories/<id>.html`
- `tasks/families/<ID>.html`

Use Python 3; the build, validator, and preview tools require only the standard library.

```sh
python tools/build_site.py
python tools/check_site.py --root dist
python tools/preview_site.py --port 8765
```

Preview <http://127.0.0.1:8765/roboscopebench/>. Check both languages, category selection, thumbnail navigation, mobile layout, keyboard focus, and playback in at least one complete family gallery. Confirm that the “All” view includes 29 families and that F3 is described separately. Check that all four tag groups wrap fully at 320px, that each task shows a reason for every difficulty tag, and that original scene layers have their separate label. Check the visible M4 goal, constraints, and preconnected scope, the guide's download/install/agent steps and copy buttons, and an old M4 URL redirect. Static validation checks family coverage, direct links, representative posters, visible task conditions, escaped code examples, legacy redirects, and all 246 task players. It cannot establish that videos visually match their physical records or that a robot policy succeeds. Report browser and visual checks separately.

`dist/` is generated and ignored. Do not edit it as the source of truth. Each build replaces this repository's generated directory so retired HTML and assets cannot remain from an earlier build. The workflow uploads only `dist/`, not the entire source and evidence repository.

The earlier `import_gallery.py`, `apply_h1_media.py`, `select_dynamic_demo.py`, and `check_gallery.py` tools document historical imports and media corrections. They do not generate the current site. Maintain the current layout through `build_site.py` and the `site/` sources.

Edit multilingual JSON as UTF-8 files. Avoid passing literal Chinese through a PowerShell pipeline whose output encoding is ASCII. The validator rejects damaged text, incomplete descriptions, and keywords outside the shared vocabulary.

## Current pages and original evidence

Gallery videos are already encoded at 8×; the browser should play at 1×. Keep the selected media URLs, hashes, source execution, timing, and acceptance scope traceable. Do not describe a visual asset replacement as a new physical run or imply that unrecorded joints were recovered.

Browser media lives at same-origin `media/videos/<ID>.mp4` and `media/posters/<ID>.jpg`. The browser never needs the GitHub Release download redirect. The build obtains a hash-pinned bundle from the assets repository, checks each file, and copies only the manifest's media into `dist/`. The local `.cache/browser-media/` directory is ignored. Keep all 246 videos present and total media below 900 MiB so the complete Pages artifact stays below its 1 GB limit.

To regenerate media, use `tools/prepare_playback_media.py` with a verified source map whose `source_manifest_sha256` matches `data/video-gallery.json`. Each source file is also checked against that catalog's `source_8x_sha256`. The browser profile is H.264/yuv420p, CRF 18, medium preset, at most 1920×1080 and 30 fps, with no upscaling, no audio and a faststart MP4 header. Native 720p remains 720p. The tool fully decodes every output and verifies duration within one output frame. Posters retain the selected source timestamps. Encoding needs FFmpeg plus FFprobe or PyAV; ordinary builds need only Python's standard library and network access for the first bundle fetch.

Package only the manifest's `media/` files into a ZIP, publish it as an immutable asset release, and add its URL and SHA256 under `bundle` in `site/content/playback_media.json`. Do not replace the original recording receipt. Verify live `video/mp4` responses and byte-range requests after deployment, then test actual advancing playback, seeking, fullscreen, and mobile layout. A successful HTTP response alone does not prove browser playback.

The website publishes current research, task, and guide content only. Previous HTML pages, archive asset trees, and raw evidence trees are not copied into the deploy artifact. Source history and original evidence remain available in Git; they are not additional public website versions.

`data/legacy-routes.json` maps previous HTML addresses to current pages. Both the old route and its former `archive/pages/` counterpart contain a small redirect, not the old document. Redirects preserve query strings and map known task fragments to their current recording IDs. For example, `archive/pages/archive-m4-20261104.html#M4-01` opens `tasks/families/M4.html#M4-01`. The 404 resolver uses the same current-route map and no longer redirects raw files into an archive. Machine clients must use the documented release download addresses; do not manufacture missing files or silently substitute unrelated evidence.

The source baseline `b395aee4e0254f1264b5b5c5479f09d5052e991e` is used only to enumerate former HTML routes. Do not link active pages to the retired Sites domain or to old HTML routes. The immutable video manifest keeps its original provenance fields for verification; those fields are not navigation links in the task cards.

## Keep installation claims grounded

The full execution guide is maintained in the access-controlled [robo-si repository](https://github.com/wuxiyang1996/robo-si/blob/main/doc/hf-246/README-zh.md). Use `doc/hf-246` for the base environment and `doc/efe-246` for the Standard and Privileged update. Label restricted links and check both manifests against their pinned revisions.

The current usage page presents the verified release's download, installation, environment checks, and agent-testing commands directly. Before changing a command, check its actual release script and CLI arguments. Preserve fixed release identifiers where reproducibility requires them. Access to the public website does not grant access to private GitHub or HF material. Environment restoration, no-op probes, historical regrading, and full agent evaluation have different verification scopes.

## Publish and verify

Run the build and validator before publishing. After the Pages workflow succeeds, verify that the deployed commit is the intended one and check the live homepage, a category, a family, both languages, the guide, and legacy redirects. A successful build alone does not prove deployment or playback.

GitHub Pages documents a ten-minute deployment limit; `actions/deploy-pages@v5` caps its polling timeout at ten minutes. A longer workflow job timeout does not create a thirty-minute Pages synchronization allowance. Keep the published artifact focused on the website while retaining the original evidence in Git.

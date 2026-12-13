# HORIZON — Stay ahead without falling behind

A subscription-independent professional intelligence utility for CA students, qualified accountants, and finance, audit, risk, analytics and business technology professionals. This version requires no ChatGPT account or paid AI API. Python's standard library collects RSS metadata, ranks and deduplicates signals, writes a durable archive and renders a mobile-friendly static dashboard. GitHub Actions schedules the process.

## v2.0 — Shared professional intelligence

Horizon is now intended for a broad professional audience, independent of examination dates. Daily relevance scoring and weekly/monthly synthesis use a general professional editorial profile. Career discovery includes finance analysts, internal audit, FP&A and chartered accountants. The public dashboard no longer changes phase or limits collection based on November 2027.

The shared Catch-Up dossier covers a rolling 365-day publication window, refreshes monthly, and continues beyond 2027. Earlier personal dossiers are preserved as legacy records, not used as the shared rolling report. Original archived article scores and historical reports are retained; newly evaluated scores use professional relevance. The latest collection remains selective.

Visitors can use the shared report without signing in or enter optional personal catch-up dates. Personal dates are stored locally in their browser and are not transmitted to Gemini or GitHub. The date-range view filters existing retained articles and links to available reports; it is not a custom AI synthesis. The archive and report exports remain downloadable. No extra credentials or per-visitor AI calls are required. The published repository and archive are public, including earlier historical commits; do not store sensitive information in them.

The fixed examination dates and study rules documented in earlier version notes below are superseded by v2.0.

## v1.4 — Professional Catch-Up Dossier

The Catch-Up tab presents a cumulative study-period snapshot from 1 December 2026 through 30 November 2027. The first eligible run generates a preview, normal refreshes occur monthly, and the first eligible run after 30 November 2027 attempts the completed-period dossier. Failed AI refreshes retain the prior successful snapshot with its actual date range and retry at most weekly. After successful final generation the study-period dossier is cached. Collection continues independently.

The dossier counts all eligible retained signals in the period, groups them by publication month and selects up to 48 source records with representation across observed months. Gemini can return up to 16 evidence-linked insights across significant developments, AI and technology, regulation and reporting, audit and risk, career and skills, interview preparation and a four-stage optional 30-day learning roadmap. The roadmap is intended only after the student confirms exams have ended; no assumption of qualification or completion. Every displayed AI item must cite 1–4 sampled source IDs. Empty sections are omitted. Monthly report summaries are included as context only when their supporting IDs are in the sample.

The timeline links to actual archived sources and available monthly reports. Download report exports the available dossier as a portable Markdown file with source URLs. The source archive remains separately downloadable. No new secrets, service or notification is required. If AI is unavailable, the dossier provides a labelled archive overview, or retains the last successful preview. A sample-based synthesis is not exhaustive, independent fact verification, legal advice or evidence of employer demand. The final period boundary is a planning assumption, not confirmation of examination completion.

## v1.3 — Knowledge Synthesis

Weekly intelligence covers the completed Sunday–Saturday week and is generated on Sunday or the next successful run that has relevant archived material. Monthly intelligence covers the previous completed calendar month and a current month-to-date preview; previews refresh on Sundays and the completed month replaces the preview after month-end. Reports are saved in the existing archive JSON and exposed through the Weekly and Monthly tabs with historical period selection. There is no new service, secret or notification.

Reports use up to 20 eligible archived signals per weekly period and 28 per monthly period. Noise and out-of-period records are excluded. One structured Gemini batch handles due reports; completed AI reports are cached. Missing/invalid AI responses produce a clearly labelled archive overview, retryable on a subsequent day. Existing successful previews are preserved if a refresh fails. Every accepted insight references 1–4 actual sampled archive IDs; themes require at least two. Sections are only shown if there is a supported insight. Coverage notes disclose collection days and gaps, with direct links to supporting sources. The report may include connections, deeper analysis, career signals, interview questions, concrete monitoring topics, and one optional <=90-minute exploration in monthly reports before July 2027.

These are AI interpretations of selected archived metadata and publisher excerpts, not independent fact verification, measured job demand or exhaustive coverage. The first deployment can create reports only for periods with existing archive entries or collection records; it does not fabricate older history. Gemini quota/availability may affect synthesis, but collection and archiving continue without it.

## v1.2.1 — Reliability and editorial cleanup

The RBI direct feed remains configured and is attempted first. If it cannot be retrieved or parsed, Horizon performs a targeted Google News RSS search restricted to RBI domains. The fallback is labelled discovery, shown separately under collection status, and never counted as a successful direct feed. No claim of equivalent or complete RBI coverage is made. If both attempts fail, the source remains unavailable. Feed error labels distinguish invalid XML, non-feed documents and HTTP failures. Routine lookback may reset when every configured source or its explicitly reported fallback was reached; this is retrieval continuity, not full coverage.

Gemini must return a valid unique ID, category, kind and five scores for every shortlisted item. Selection rationale, professional implication, next step and evidence paraphrase are optional; omitted, empty or non-string commentary becomes empty rather than failing a valid batch. Generic advice is discouraged and suppressed in the dashboard. No scoring or source verification requirements are relaxed. Existing archive records remain intact.

## v1.2 — Source intelligence

Four candidate direct publisher RSS URLs (RBI, SEBI, SEC and Federal Reserve) and two targeted discovery queries for IFRS and audit standards extend the configured sources from 12 to 18. Direct-feed endpoint availability is not assumed: the next live run will report individual successes or errors; HTML or non-feed XML is not counted as success. Discovery queries are still Google News RSS, not direct official retrieval.

For up to eight shortlisted direct publisher links, a bounded HTTPS-only allowlist and robots.txt check permit reading accessible HTML on approved hosts; redirects, blocked pages, PDF-only pages, unapproved domains and opaque Google News links are not bypassed. The extractor requires matching headline terms and substantive article/main paragraphs. Evidence is labelled Publisher page excerpt, Publisher RSS excerpt, or Headline only. Only short supplied excerpts go to Gemini; raw page text is not stored in the public archive. Optional AI paraphrases are not independently verified facts. Confirm material claims at the source; no legal or exam applicability is inferred. Direct source retrieval does not guarantee comprehensive coverage.

The weighted model remains unchanged but calibration is updated: concrete developments scoring >=70 are daily eligible; specific authoritative-change signals can be daily eligible at >=60 if not classified as noise, or preserved for manual review otherwise. Background articles need >=55 and other ordinary eligible items >=50. The safeguard applies to specific title patterns and approved direct or reported official publishers, and is labelled as a selection signal rather than authentication. Up to eight shortlist positions are reserved for these signals; previous recent records can be reassessed without erasing their history. Classification still requires valid structured Gemini output. The dashboard shows direct-source coverage, evidence counts, optional source-excerpt-based paraphrases and score breakdowns. It can legitimately show zero daily picks. Full article verification, independent corroboration and automated legal status checking are not implemented.

No new key, paid service or setting is required. Check the latest run for source failures, evidence access and AI ranking; the previous v1.1 thresholds below are historical.

## v1.1 — Intelligent filtering

Python now deduplicates and shortlists up to 32 items per run, including selected same-day legacy or fallback entries when appropriate. One optional Gemini evaluation batch uses five 0–10 scores weighted 30/25/20/15/10 for CA career relevance, long-term significance, practical applicability, industry impact and novelty. Python calculates the final score and enforces the classification: Must Know (concrete development, score >=75); Worth Preserving (other eligible items, background requires >=60); Noise (explicit noise or below thresholds). Only Must Know appears in AI-ranked daily brief, up to five; up to 24 new eligible entries enter the archive per run. New noise is excluded and its ID cached for 30 days; previously archived noise is retained in JSON and saved bookmarks, not standard dashboard views. A malformed, missing or failed AI response causes an atomic rule-based fallback, not deletion. The existing Gemini transient retry is retained. If there are no new or pending candidates, the dashboard may show no AI assessment for that run while preserving previously selected same-day items.

Scoring is based on headlines and available RSS metadata only, not verified article content. Counts refer to the latest run; archive may include historical or rule-based entries. Costs/quotas depend on the selected model and account. No additional secrets or services required.

## 1. Deploy from iPad / phone (GitHub Codespaces)

1. Create a new repository named `horizon` at https://github.com/new. Select **Private** initially and tick **Add a README file**. Do not add any secrets to a file.
2. Download and extract `Horizon_Independent_v1.zip` locally. Alternatively upload the zip itself to the repository (Add file > Upload files), then open **Code > Codespaces > Create codespace on main**. If Codespaces is unavailable, extract locally and upload the files including the hidden `.github` directory by Git or another compatible client.
3. If the zip was uploaded at the repository root, run the following in the Codespaces terminal. These commands extract the package into the current repository, replace the starter README and remove the uploaded zip. Use a new repository, not an existing project.

```bash
unzip -o Horizon_Independent_v1.zip -d .
rm Horizon_Independent_v1.zip
python -m unittest discover -s tests -v
python horizon.py --offline
git add .
git commit -m "Initialize Horizon intelligence utility"
git push
```

4. Open **Actions > Horizon daily intelligence > Run workflow** on the default branch. If GitHub prompts you to enable Actions, enable them. Check the `collect` job logs and the `horizon-dashboard` artifact. If `git push` is rejected, check repository Actions permissions and default-branch protection. The workflow explicitly requests `contents: write`; your account or organization must allow it.
5. In private mode the portable HTML dashboard and JSON are downloadable under each successful workflow's **Artifacts**, and the durable archive is saved in `data/archive.json`. No public Pages site is deployed by default. To open offline, unzip the artifact and open `index.html` in a browser that permits local HTML/JS.

## 2. Optional convenient web dashboard

For a typically free GitHub Pages setup, a **public repository** may be required. If you choose this, everything committed in the repository (including collected public headlines and generic professional implications) becomes public. Never enter your personal data or API secrets into the archive. Bookmarks are stored locally in your browser, not in GitHub.

1. Set repository visibility to Public **only if comfortable**. Alternatively use a separate public clone/repository or an eligible private Pages plan.
2. Go to **Settings > Pages > Build and deployment > Source > GitHub Actions**.
3. Go to **Settings > Secrets and variables > Actions > Variables > New repository variable**. Name: `PUBLISH_PAGES`; value: `true`.
4. Run the workflow again. After the `deploy` job succeeds, open the Pages URL shown by GitHub under Settings > Pages. Bookmark it or use Safari Share > Add to Home Screen.

Default is intentionally private; publishing is opt-in. There is no login or password protection on a public Pages site. No GitHub Pages publishing is needed for core collection and archiving.

## 3. Optional AI enhancement (skip if you prefer no API)

Create an API key in Google AI Studio (https://aistudio.google.com/apikey), subject to availability and applicable terms/quotas. In GitHub: **Settings > Secrets and variables > Actions > Secrets > New repository secret**; use `GEMINI_API_KEY` as the name. Optionally set the repository variable `GEMINI_MODEL` to a currently available compatible Gemini model (default `gemini-2.5-flash`; verify current availability). The collector sends only selected public RSS metadata to the model and uses it for conditional CA implications, never as verification. If the API errors or is absent, the system continues with rule-based professional prompts. AI is used only for up to five selected new entries each run. Do not enable paid billing if you require zero spending; provider quotas/eligibility may change. No API key is ever embedded in the dashboard.

## 4. Optional daily notifications via Telegram

Create your bot via Telegram's @BotFather, start a chat with it, and obtain your chat ID using the Telegram Bot API locally. Store bot token and chat ID as GitHub **Actions repository secrets** named `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Never post a bot token in chat, source code or logs. Notifications contain selected titles and coverage, not personal information. They are sent only after scheduled successful collection/commit; September through November 2027 automatically suppresses Telegram notifications. Manual runs do not send them. Private repos link to workflow runs; public Pages-enabled repos link to the dashboard. Telegram delivery is optional and untested in this package.

## 5. Daily operation

- Schedule: 02:30 UTC / 08:00 IST every day; GitHub schedules are best-effort and can be delayed or skipped. Check Actions history periodically. GitHub can disable inactive scheduled workflows; if that happens, re-enable them. Public-repo runners are commonly free within applicable terms; private repo minutes and artifact storage have plan limits. GitHub and API policies must be checked at deployment.
- Sources: 11 topic discovery RSS queries and one configurable publisher feed. `sources.json` is editable. Discovery URLs can be aggregator links and are not primary-source proof. The feed URLs and current accessibility have not been verified in this environment. Add trusted publisher RSS/Atom endpoints using `url`, `tier: publisher`, a unique `id` and an existing category.
- Coverage: every run records individual feed successes/failures and lookback. Successful RSS retrieval does not prove complete news coverage. First run looks back seven days. Later runs use up to 30 days to recover gaps. The collector stores up to 24 new signals per run, displays up to five in the daily brief, and prioritises breadth across domains. Ranking uses keyword heuristics rather than the original proposed weighted evidence model. Repeated titles/URLs and near-identical headlines are deduplicated; semantic duplicates can still occur.
- Views: Today, rolling 7-day Weekly, selectable Monthly, searchable Archive, Career radar, and local Saved. Weekly/monthly views currently provide ranked reading and domain counts, not independently researched deep dives. Career radar is a watchlist and headline collection, not verified job-posting analysis. No separate weekly/monthly notifications: optional Telegram adds pointers on Sundays and first day of month when there is an update. The dashboard phase changes in July, September and December 2027; collection continues daily until you disable the workflow. No exam completion is assumed.
- Archive: `data/archive.json` plus Git history; `docs/archive.json` is its portable copy. To prepare a post-exam dossier, use the exported JSON with your preferred AI (or review the archive yourself). Automated long-form dossier generation and verified article-level research are not part of this first version.
- Live retrieval is limited to feed metadata. Original article facts, statistics, dates of events, regulatory status and job requirements must be confirmed independently. No fabricated example news is embedded in the production dashboard. No guarantee of comprehensive coverage.

## 6. Local testing / recovery

Requires Python 3.10+ with IANA time-zone data. No third-party Python packages. From repo root:

```bash
python -m unittest discover -s tests -v  # mocked, no network
python horizon.py --offline             # regenerate from archive, no network
python horizon.py                       # real network collection, writes archive
python -m http.server 8000 --directory docs
```

Open http://localhost:8000 when running the local server. The `docs/index.html` file is self-contained for browsing; `archive.json` is separate only for export. For backup, clone the repository or download the archive JSON. If all feeds fail, the dashboard shows a coverage gap rather than an invented briefing. If the workflow fails before commit, use Actions logs and rerun after fixing the error.

## 7. Project files

- `horizon.py` — collector, ranking, optional AI and notification, rendering
- `sources.json` — feed definitions
- `dashboard.html` — responsive HTML/JS dashboard template
- `data/archive.json` — durable archive
- `docs/` — generated site and export
- `.github/workflows/horizon.yml` — daily collection, commit, optional Pages and Telegram
- `tests/` — offline unit tests

**Status:** built and tested offline; not deployed, live feeds/optional external integrations not tested. Do not disable the existing ChatGPT Horizon automation until independent collection and archiving have succeeded in your repository.

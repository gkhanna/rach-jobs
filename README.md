# Rach Jobs

A focused guide to full-time, non-classroom higher-education student-support work near Providence.

**Website:** https://gkhanna.github.io/rach-jobs/

The starting list was rebuilt on December 26, 2026, using official employer inventories, public job feeds and source-checked possibilities. It is not a list of guaranteed vacancies or an eligibility guarantee.

## What is on the page

- **Open · checked:** employer status, full-time work, duties and mandatory qualifications reviewed.
- **Lead · needs confirmation:** a plausible role with an explicit unresolved question. Not a confirmed match.
- **Past example:** a source-backed historical role to watch, not an active vacancy.
- All **16 institutions**, including UMass Dartmouth, Bristol Community College and Bridgewater State University, with source-coverage notes and careers links.

No pay figures, personal contacts or sensitive identity information are published. Approximately 30 geographic miles does not mean a 30-mile drive. Check each campus and the employer's exact application wording.

## Weekly maintenance

The existing OpenClaw automation runs **Saturdays at 9 a.m. America/New_York**. It checks official pages and feeds first, uses job boards for additional discovery, and distinguishes a hard deadline from a priority-review date. A blocked page does not prove closure; presence in a feed does not by itself verify every requirement or a working application path.

GitHub Pages hosts the output; the search is not a GitHub Actions scraper. Publication uses a reviewed, non-forced GitHub REST API commit. Scheduling, evidence, credentials and private research stay outside this repository.

## Files

- `data/jobs.json` — curated roles, requirements, source links, dates and status.
- `data/schools.json` — the 16-school watchlist and current source coverage.
- `build.py` — validates data and generates `index.html`.
- `app.js` / `styles.css` — optional filters and responsive layout.

Run `python3 build.py`, `node --check app.js` and `git diff --check` before publication. Keep qualification/status validation intact. Preserve stable IDs and first-seen dates when updating a role; do not present rediscovery as a newly posted job.

The page is public and requests no indexing; it has no tracking, third-party JavaScript or application forms. Search-engine directives are not access control.

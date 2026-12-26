# Rach Jobs

A small, public, salary-free guide to full-time, non-classroom higher-education student-support work around Providence.

**Site:** https://gkhanna.github.io/rach-jobs/

## How it works

- `data/jobs.json`: curated listings, exact posting links, minimum requirements, deadlines, evidence and check dates.
- `data/schools.json`: the 16 institutions included in the weekly search.
- `build.py`: validates the data and generates the static, accessible `index.html`.
- `styles.css` / `app.js`: mobile layout and optional progressive search/filtering. The content remains readable without JavaScript.
- GitHub Pages publishes `main` from the repository root. No external JavaScript, analytics, API keys, or backend.

Run `python3 build.py` before committing data changes. The weekly research is performed by a separate scheduled OpenClaw agent, not by a GitHub Actions scraper. GitHub Pages only hosts the generated page. Weekly refreshes run Saturdays at 9:00 a.m. Eastern. Publication uses GitHub’s REST API to create one commit and a non-forced branch update; it does not require Git network transport. Scheduling, private notes, and credentials are deliberately outside this public repository.

## Editorial rules

Only call a listing open after checking the employer's active posting/application path. A blocked source means **unconfirmed**, not closed. Separate a hard deadline from a priority-review date. A missing deadline is not proof of open-until-filled. Preserve older examples as archived possibilities. Do not relabel an old listing as newly posted after rediscovering it.

A confirmed match requires an explicit review of mandatory qualifications, full-time status, campus location, and non-classroom duties. K–12 teaching does not automatically satisfy a mandatory higher-education advising requirement. Do not infer a counseling license, staff supervision, a required language, or technical advising systems knowledge. Broadly transferable roles may be labelled **needs review**, not guaranteed matches. Do not publish personal contact details, protected identity information, resumes, private notes, or pay figures.

All 16 schools are searched weekly, including **UMass Dartmouth**, **Bristol Community College** (BCC, not Berkshire), and **Bridgewater State University**. The approximately 30-mile geographic area is not a promise of a 30-mile drive; check the actual campus and commute.

The page requests search engines not to index it, but it is public—not access-controlled. Job content is summarized from linked sources and must be rechecked before applying.

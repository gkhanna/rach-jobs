#!/usr/bin/env python3
"""Validate curated job data and render a no-dependency GitHub Pages site."""
import json, re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
E = lambda v: escape(str(v), quote=True)

def load_validate():
    data = json.loads((ROOT/'data/jobs.json').read_text())
    schools = json.loads((ROOT/'data/schools.json').read_text())
    ids = [s['id'] for s in schools]
    assert len(ids)==len(set(ids))==16, 'Expected 16 distinct schools'
    assert {'umassd','bristol','bridgewater'}.issubset(ids)
    date.fromisoformat(data['updated_on'])
    if data.get('last_full_sweep'): date.fromisoformat(data['last_full_sweep'])
    seen = set()
    for s in schools:
        assert urlparse(s['url']).scheme=='https' and urlparse(s['url']).netloc
    for j in data['jobs']:
        assert j['id'] not in seen, 'Duplicate listing id'
        seen.add(j['id'])
        assert j['school'] in ids
        assert j['status'] in ('open','check','archive')
        assert j['fit'] in ('match','review','pathway')
        assert j['deadline']['kind'] in ('fixed','priority','until-filled','not-listed','unconfirmed','past')
        for k in ('title','location','category','employment','minimums','why','caveat','status_note'):
            assert isinstance(j[k],str) and j[k].strip(), f'Missing {k}: {j["id"]}'
        for key in ('checked_on','first_seen'): date.fromisoformat(j[key])
        assert j['first_seen'] <= j['checked_on'] <= data['updated_on']
        if j['deadline'].get('date'): date.fromisoformat(j['deadline']['date'])
        assert j['sources']
        for s in j['sources']:
            assert urlparse(s['url']).scheme=='https' and urlparse(s['url']).netloc
        if j['status']=='open':
            assert j['fit']=='match', 'Open board is for minimum-qualified matches only'
            assert j.get('full_time_verified') is True
            assert j.get('no_required_classroom') is True
            assert j.get('mandatory_qualifications_reviewed') is True
            assert j.get('employer_open_verified') is True
            assert any(s.get('kind')=='employer' for s in j['sources'])
            assert j['deadline']['kind'] not in ('past','unconfirmed')
            if j['deadline']['kind']=='fixed': assert j['deadline'].get('date')>=data['updated_on']
            assert (date.fromisoformat(data['updated_on'])-date.fromisoformat(j['checked_on'])).days<=10
        text = json.dumps(j).lower()
        assert not re.search(r'\$\s*\d|\b(?:salary|salaries|compensation|pay range)\b',text), 'No pay figures'
    return data, schools

def render(data, schools):
    school_map = {s['id']: s for s in schools}
    jobs = sorted(data['jobs'], key=lambda j: ({'open': 0, 'check': 1, 'archive': 2}[j['status']], j.get('rank', 99), j['school'], j['title']))
    counts = {status: sum(j['status'] == status for j in jobs) for status in ('open', 'check', 'archive')}
    labels = {'open': 'Open · checked', 'check': 'Lead · needs confirmation', 'archive': 'Past example · not an opening'}
    cards = []
    for j in jobs:
        source = j['sources'][0]
        extra = ' · '.join(f'<a href="{E(s["url"])}">{E(s["label"])}</a>' for s in j['sources'][1:])
        action = 'View past posting' if j['status'] == 'archive' else 'View job posting'
        fixed_date = j['deadline'].get('date', '') if j['deadline']['kind'] == 'fixed' else ''
        cards.append(f'''<article class="job" data-status="{E(j['status'])}" data-school="{E(j['school'])}" data-checked="{E(j['checked_on'])}" data-deadline="{E(fixed_date)}">
<div class="school">{E(school_map[j['school']]['name'])} · {E(j['location'])}</div>
<h3>{E(j['title'])}</h3><div class="small">{E(j['category'])} · {E(j['employment'])}</div>
<div class="tags"><span class="tag {E(j['status'])} status-tag">{labels[j['status']]}</span></div>
<dl><dt>Why consider it</dt><dd>{E(j['why'])}</dd><dt>Education &amp; experience requirements</dt><dd>{E(j['minimums'])}</dd><dt>Hiring status</dt><dd>{E(j['status_note'])}</dd><dt>Application deadline</dt><dd>{E(j['deadline']['text'])}</dd></dl>
<p class="note">{E(j['caveat'])}</p>
<div class="actions"><a class="button" href="{E(source['url'])}">{action} ↗</a><a class="small" href="{E(school_map[j['school']]['url'])}">College careers ↗</a></div>
<div class="meta">Checked {E(j['checked_on'])} · First found {E(j['first_seen'])}{(' · '+extra) if extra else ''}</div></article>''')
    options = ''.join(f'<option value="{E(s["id"])}">{E(s["name"])}</option>' for s in schools)
    offices = []
    for s in schools:
        coverage = s.get('coverage', 'Included in the weekly review')
        offices.append(f'''<article class="office"><h3>{E(s['name'])}</h3><span class="small">{E(s['location'])} · {E(s['state'])}</span><p>{E(s['watch'])}</p><p><strong>Coverage:</strong> {E(coverage)}</p><a href="{E(s['url'])}">{E(s.get('link_label', 'Official careers page'))} ↗</a></article>''')
    open_note = ('Confirmed openings appear first; still check the employer’s page before applying.' if counts['open'] else 'No fully verified open match is claimed in this starting list. The current leads below are worth checking, but their specific uncertainties are stated on each card.')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="description" content="A focused higher-education job guide near Providence: student support, advising and community-building, with requirements, deadlines and weekly checks."><meta name="color-scheme" content="light"><title>Rach Jobs · Your next chapter</title><link rel="stylesheet" href="styles.css"><script src="app.js" defer></script></head>
<body><a class="skip" href="#main">Skip to opportunities</a><header><nav class="wrap" aria-label="Main navigation"><a class="brand" href="#"><b>r.</b> rach jobs</a><div class="navlinks"><a href="#main">Start here</a><a href="#schools">The schools</a><a href="#about">How it works</a></div></nav></header>
<main class="wrap"><div class="hero"><div><span class="eyebrow">Higher education · Providence &amp; nearby</span><h1>A new direction.<br><em>The same purpose.</em></h1><p class="intro">Help students find their footing. A focused guide to advising, student success, college access, and campus community-building—without moving into another classroom.</p><div class="pillrow"><span class="pill">Full-time staff work</span><span class="pill">Education experience that transfers</span><span class="pill">About 30 miles from Providence</span></div></div>
<aside class="brief" aria-label="Search profile"><span class="eyebrow">The starting point</span><h2>Build on your experience.</h2><ul><li>A master’s in Public Policy</li><li>Three years in K–12 education, including urban ESL teaching</li><li>Community volunteering and student support</li></ul><p>Prioritize roles that accept education, mentoring, or community experience. Skip jobs that insist on qualifications or specialist experience not established here.</p><div class="stats"><div><strong>{counts['check']}</strong><span>leads to check</span></div><div><strong id="open-count">{counts['open']}</strong><span>verified open matches</span></div><div><strong>16</strong><span>schools reviewed</span></div></div></aside></div>
<div class="update"><span class="dot" aria-hidden="true"></span><div><p><strong>Starting list rebuilt {E(data.get('rebuilt_on', data['updated_on']))}.</strong> {E(data['coverage_note'])}</p><p class="small">{E(data['schedule_label'])} · Last 16-school review: {E(data.get('last_full_sweep') or 'Pending')}</p></div></div>
<section id="main" aria-labelledby="jobs-title"><div class="sectionhead"><div><span class="eyebrow">A short list with a reason for every entry</span><h2 id="jobs-title">Postings &amp; possibilities</h2><p>Current leads come first. Past examples are clearly marked and show useful roles to watch.</p></div><a class="small" href="#schools">See all 16 schools ↓</a></div><p class="legend">{E(open_note)}</p>
<div class="controls" id="controls" hidden><label for="search">Search roles or programs<input id="search" type="search" placeholder="Try coaching, access, intercultural…"></label><label for="status">Show<select id="status"><option value="all">All possibilities</option><option value="current">Current leads &amp; openings</option><option value="open">Verified open matches</option><option value="check">Needs confirmation</option><option value="archive">Past examples</option></select></label><label for="school">School<select id="school"><option value="">All 16 schools</option>{options}</select></label></div>
<p class="count" id="result-count" role="status" aria-live="polite">{len(jobs)} listings shown</p><div class="empty" id="empty" hidden><strong>No listings in this view.</strong><p>Try another filter or visit the school links below. No verified match is not the same as no vacancies.</p></div><div class="grid">{''.join(cards)}</div><noscript><p>All postings are visible. Search and filters require JavaScript.</p></noscript><p class="legend"><strong>Open:</strong> employer status, full-time work and mandatory requirements reviewed. <strong>Lead:</strong> a plausible opportunity with a stated question to resolve. <strong>Past:</strong> a historical example, not an active application opportunity.</p></section>
<section id="schools" aria-labelledby="schools-title"><div class="sectionhead"><div><span class="eyebrow">The weekly watchlist</span><h2 id="schools-title">16 schools. A wider net.</h2><p>Including UMass Dartmouth, Bristol Community College, and Bridgewater State University.</p></div></div><div class="offices">{''.join(offices)}</div><p class="small">Distances are geographic, not driving distances. Check the actual campus and commute—especially Dartmouth, Bridgewater, Newport and Kingston. Bristol CC means Bristol, not Berkshire.</p></section>
<section class="method" id="about" aria-labelledby="criteria-title"><h2 id="criteria-title">Useful possibilities, not wishful matches.</h2><div><h3>What belongs here</h3><ul><li>Full-time higher-education staff roles in advising, coaching, student success, access programs or cultural / identity-center support.</li><li>Education and experience requirements compatible with this background; no degree beyond a master’s.</li><li>No required classroom teaching, clinical license, or unestablished mandatory college-specific or professional supervisory experience.</li></ul><p>Mentoring and staff workshops are not classroom teaching. A potential role with an unresolved requirement stays a clearly labeled lead, never a confirmed match.</p></div><div><h3>What gets checked each Saturday</h3><p>Official careers pages and employer feeds are reviewed first, with job boards used for additional discovery. Each suitable lead is checked for duties, minimum requirements, full-time status and the application deadline.</p><p>A priority-review date is not a closing date. A feed’s timestamp is not a new posting date. An unreadable page does not mean a job has closed. Updates keep these distinctions visible.</p><p>This guide is a starting point, not an eligibility guarantee or application service. Use the employer’s posting as the final authority.</p></div></section>
</main><footer><div class="wrap"><span>Made for Rach · A thoughtful next step.</span><span><a href="https://github.com/gkhanna/rach-jobs">GitHub project ↗</a> · Public page · No tracking</span></div></footer></body></html>'''

if __name__=='__main__':
    data, schools=load_validate()
    out=render(data,schools)
    (ROOT/'index.html').write_text(out)
    print(f'Validated {len(data["jobs"])} listings, {len(schools)} schools; wrote index.html')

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

def render(data,schools):
    sm={s['id']:s for s in schools}
    jobs=sorted(data['jobs'],key=lambda j:({'open':0,'check':1,'archive':2}[j['status']],j['school'],j['title']))
    chunks=[]
    statuses={'open':'Open · verified','check':'Unconfirmed lead','archive':'Past posting / possibility'}
    fits={'match':'Minimums reviewed','review':'Experience details to check','pathway':'Role family to watch'}
    for j in jobs:
        deadline=j['deadline']
        fixed=deadline.get('date','') if deadline['kind']=='fixed' else ''
        source=j['sources'][0]
        more=' · '.join(f'<a href="{E(s["url"])}">{E(s["label"])}</a>' for s in j['sources'][1:])
        chunks.append(f'''<article class="job" data-status="{E(j['status'])}" data-school="{E(j['school'])}" data-checked="{E(j['checked_on'])}" data-deadline="{E(fixed)}">
<div class="school">{E(sm[j['school']]['name'])} · {E(j['location'])}</div>
<h3>{E(j['title'])}</h3><div class="small">{E(j['category'])} · {E(j['employment'])}</div>
<div class="tags"><span class="tag {E(j['status'])} status-tag">{statuses[j['status']]}</span><span class="tag">{fits[j['fit']]}</span></div>
<dl><dt>Why this belongs on the radar</dt><dd>{E(j['why'])}</dd><dt>Minimum requirements</dt><dd>{E(j['minimums'])}</dd><dt>Status &amp; deadline</dt><dd>{E(j['status_note'])} {E(deadline['text'])}</dd></dl>
<p class="note">{E(j['caveat'])}</p><div class="actions"><a class="button" href="{E(source['url'])}">{'View posting' if j['status']=='open' else 'View source / past posting'} ↗</a><a class="small" href="{E(sm[j['school']]['url'])}">College careers ↗</a></div>
<div class="meta">Checked {E(j['checked_on'])} · Added {E(j['first_seen'])}{(' · '+more) if more else ''}</div></article>''')
    offices=''.join(f'''<article class="office"><h3>{E(s['name'])}</h3><span class="small">{E(s['location'])} · {E(s['state'])}</span><p>{E(s['watch'])}</p><a href="{E(s['url'])}">{E(s.get("link_label", "Official careers page"))} ↗</a></article>''' for s in schools)
    opts=''.join(f'<option value="{E(s["id"])}">{E(s["name"])}</option>' for s in schools)
    open_count=sum(j['status']=='open' for j in jobs)
    sweep=E(data.get('last_full_sweep') or 'First full sweep pending')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="description" content="A curated guide to student-support careers near Providence, with posting links, requirements, deadlines, and a weekly refresh."><meta name="color-scheme" content="light"><title>Rach Jobs · A next chapter in higher ed</title><link rel="stylesheet" href="styles.css"><script src="app.js" defer></script></head>
<body><a class="skip" href="#main">Skip to job listings</a><header><nav class="wrap" aria-label="Main navigation"><a class="brand" href="#"><b>r.</b> rach jobs</a><div class="navlinks"><a href="#main">Possibilities</a><a href="#schools">16 schools</a><a href="#about">The criteria</a></div></nav></header>
<main class="wrap"><div class="hero"><div><span class="eyebrow">Providence &amp; nearby campuses</span><h1>A next chapter.<br><em>Still making a difference.</em></h1><p class="intro">Student success, advising, coaching, and community-building in higher education. A focused list of possibilities, with room for what comes next.</p><div class="pillrow"><span class="pill">Full-time staff roles</span><span class="pill">Outside the classroom</span><span class="pill">About 30 miles from Providence</span></div></div><aside class="brief" aria-label="Search profile"><span class="eyebrow">The search, at a glance</span><h2>Build on what’s already there.</h2><ul><li>A master’s in Public Policy</li><li>Three years of K–12 education and urban ESL experience</li><li>Community volunteering and one-on-one student support</li></ul><p>The focus is on transferable education and community experience—not jobs that require an established college-advising career.</p><div class="stats"><div><strong>16</strong><span>schools on the radar</span></div><div><strong id="open-count">{open_count}</strong><span>confirmed open matches</span></div><div><strong>Weekly</strong><span>Saturday refresh</span></div></div></aside></div>
<div class="update"><span class="dot" aria-hidden="true"></span><div><p><strong>Reviewed {E(data['updated_on'])}.</strong> {E(data['coverage_note'])}</p><p class="small">{E(data['schedule_label'])} · Last complete sweep: {sweep}</p></div></div>
<section id="main" aria-labelledby="jobs-title"><div class="sectionhead"><div><span class="eyebrow">A curated starting point</span><h2 id="jobs-title">Postings &amp; possibilities</h2><p>Past examples show what to watch for. They are not advertised as current vacancies.</p></div><a class="small" href="#schools">Browse every school ↓</a></div>
<div class="controls" id="controls" hidden><label for="search">Search titles, skills or programs<input id="search" type="search" placeholder="Try advising, TRIO, intercultural…"></label><label for="status">Posting status<select id="status"><option value="all">All possibilities</option><option value="open">Confirmed open matches</option><option value="check">Unconfirmed leads</option><option value="archive">Past postings / role families</option></select></label><label for="school">School<select id="school"><option value="">All 16 schools</option>{opts}</select></label></div>
<p class="count" id="result-count" role="status" aria-live="polite">{len(jobs)} listings shown</p><div class="empty" id="empty" hidden><strong>No listings in this view yet.</strong><p>This does not mean the schools have no vacancies. Try “All possibilities” or visit the careers links below. New verified matches will be added during the weekly sweep.</p></div><div class="grid">{''.join(chunks)}</div><noscript><p>All listings are shown. Search and filters are optional and require JavaScript.</p></noscript><p class="legend"><strong>Open:</strong> employer status and minimums checked. <strong>Unconfirmed:</strong> a lead still needs verification. <strong>Past:</strong> an expired, unavailable, or historical example. A blocked website is never treated as proof that hiring has ended.</p></section>
<section id="schools" aria-labelledby="schools-title"><div class="sectionhead"><div><span class="eyebrow">The weekly sweep</span><h2 id="schools-title">All 16 schools. Every week.</h2><p>Including UMass Dartmouth, Bristol Community College, and Bridgewater State University.</p></div></div><div class="offices">{offices}</div><p class="small">The search area is approximately 30 geographic miles, not driving miles. Confirm the actual campus, commute, and on-site requirements; some locations are at the edge of the area. BCC means Bristol, not Berkshire.</p></section>
<section class="method" id="about" aria-labelledby="criteria-title"><h2 id="criteria-title">A useful list, not a long one.</h2><div><h3>What makes the cut</h3><ul><li>Full-time staff work in student success, academic or career advising, coaching, college access, TRIO, or cultural / identity-center support.</li><li>No degree beyond a master’s, and minimum experience compatible with the known background.</li><li>No required classroom teaching, clinical license, or mandatory college-specific or supervisory experience that has not been established.</li></ul><p>Student workshops and mentoring can be part of a staff role; any required course teaching is excluded.</p></div><div><h3>How the page stays current</h3><p>Each weekly review searches the schools’ own careers sites, uses broader job boards to find leads, checks requirements, and adds genuinely new matches. Closed roles stay in the history rather than disappearing.</p><p>Application deadlines, priority-review dates, and “open until filled” are kept distinct. When a deadline isn’t published, the page says so. Unknown requirements are never silently treated as met.</p><p>Use the posting as the final authority before applying. This is a curated search aid—not an eligibility guarantee or an application service.</p></div></section>
</main><footer><div class="wrap"><span>Made for Rach · Focused on the next good fit.</span><span><a href="https://github.com/gkhanna/rach-jobs">View the GitHub project ↗</a> · Public page · No tracking</span></div></footer></body></html>'''

if __name__=='__main__':
    data, schools=load_validate()
    out=render(data,schools)
    (ROOT/'index.html').write_text(out)
    print(f'Validated {len(data["jobs"])} listings, {len(schools)} schools; wrote index.html')

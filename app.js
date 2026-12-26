'use strict';
const cards = [...document.querySelectorAll('.job')];
const search = document.querySelector('#search');
const statusFilter = document.querySelector('#status');
const schoolFilter = document.querySelector('#school');
const today = new Date().toLocaleDateString('en-CA', {timeZone:'America/New_York'});
for (const card of cards) {
  if (card.dataset.status !== 'open') continue;
  const age = (new Date(today+'T12:00:00Z')-new Date(card.dataset.checked+'T12:00:00Z'))/86400000;
  const expired = card.dataset.deadline && card.dataset.deadline < today;
  if (age > 10 || expired) {
    card.dataset.status = 'check';
    const tag = card.querySelector('.status-tag');
    tag.textContent = expired ? 'Deadline passed · recheck' : 'Status needs a fresh check';
    tag.className = 'tag check status-tag';
  }
}
const liveCount = cards.filter(c=>c.dataset.status==='open').length;
document.querySelector('#open-count').textContent = liveCount;
function filter() {
  const q = search.value.trim().toLowerCase();
  let visible = 0;
  for (const card of cards) {
    const s = statusFilter.value;
    const statusMatch = s === 'all' || (s === 'current' ? card.dataset.status !== 'archive' : card.dataset.status === s);
    const match = statusMatch && (!schoolFilter.value || card.dataset.school === schoolFilter.value) && (!q || card.textContent.toLowerCase().includes(q));
    card.hidden = !match;
    if (match) visible++;
  }
  document.querySelector('#result-count').textContent = `${visible} ${visible===1?'listing':'listings'} shown`;
  document.querySelector('#empty').hidden = visible > 0;
}
for (const el of [search,statusFilter,schoolFilter]) el.addEventListener('input',filter);
document.querySelector('#controls').hidden = false;
filter();

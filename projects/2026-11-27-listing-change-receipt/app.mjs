import { listing } from './data.mjs';
import { buildSummary, compareSnapshots, formatValue, impactText } from './diff.mjs';

const changes = compareSnapshots(listing.previous, listing.current);
const summary = buildSummary(listing.previous, listing.current, changes);
const money = value => `${value >= 0 ? '+' : '−'}${formatValue(Math.abs(value), 'money')}`;

document.querySelector('#listing-title').textContent = listing.title;
document.querySelector('#location').textContent = listing.location;
document.querySelector('#saved-at').textContent = new Date(listing.savedAt).toLocaleString('en-CA', { dateStyle: 'medium', timeStyle: 'short' });
document.querySelector('#checked-at').textContent = new Date(listing.checkedAt).toLocaleString('en-CA', { dateStyle: 'medium', timeStyle: 'short' });
document.querySelector('#count').textContent = String(summary.changeCount);
document.querySelector('#material').textContent = String(summary.materialCount);
document.querySelector('#delta').textContent = `${money(summary.totalDelta)} / month`;
document.querySelector('#unchanged').textContent = String(summary.unchangedCount);

const list = document.querySelector('#changes');
for (const change of changes) {
  const article = document.createElement('article');
  article.className = `change ${change.material ? 'material' : 'secondary'}`;
  article.innerHTML = `
    <div class="change-head"><span>${change.group}</span><strong>${change.material ? 'Material change' : 'Detail change'}</strong></div>
    <h3>${change.label}</h3>
    <div class="values">
      <div><span>When saved</span><s>${formatValue(change.before, change.kind)}</s></div>
      <div><span>Current listing</span><b>${formatValue(change.after, change.kind)}</b></div>
    </div>
    <p>${impactText(change)}</p>`;
  list.append(article);
}

document.querySelector('#download').addEventListener('click', () => window.print());

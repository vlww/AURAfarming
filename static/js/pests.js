const PEST_ADVICE = {
  Low: 'Low pest activity. Keep an eye on things during your regular walk-through.',
  Moderate: 'Some pest activity found. Check nearby plants and consider targeted treatment.',
  High: 'High pest activity detected. Inspect the area closely and treat promptly to protect your crop.',
};

setupScanPage({
  prefix: 'pest',
  url: '/api/pests/analyze',
  render(r) {
    const chips = Object.entries(r.species_counts || {})
      .map(([name, count]) => `<span class="species-chip"><b>${escapeHtml(count)}</b>&nbsp; ${escapeHtml(name)}</span>`)
      .join('');
    return `
      <div class="result-grid ${r.image ? '' : 'no-image'}">
        ${r.image ? `<div class="result-image"><img src="${escapeHtml(r.image)}" alt="Photo with detected pests marked"></div>` : ''}
        <div class="card">
          <span class="badge ${escapeHtml(r.risk.toLowerCase())}"><span class="badge-dot"></span>${escapeHtml(r.risk)} risk</span>
          <div style="margin-top:16px;">
            <div class="big-stat">${escapeHtml(r.total)}</div>
            <div class="big-stat-label">pest${r.total !== 1 ? 's' : ''} detected</div>
          </div>
          ${chips ? `<div class="species-list">${chips}</div>` : ''}
          <div class="stat-line" style="margin-top:14px;">
            <span class="stat-label">Leaf coverage in photo</span>
            <span class="stat-value">${escapeHtml(r.leaf_coverage_pct)}%</span>
          </div>
          <div class="stat-line">
            <span class="stat-label">Scanned at</span>
            <span class="stat-value">${escapeHtml(r.time)}</span>
          </div>
          <div class="recommend-box"><span>${PEST_ADVICE[r.risk] || ''}</span></div>
          <a class="card-cta" href="/graph">See what this connects to &rarr;</a>
        </div>
      </div>`;
  },
});

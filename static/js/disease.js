setupScanPage({
  prefix: 'disease',
  url: '/api/disease/analyze',
  render(r) {
    const others = (r.top_predictions || []).slice(1)
      .map((p) => `<span class="species-chip">${escapeHtml(p.label)} &middot; <b>${escapeHtml(p.confidence)}%</b></span>`)
      .join('');
    const healthy = r.severity === 'None';
    return `
      <div class="result-grid ${r.image ? '' : 'no-image'}">
        ${r.image ? `<div class="result-image"><img src="${escapeHtml(r.image)}" alt="Photo with affected areas highlighted"></div>` : ''}
        <div class="card">
          <div class="diagnosis-headline ${healthy ? 'clear' : 'concern'}">${escapeHtml(r.diagnosis)}</div>
          <div class="diagnosis-subline">${healthy ? 'No treatment needed' : escapeHtml(r.severity)} <span class="sep">|</span> ${escapeHtml(r.confidence)}% confident</div>
          <div class="stat-line" style="margin-top:14px;">
            <span class="stat-label">Leaf area affected</span>
            <span class="stat-value">${escapeHtml(r.affected_pct)}%</span>
          </div>
          <div class="stat-line">
            <span class="stat-label">Scanned at</span>
            <span class="stat-value">${escapeHtml(r.time)}</span>
          </div>
          <div class="recommend-box"><span>${escapeHtml(r.recommendation)}</span></div>
          ${others ? `<div style="margin-top:16px;"><div class="stat-label" style="margin-bottom:8px;">Other possibilities</div><div class="species-list">${others}</div></div>` : ''}
          <a class="card-cta" href="/graph">See what this connects to &rarr;</a>
        </div>
      </div>`;
  },
});

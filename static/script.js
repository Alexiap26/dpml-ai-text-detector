const modal = document.getElementById('disclaimer-modal');
const ackBtn = document.getElementById('ack-btn');
const analyzeBtn = document.getElementById('analyze-btn');
const appealBtn = document.getElementById('appeal-btn');
const inputText = document.getElementById('input-text');

ackBtn.addEventListener('click', async () => {
  await fetch('/api/acknowledge', { method: 'POST' });
  modal.classList.add('hidden');
});

function renderRedactions(summary) {
  const el = document.getElementById('redaction-summary');
  if (!summary.length) {
    el.innerHTML = '<span class="no-redactions">No personally identifiable information detected.</span>';
    return;
  }
  el.innerHTML = summary.map(r => `<span class="redaction-tag">${r.type}: ${r.count}</span>`).join('');
}

function renderResults(results) {
  const tbody = document.querySelector('#results-table tbody');
  tbody.innerHTML = '';
  results.forEach(r => {
    const scoreClass = r.score >= 50 ? 'score-ai' : 'score-human';
    const localBadge = r.is_local ? '<span class="local-badge">LOCAL / REAL</span>' : '';
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${r.vendor_label}${localBadge}</td>
      <td>${r.version}</td>
      <td class="score-cell ${scoreClass}">${r.score}%</td>
      <td>${r.label}</td>
    `;
    tbody.appendChild(tr);
  });
}

analyzeBtn.addEventListener('click', async () => {
  const text = inputText.value.trim();
  if (!text) return;

  const resp = await fetch('/api/detect', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  const data = await resp.json();
  if (data.error) {
    alert(data.message || data.error);
    return;
  }

  document.getElementById('privacy-panel').classList.remove('hidden');
  document.getElementById('results-panel').classList.remove('hidden');
  renderRedactions(data.privacy.redaction_summary);
  document.getElementById('scrubbed-text').textContent = data.privacy.scrubbed_text;
  renderResults(data.results);
});

appealBtn.addEventListener('click', async () => {
  const text = inputText.value.trim();
  if (!text) return;

  const resp = await fetch('/api/appeal_report', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  const data = await resp.json();
  if (data.error) {
    alert(data.message || data.error);
    return;
  }

  const panel = document.getElementById('appeal-panel');
  panel.classList.remove('hidden');
  const riskClass = data.high_inconsistency ? 'high-risk' : '';

  document.getElementById('appeal-content').innerHTML = `
    <div class="appeal-stats">
      <div class="stat-box"><div class="label">Mean score</div><div class="value">${data.mean_score}%</div></div>
      <div class="stat-box"><div class="label">Std. deviation</div><div class="value">${data.stddev}</div></div>
      <div class="stat-box"><div class="label">Flagged by</div><div class="value">${data.flagged_by.length}</div></div>
      <div class="stat-box"><div class="label">Cleared by</div><div class="value">${data.cleared_by.length}</div></div>
    </div>
    <div class="verdict-box ${riskClass}">${data.verdict}</div>
    <p class="feature-note">${data.privacy_note}</p>
    <p class="feature-note"><strong>Flagged as AI by:</strong> ${data.flagged_by.join(', ') || 'none'}</p>
    <p class="feature-note"><strong>Cleared as human by:</strong> ${data.cleared_by.join(', ') || 'none'}</p>
  `;
});

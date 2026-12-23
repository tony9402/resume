// Each search node sends only the first k representatives of its distinct keys.
const rows = Array.from(document.querySelectorAll('.gridrow'), row => [...row.querySelectorAll('.key')]);
const controls = document.querySelectorAll('.chooser button');

function chooseK(k) {
  const candidates = [];
  for (const row of rows) {
    row.forEach((item, index) => {
      item.classList.toggle('selected', index < k);
      if (index < k) candidates.push(item.dataset);
    });
  }

  const top = new Map();
  candidates.sort((a, b) => Number(b.score) - Number(a.score));
  for (const {key, score} of candidates) {
    if (!top.has(key)) top.set(key, score);
    if (top.size === k) break;
  }

  const total = rows.reduce((sum, row) => sum + row.length, 0);
  const leaders = Array.from(top, ([key, score]) => key + ' ' + score);
  const english = document.documentElement.lang === 'en';
  document.querySelector('#transmit').textContent = english
    ? `Candidates sent ${total} → ${candidates.length}`
    : `전송 후보 ${total}건 → ${candidates.length}건`;
  document.querySelector('#leaders').textContent = english
    ? `Top ${k} after deduplication · ${leaders.join(', ')}`
    : `중복 제거 후 상위 ${k}건 · ${leaders.join(', ')}`;
  document.querySelector('#print-k').textContent = 'K = ' + k;
  controls.forEach(button => button.setAttribute('aria-pressed', Number(button.value) === k));
}

controls.forEach(button => button.addEventListener('click', () => chooseK(Number(button.value))));

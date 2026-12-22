const main = document.querySelector('main');
const rows = [...main.querySelectorAll('a')];
const tracker = main.querySelector('.tracker');
let current = null;

function positionTracker() {
  if (!current) return;
  tracker.style.transform = `translateY(${current.offsetTop}px)`;
  tracker.style.height = `${current.offsetHeight}px`;
}

function highlight(row) {
  if (current === row) return;
  current?.classList.remove('active');
  if (row && !current) tracker.style.transition = 'none';
  current = row;
  if (!row) {
    tracker.style.opacity = 0;
    return;
  }
  row.classList.add('active');
  positionTracker();
  // Start the first highlight at the selected row, then glide between rows.
  tracker.getBoundingClientRect();
  tracker.style.transition = '';
  tracker.style.opacity = 1;
}

for (const row of rows) {
  const wipe = document.createElement('span');
  wipe.className = 'wipe';
  wipe.setAttribute('aria-hidden', 'true');
  wipe.textContent = row.textContent;
  row.append(wipe);
  row.insertAdjacentHTML('beforeend', `
    <span class="arrow" aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
        <path d="M5 19 19 5M5 5h14v14"/>
      </svg>
    </span>`);
  row.addEventListener('pointerenter', () => highlight(row));
  row.addEventListener('focus', () => highlight(row));
  row.addEventListener('blur', event => {
    if (row === current) highlight(rows.includes(event.relatedTarget) ? event.relatedTarget : null);
  });
  row.addEventListener('pointerleave', event => {
    if (event.pointerType === 'touch') highlight(null);
  });
}

function restoreKeyboardFocus() {
  highlight(main.querySelector('a:focus-visible'));
}

main.addEventListener('pointerleave', restoreKeyboardFocus);
main.addEventListener('pointerover', event => {
  if (!event.target.closest('a')) restoreKeyboardFocus();
});

// Measure the whole stack so the diagonal continues across the section gap
// and stays aligned when a long school name wraps onto another line.
function alignSlash() {
  const bounds = rows.map(row => row.getBoundingClientRect());
  const start = bounds[0].top;
  const height = bounds[bounds.length - 1].bottom - start;
  rows.forEach((row, i) => {
    for (const edge of ['top', 'bottom']) {
      const fraction = (bounds[i][edge] - start) / height;
      row.style.setProperty('--' + edge, `calc(var(--slope) * ${fraction})`);
    }
  });
  positionTracker();
}

alignSlash();
new ResizeObserver(alignSlash).observe(main);

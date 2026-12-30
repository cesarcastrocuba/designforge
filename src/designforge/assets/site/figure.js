/* Drawings with their source (DF-DEC-017): a figure's tabs (drawing, source), the
   Copy button, full screen (Escape closes it, and shows the drawing beside its source), the
   gallery viewer, which opens a gallery card or a table's thumbnail large with its source and steps
   through the page's cards and thumbnails,
   and the filter chips of the Project pages. */
(() => {
  'use strict';
  const copy = (button, value) => {
    if (!navigator.clipboard) return;
    const label = button.textContent;
    navigator.clipboard.writeText(value).then(() => {
      button.textContent = 'Copied';
      setTimeout(() => { button.textContent = label; }, 1400);
    }).catch(() => {});
  };

  document.addEventListener('click', (event) => {
    const tab = event.target.closest('[data-site-view]');
    if (tab) {
      const figure = tab.closest('.site-figure');
      figure.querySelectorAll('[data-site-view]').forEach((b) => b.setAttribute('aria-selected', String(b === tab)));
      figure.dataset.view = tab.dataset.siteView;
      return;
    }
    const full = event.target.closest('[data-site-full]');
    if (full) {
      const figure = full.closest('.site-figure');
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      else if (figure.requestFullscreen) figure.requestFullscreen().catch(() => {});
      return;
    }
    const button = event.target.closest('[data-site-copy]');
    if (button) {
      const code = button.closest('.site-figure, .site-viewer-dialog').querySelector('.site-figure-code code');
      if (code) copy(button, code.textContent);
    }
  });
  /* Filter chips (the Project pages' decisions): a chip shows the rows of its scope that carry its
     value; the chip with an empty value shows them all. */
  document.addEventListener('click', (event) => {
    const chip = event.target.closest('[data-site-filter]');
    const scope = chip && chip.closest('[data-site-filter-scope]');
    if (!scope) return;
    const value = chip.dataset.siteFilter;
    scope.querySelectorAll('[data-site-filter]').forEach((b) => b.setAttribute('aria-pressed', String(b === chip)));
    scope.querySelectorAll('[data-filter-value]').forEach((row) => { row.hidden = Boolean(value) && row.dataset.filterValue !== value; });
  });
  document.addEventListener('fullscreenchange', () => {
    document.querySelectorAll('[data-site-full]').forEach((b) => {
      const on = document.fullscreenElement === b.closest('.site-figure');
      b.setAttribute('aria-label', on ? 'Exit full screen' : 'Full screen');
      b.title = b.getAttribute('aria-label');
    });
  });

  /* The gallery viewer: one dialog per page, filled from the card that opens it. */
  const cards = Array.from(document.querySelectorAll('.site-gallery-card, .site-viewer-thumb'));
  if (!cards.length) return;
  const dialog = document.createElement('dialog');
  dialog.className = 'site-viewer-dialog';
  dialog.setAttribute('aria-label', 'Drawing and its source');
  dialog.innerHTML = '<div class="site-viewer-bar"><button type="button" data-step="-1" aria-label="Previous">\u2190</button>'
    + '<b class="site-viewer-title"></b><button type="button" data-step="1" aria-label="Next">\u2192</button>'
    + '<button type="button" data-site-copy>Copy</button><a class="site-viewer-page" href="#">Open its page</a>'
    + '<button type="button" data-close aria-label="Close">\u2715</button></div>'
    + '<div class="site-viewer-pane"><div class="site-viewer-drawing"></div><pre class="site-figure-code"><code></code></pre></div>';
  document.body.appendChild(dialog);
  let current = 0;
  const show = (index) => {
    current = (index + cards.length) % cards.length;
    const card = cards[current];
    dialog.querySelector('.site-viewer-title').textContent = card.dataset.title || '';
    const drawing = card.querySelector('img, svg');
    const pane = dialog.querySelector('.site-viewer-drawing');
    pane.replaceChildren(drawing ? drawing.cloneNode(true) : '');
    pane.classList.toggle('site-diagram', card.classList.contains('site-diagram'));
    const source = card.querySelector('template');
    dialog.querySelector('code').textContent = source ? source.content.textContent : '';
    dialog.querySelector('.site-viewer-page').href = card.dataset.href || card.getAttribute('href') || '#';
  };
  cards.forEach((card, index) => card.addEventListener('click', (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || !dialog.showModal) return;
    event.preventDefault();
    show(index);
    dialog.showModal();
  }));
  dialog.addEventListener('click', (event) => {
    const step = event.target.closest('[data-step]');
    if (step) show(current + Number(step.dataset.step));
    if (event.target.closest('[data-close]') || event.target === dialog) dialog.close();
  });
  dialog.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowRight') show(current + 1);
    if (event.key === 'ArrowLeft') show(current - 1);
  });
})();

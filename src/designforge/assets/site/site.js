/* DesignForge site behaviour (DF-DEC-005) for pages drawn by CoreForge's docs-site generator: the
   theme toggle, the phone menu, a Copy button on each code block and the reading progress bar.
   The search dialog is search-palette.js, the same script the Quarto sites run. The page's head
   sets html.js and the stored theme before the first paint, so nothing flashes. */
(() => {
  'use strict';
  const root = document.documentElement;
  const KEY = 'site-theme';
  const ICONS = { clipboard: '{{icon-clipboard}}', check2: '{{icon-check2}}' };
  const icon = (name) => ICONS[name] || '';

  /* Theme: light or dark, stored per site; without a stored choice the system preference holds. */
  const dark = () => root.dataset.theme === 'dark'
    || (!root.dataset.theme && window.matchMedia('(prefers-color-scheme: dark)').matches);
  const buttons = document.querySelectorAll('[data-site-theme]');
  const label = () => buttons.forEach((button) => button.setAttribute('aria-pressed', String(dark())));
  /* theme-transition.js wraps this in the circle reveal the Quarto sites use; alone, it is instant. */
  window.siteToggleTheme = () => {
    const next = dark() ? 'light' : 'dark';
    root.dataset.theme = next;
    label();
    try { localStorage.setItem(KEY, next); } catch (error) { /* private mode: not stored */ }
  };
  label();
  buttons.forEach((button) => button.addEventListener('click', () => window.siteToggleTheme()));

  /* Phone menu: the toggle shows and hides the navigation; Escape closes it. */
  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.site-menu-toggle');
  if (header && toggle) {
    const set = (open) => {
      if (open) header.setAttribute('data-open', ''); else header.removeAttribute('data-open');
      toggle.setAttribute('aria-expanded', String(open));
    };
    toggle.addEventListener('click', () => set(!header.hasAttribute('data-open')));
    /* A tap outside the open drawer (on its backdrop) closes it. */
    document.addEventListener('click', (event) => {
      if (header.hasAttribute('data-open') && !event.target.closest('#site-nav, .site-menu-toggle')) set(false);
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && header.hasAttribute('data-open')) { set(false); toggle.focus(); }
    });
  }

  /* Copy: one button per code block. */
  const copyLabel = (text) => icon('clipboard') + '<span>' + text + '</span>';
  document.querySelectorAll('.site-main pre').forEach((pre) => {
    if (pre.querySelector('.site-copy')) return;
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'site-copy';
    button.innerHTML = copyLabel('Copy');
    button.setAttribute('aria-label', 'Copy code');
    button.addEventListener('click', async () => {
      const code = pre.querySelector('code') || pre;
      try {
        await navigator.clipboard.writeText(code.innerText.replace(/\n$/, ''));
        button.innerHTML = icon('check2') + '<span>Copied</span>';
      } catch (error) {
        button.innerHTML = copyLabel('Select and copy');
      }
      setTimeout(() => { button.innerHTML = copyLabel('Copy'); }, 1600);
    });
    pre.append(button);
  });

})();

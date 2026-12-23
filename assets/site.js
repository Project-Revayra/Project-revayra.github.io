const menu = document.querySelector('.menu');
const nav = document.querySelector('.nav');
if (menu && nav) {
  const setOpen = (open) => {
    nav.classList.toggle('open', open);
    menu.setAttribute('aria-expanded', String(open));
  };
  menu.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) setOpen(false);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && nav.classList.contains('open')) {
      setOpen(false);
      menu.focus();
    }
  });
  document.addEventListener('click', (event) => {
    if (nav.classList.contains('open') && !event.target.closest('.site-header')) setOpen(false);
  });
}

const query = document.querySelector('#device-search');
const filter = document.querySelector('#device-filter');
if (query && filter) {
  const rows = [...document.querySelectorAll('[data-device]')];
  const empty = document.querySelector('#no-results');
  const count = document.querySelector('#result-count');
  function update() {
    let shown = 0;
    const term = query.value.trim().toLowerCase();
    rows.forEach((row) => {
      const show = row.textContent.toLowerCase().includes(term) && (filter.value === 'all' || row.dataset.device === filter.value);
      row.hidden = !show;
      if (show) shown++;
    });
    empty.hidden = shown !== 0;
    count.textContent = `${shown} device${shown === 1 ? '' : 's'} shown`;
  }
  query.addEventListener('input', update);
  filter.addEventListener('change', update);
  update();
}

const form = document.querySelector('#proposal');
if (form) {
  const result = document.querySelector('#form-result');
  function draft() {
    const data = new FormData(form);
    return `Hello Project Revayra,\n\nGitHub: ${data.get('github') || '(not provided)'}\nDevice: ${data.get('device') || '(not provided)'}\nContribution: ${data.get('contribution') || '(not provided)'}\n\n${data.get('details') || ''}\n\nThank you.`;
  }
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    location.href = 'mailto:dehhh750@gmail.com?subject=' + encodeURIComponent('Revayra contribution proposal') + '&body=' + encodeURIComponent(draft());
    result.textContent = 'Your email application should open. Review and send the message there.';
  });
  const copyButton = document.querySelector('#copy-proposal');
  if (copyButton) {
    copyButton.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(draft());
        result.textContent = 'Proposal copied.';
      } catch {
        result.textContent = 'Clipboard unavailable. Select and copy the draft below.';
        const area = document.createElement('textarea');
        area.value = draft();
        area.readOnly = true;
        result.append(area);
        area.select();
      }
    });
  }
}

document.querySelectorAll('[data-hw-tabs]').forEach((container) => {
  const tabs = [...container.querySelectorAll('[data-hw-tab]')];
  const panels = [...container.querySelectorAll('[data-hw-panel]')];
  if (!tabs.length || !panels.length) return;
  const select = (category, focus) => {
    tabs.forEach((tab) => {
      const active = tab.dataset.hwTab === category;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      if (active && focus) tab.focus();
    });
    panels.forEach((panel) => {
      panel.hidden = panel.dataset.hwPanel !== category;
    });
  };
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => select(tab.dataset.hwTab, false));
    tab.addEventListener('keydown', (event) => {
      let next = null;
      if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
      else if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = tabs.length - 1;
      if (next === null) return;
      event.preventDefault();
      select(tabs[next].dataset.hwTab, true);
    });
  });
  select(tabs[0].dataset.hwTab, false);
});

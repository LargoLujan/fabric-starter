// The five steps one by one, what each answer changes in them, copy buttons, and table labels for narrow screens.
{
  const { copy, copied } = document.body.dataset, lang = document.documentElement.lang;
  for (const c of document.querySelectorAll('.stack td')) c.dataset.l = c.closest('table').rows[0].cells[c.cellIndex].textContent;
  for (const pre of document.querySelectorAll('pre')) {
    const box = document.createElement('div'), b = document.createElement('button');
    box.className = 'code'; b.type = 'button'; b.textContent = copy;
    pre.before(box); box.append(pre, b); pre.tabIndex = 0;
    b.onclick = async () => { await navigator.clipboard.writeText(pre.innerText.trimEnd()); b.textContent = copied; setTimeout(() => b.textContent = copy, 1600); };
  }

  const form = document.querySelector('#wizard'), steps = [...form.querySelectorAll('.step')], missing = form.querySelector('.missing'), key = 'fabric-starter';
  const fits = (when, said) => when.any ? when.any.some(one => fits(one, said)) : Object.entries(when).every(([name, values]) => values.includes(said[name]));
  // A name goes between double quotes in the command: without the signs that would end them, or that a terminal reads
  const clean = text => text.replace(/["'`$\\<>|\r\n]/g, '').trim();
  const draw = () => {
    const said = Object.fromEntries(new FormData(form)), have = new FormData(form).getAll('have');
    const project = clean(said.project), workspace = clean(said.workspace), tenant = /[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}/i.exec(said.tenant)?.[0];
    const { have: _, tenant: __, ...needs } = { ...said, project: project ? 'yes' : 'no', workspace: workspace ? 'yes' : 'no' };
    for (const one of form.querySelectorAll('[data-when]')) one.hidden = !fits(JSON.parse(one.dataset.when), needs);
    for (const one of form.querySelectorAll('[data-need]')) one.hidden = one.dataset.need.split(' ').every(name => have.includes(name));
    for (const one of form.querySelectorAll('[data-have]')) one.hidden = !have.includes(one.dataset.have);
    for (const part of form.querySelectorAll('.map>div')) part.hidden = !part.querySelector('li:not([hidden])');
    const left = [...form.querySelectorAll('[name=have]:not(:checked)')].map(one => one.nextElementSibling.firstElementChild.textContent);
    missing.textContent = left.length ? `${missing.dataset.missing}: ${left.join(' · ')}.` : missing.dataset.nothing;
    form.querySelector('#login').textContent = 'fab auth login' + (tenant ? ` --tenant ${tenant}` : '');
    const { project: p, workspace: w, from, ...four } = needs;
    form.querySelector('#command').textContent = ['/fabric-starter:new-project', `lang=${lang}`, project && `project="${project}"`, workspace && `workspace="${workspace}"`, `from=${from}`, ...Object.entries(four).map(one => one.join('='))].filter(Boolean).join(' ');
    try { sessionStorage.setItem(key, JSON.stringify([...new FormData(form)])); } catch { }
  };
  // The answers stay in this tab until it is closed, also when they change the language
  try {
    const kept = JSON.parse(sessionStorage.getItem(key));
    if (kept) for (const input of form.elements) if (input.name) { if (input.type === 'text') input.value = kept.find(([name]) => name === input.name)?.[1] ?? ''; else input.checked = kept.some(([name, value]) => name === input.name && value === input.value); }
  } catch { }
  form.oninput = draw; draw();

  const nav = document.querySelector('nav'), links = [...nav.querySelectorAll('a')], line = document.querySelector('.progress span'), more = document.querySelector('#more'), old = { route: 'step-4' };
  const languages = [...document.querySelectorAll('.lang a:not([aria-current])')];
  let now = 1;
  const mark = () => {
    const n = more.getBoundingClientRect().top < innerHeight * .35 ? links.length - 1 : now - 1;
    if (links[n].hasAttribute('aria-current')) return;
    for (const a of links) a.removeAttribute('aria-current');
    links[n].setAttribute('aria-current', 'true'); nav.scrollLeft = links[n].offsetLeft - nav.offsetLeft - 40;
  };
  const show = (n, move) => {
    now = n; steps.forEach((one, i) => one.hidden = i !== n - 1);
    line.style.transform = `scaleX(${n / steps.length})`;
    for (const a of languages) a.hash = `step-${n}`;
    if (move) { steps[n - 1].scrollIntoView({ behavior: 'instant' }); steps[n - 1].querySelector('h2').focus({ preventScroll: true }); }
    mark();
  };
  const go = () => {
    const id = decodeURIComponent(location.hash.slice(1)), target = document.getElementById(old[id] ?? id);
    if (steps.includes(target)) return show(steps.indexOf(target) + 1, true);
    if (target?.tagName === 'DETAILS') { target.open = true; target.scrollIntoView({ behavior: 'instant' }); }
  };
  form.onsubmit = event => { event.preventDefault(); if (now < steps.length) location.hash = `step-${now + 1}`; };
  show(1); go();
  addEventListener('hashchange', go); addEventListener('scroll', mark, { passive: true });
}

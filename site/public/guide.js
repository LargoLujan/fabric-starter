// Copy buttons, table labels for narrow screens, the step where the reader is and, in the cover, the five steps of part 1 one by one, with what each answer changes in them.
{
  const { copy, copied } = document.body.dataset, lang = document.documentElement.lang;
  for (const c of document.querySelectorAll('.stack:not(.two) td')) c.dataset.l = c.closest('table').rows[0].cells[c.cellIndex].textContent.replace(/[^…?]$/, '$&:');
  for (const pre of document.querySelectorAll('pre:not(.to-out)')) {
    const box = document.createElement('div'), b = document.createElement('button');
    box.className = 'code'; b.type = 'button'; b.textContent = copy;
    pre.before(box); box.append(pre, b); pre.tabIndex = 0;
    b.onclick = async () => { await navigator.clipboard.writeText(pre.innerText.trimEnd()); b.textContent = copied; setTimeout(() => b.textContent = copy, 1600); };
  }
  const nav = document.querySelector('.bar nav'), tabs = [...nav.querySelectorAll('a')], line = document.querySelector('.progress span');
  const centre = () => { const tab = nav.querySelector('[aria-current]'); if (tab) nav.scrollLeft = tab.offsetLeft - nav.offsetLeft - 40; };
  centre();

  // The page of a part: the step that is being read, in the list and, on a phone, in a line at the top
  const list = document.querySelector('.list'), stages = [...document.querySelectorAll('.stage')];
  if (list) {
    const links = [...list.querySelectorAll('a')], now = document.createElement('a');
    now.className = 'now'; now.href = '#list'; list.after(now);
    let last;
    const mark = () => {
      const n = stages.findLastIndex(one => one.getBoundingClientRect().top < innerHeight * .4);
      if (n === last) return;
      last = n; if (n >= 0) list.scrollTop = links[n].offsetTop - list.offsetTop - list.clientHeight / 2;
      line.style.transform = `scaleX(${(n + 1) / stages.length})`; now.hidden = n < 0;
      links.forEach((a, i) => i === n ? a.setAttribute('aria-current', 'step') : a.removeAttribute('aria-current'));
      if (n >= 0) now.textContent = [stages[n].querySelector('.count')?.textContent, stages[n].querySelector('h2').textContent].filter(Boolean).join(' · ');
    };
    addEventListener('scroll', mark, { passive: true }); mark();
  }

  // The answers to one question: the one of the address opens, and the one that they chose in part 1
  const picks = [...document.querySelectorAll('.pick')];
  if (picks.length) {
    let from; try { from = JSON.parse(sessionStorage.getItem('fabric-starter'))?.find(([name]) => name === 'from')?.[1]; } catch { }
    const yours = picks.find(one => one.dataset.from === from), open = () => {
      const one = picks.find(one => one.id === decodeURIComponent(location.hash.slice(1)));
      if (one) { one.open = true; one.scrollIntoView({ behavior: 'instant' }); }
    };
    if (yours) { yours.classList.add('yours'); yours.querySelector('summary').dataset.yours = yours.dataset.yours; yours.open = true; }
    open(); addEventListener('hashchange', open);
  }

  // On a phone, the guide can only be read: the address, for the computer
  const send = document.querySelector('.phone button');
  if (send && navigator.share) { send.hidden = false; send.onclick = () => navigator.share({ title: document.title, url: location.origin + location.pathname }).catch(() => { }); }

  const form = document.querySelector('#wizard');
  if (form) {
    const steps = [...form.querySelectorAll('.step')], five = [...document.querySelectorAll('.five a')], missing = form.querySelector('.missing'), key = 'fabric-starter';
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
    let kept;
    try {
      kept = JSON.parse(sessionStorage.getItem(key));
      if (kept) for (const input of form.elements) if (input.name) { if (input.type === 'text') input.value = kept.find(([name]) => name === input.name)?.[1] ?? ''; else input.checked = kept.some(([name, value]) => name === input.name && value === input.value); }
    } catch { }
    // The example comes with its answers. With their own data, the four questions go back to the beginning, if nobody has touched them
    const coffee = form.querySelector('[data-coffee]'), said = coffee.parentElement.lastElementChild, { project: _, from: __, ...four } = JSON.parse(coffee.dataset.coffee);
    const answer = example => {
      if (example) for (const [name, value] of Object.entries(four)) form.elements[name].value = value;
      else if (Object.entries(four).every(([name, value]) => form.elements[name].value === value)) for (const name in four) for (const one of form.elements[name]) one.checked = one.defaultChecked;
    };
    if (!kept) answer(form.elements.from.value === 'example');
    form.oninput = event => { if (event.target.name === 'from') answer(event.target.value === 'example'); draw(); };
    draw();
    // And everything else that the example needs, in one click
    coffee.parentElement.hidden = false;
    coffee.onclick = () => {
      for (const [name, value] of Object.entries(JSON.parse(coffee.dataset.coffee))) form.elements[name].value = value;
      draw(); said.hidden = false;
    };

    const part = document.querySelector('.part-1'), old = { route: 'step-4' }, languages = [...document.querySelectorAll('.lang a:not([aria-current])')];
    let now = 1;
    const mark = () => {
      const n = part.getBoundingClientRect().top < innerHeight * .4 ? 1 : 0;
      if (tabs[n].hasAttribute('aria-current')) return;
      for (const a of tabs) a.removeAttribute('aria-current');
      tabs[n].setAttribute('aria-current', 'true'); centre();
    };
    const show = (n, move) => {
      now = n; steps.forEach((one, i) => one.hidden = i !== n - 1);
      five.forEach((a, i) => i === n - 1 ? a.setAttribute('aria-current', 'step') : a.removeAttribute('aria-current'));
      line.style.transform = `scaleX(${n / steps.length})`;
      for (const a of languages) a.hash = `step-${n}`;
      if (move) { (n === 1 ? part : part.querySelector('.five')).scrollIntoView({ behavior: 'instant' }); steps[n - 1].querySelector('.name').focus({ preventScroll: true }); }
      mark();
    };
    const moved = JSON.parse(document.querySelector('main').dataset.moved);
    const go = () => {
      const id = decodeURIComponent(location.hash.slice(1));
      if (moved[id]) return location.replace(moved[id]);  // it was here before, and now it has its own page
      const target = document.getElementById(old[id] ?? id);
      if (steps.includes(target)) show(steps.indexOf(target) + 1, true);
    };
    // From one step to another here, and not with the jump of the browser, which leaves the five steps out of sight
    const to = hash => { history.pushState(null, '', hash); go(); };
    form.onsubmit = event => { event.preventDefault(); if (now < steps.length) to(`#step-${now + 1}`); };
    addEventListener('click', event => { const a = event.target.closest('a[href^="#step-"]'); if (a && !(event.ctrlKey || event.metaKey || event.shiftKey)) { event.preventDefault(); to(a.hash); } });
    show(1); go();
    addEventListener('hashchange', go); addEventListener('scroll', mark, { passive: true });
  }
}

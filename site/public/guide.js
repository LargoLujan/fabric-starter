// Copy buttons, table labels for narrow screens, the step where the reader is and, in the cover, the five steps of part 1 one by one, with what each answer changes in them.
{
  const { copy, copied } = document.body.dataset, lang = document.documentElement.lang;
  const place = () => { try { return decodeURIComponent(location.hash.slice(1)); } catch { return ''; } };  // the part of the page that the address names
  for (const c of document.querySelectorAll('.stack:not(.two) td')) c.dataset.l = c.closest('table').rows[0].cells[c.cellIndex].textContent.replace(/[^…?]$/, '$&:');
  for (const pre of document.querySelectorAll('pre:not(.to-out)')) {
    const box = document.createElement('div'), b = document.createElement('button');
    box.className = 'code'; b.type = 'button'; b.textContent = copy;
    pre.before(box); box.append(pre, b); pre.tabIndex = 0;
    b.onclick = async () => {
      try { await navigator.clipboard.writeText(pre.innerText.trimEnd()); b.textContent = copied; }
      catch { getSelection().selectAllChildren(pre); b.textContent = 'Ctrl + C'; }  // the browser does not let the page copy: it is selected, and they copy it
      setTimeout(() => b.textContent = copy, 1600);
    };
  }
  const line = document.querySelector('.progress span'), navs = [...document.querySelectorAll('.stages')], home = document.querySelector('.apart');

  // The list of the stages opens by itself. It closes with Escape and when they choose one. On a wide window it is over the page, and it closes too when they go on
  const lists = navs.map(one => one.querySelector('.all')), away = () => { for (const one of lists) one.open = false; };
  const over = () => getComputedStyle(lists[0].lastElementChild).position === 'absolute';  // on a narrow one it is part of the page, which would jump
  for (const one of lists) {
    one.onkeydown = event => { if (event.key === 'Escape' && one.open) { away(); one.firstElementChild.focus(); } };
    one.addEventListener('focusout', event => { if (event.relatedTarget && !one.contains(event.relatedTarget) && over()) away(); });
  }
  addEventListener('click', event => { if (event.target.closest('.blocks a') || !event.target.closest('.all') && over()) away(); });
  addEventListener('hashchange', away);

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
      const one = picks.find(one => one.id === place());
      if (one) { one.open = true; one.scrollIntoView({ behavior: 'instant' }); }
    };
    if (yours) { yours.classList.add('yours'); yours.querySelector('summary').dataset.yours = yours.dataset.yours; yours.open = true; }
    open(); addEventListener('hashchange', open);
  }

  // On a phone, the guide can only be read: the address, for the computer
  const send = document.querySelector('.phone button');
  if (send && navigator.share) { send.hidden = false; send.onclick = () => navigator.share({ title: document.title, url: location.origin + location.pathname }).catch(() => { }); }

  // The minute of a video opens over the page, so that its step stays in sight. Nothing is asked to YouTube before that click, and with Ctrl the link opens there
  let screen, link;
  const shut = () => { screen.remove(); link.focus({ preventScroll: true }); };
  addEventListener('click', event => {
    const a = event.target.closest('.film a');
    if (!a || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault(); screen?.remove(); link = a;  // a new frame each time: with the same one, the button Back would go through its minutes
    const [head, name, b, frame] = ['p', 'b', 'button', 'iframe'].map(one => document.createElement(one)), { pathname, searchParams } = new URL(a.href);
    screen = document.createElement('section'); screen.className = 'screen'; screen.tabIndex = -1;
    name.textContent = frame.title = a.textContent; screen.setAttribute('aria-label', a.textContent);
    b.type = 'button'; b.textContent = document.body.dataset.close; b.onclick = shut; screen.onkeydown = event => { if (event.key === 'Escape') shut(); };
    frame.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture';
    frame.src = `https://www.youtube-nocookie.com/embed${pathname}?${new URLSearchParams({ start: searchParams.get('t'), autoplay: 1, playsinline: 1, rel: 0, cc_load_policy: 1, cc_lang_pref: lang, hl: lang })}`;
    head.append(name, b); screen.append(head, frame); document.body.append(screen); screen.focus({ preventScroll: true });
  });

  const form = document.querySelector('#wizard');
  if (form) {
    const steps = [...form.querySelectorAll('.step')], five = [...document.querySelectorAll('.five a')], missing = form.querySelector('.missing'), key = 'fabric-starter';
    const fits = (when, said) => when.any ? when.any.some(one => fits(one, said)) : Object.entries(when).every(([name, values]) => values.includes(said[name]));
    // A name goes between double quotes in the command. A new one goes without the signs that would end them, or that a terminal reads. The one of a workspace
    // that exists cannot change: with one of those signs it is left out, and the page asks for its address instead
    const clean = text => text.replace(/["'`$\\<>|\u201c\u201d\u201e\r\n]/g, '').replace(/^[\s-]+/, '').trim(), odd = /["`$\\\u201c\u201d\u201e\r\n]/;
    const code = '([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})', tenantIn = text => (RegExp(`ctid=${code}`, 'i').exec(text) ?? RegExp(`^\\s*${code}\\s*$`, 'i').exec(text))?.[1];
    const draw = () => {
      const said = Object.fromEntries(new FormData(form)), have = new FormData(form).getAll('have');
      const project = clean(said.project), workspace = odd.test(said.workspace) ? '' : said.workspace.trim(), tenant = tenantIn(said.tenant);
      const wrong = { workspace: said.workspace.trim() && !workspace, tenant: said.tenant.trim() && !tenant };
      for (const one of form.querySelectorAll('[data-wrong]')) { const text = wrong[one.dataset.wrong] ? one.dataset.text : ''; if (one.textContent !== text) one.textContent = text; }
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
      for (const input of form.elements) if (input.type === 'radio' && input.defaultChecked && !form.elements[input.name].value) input.checked = true;  // an answer that the page does not have any more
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
      if (!navs[n].hidden) return;
      const here = navs[1 - n].contains(document.activeElement);
      navs.forEach((one, i) => one.hidden = i !== n); away();
      if (n) home.removeAttribute('aria-current'); else home.setAttribute('aria-current', 'page');
      if (here) lists[n].firstElementChild.focus({ preventScroll: true });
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
      const id = place();
      if (!id) return show(1);
      if (moved[id]) return location.replace(moved[id]);  // it was here before, and now it has its own page
      const target = document.getElementById(old[id] ?? id);
      if (steps.includes(target)) show(steps.indexOf(target) + 1, true);
    };
    // From one step to another here, and not with the jump of the browser, which leaves the five steps out of sight
    const to = hash => { history.pushState(null, '', hash); go(); };
    form.onsubmit = event => event.preventDefault();
    // Enter goes on to the next question, and not to the next step, which would leave the others without an answer
    form.onkeydown = event => {
      if (event.key !== 'Enter' || event.target.type !== 'text') return;
      event.preventDefault();
      const all = [...form.elements].filter(one => one.name && one.offsetParent && (one.type !== 'radio' || one.checked));
      all[all.indexOf(event.target) + 1]?.focus();
    };
    addEventListener('click', event => { const a = event.target.closest('a[href^="#step-"]'); if (a && !(event.ctrlKey || event.metaKey || event.shiftKey)) { event.preventDefault(); to(a.hash); } });
    show(1); go();
    addEventListener('hashchange', go); addEventListener('scroll', mark, { passive: true });
  }
}

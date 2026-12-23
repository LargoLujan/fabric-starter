// The map of the project, copy buttons, table labels for narrow screens, and the step you are reading.
{
  const { copy, copied } = document.body.dataset;
  for (const c of document.querySelectorAll('.stack td')) c.dataset.l = c.closest('table').rows[0].cells[c.cellIndex].textContent;
  for (const pre of document.querySelectorAll('pre')) {
    const box = document.createElement('div'), b = document.createElement('button');
    box.className = 'code'; b.type = 'button'; b.textContent = copy;
    pre.before(box); box.append(pre, b); pre.tabIndex = 0;
    b.onclick = async () => { await navigator.clipboard.writeText(pre.innerText.trimEnd()); b.textContent = copied; setTimeout(() => b.textContent = copy, 1600); };
  }
  const form = document.querySelector('.ask'), map = document.querySelector('.map'), command = document.querySelector('#route pre code');
  const fits = (when, needs) => when.any ? when.any.some(one => fits(one, needs)) : Object.entries(when).every(([name, values]) => values.includes(needs[name]));
  const draw = () => {
    const needs = Object.fromEntries(new FormData(form));
    for (const li of map.querySelectorAll('[data-when]')) li.hidden = !fits(JSON.parse(li.dataset.when), needs);
    for (const part of map.querySelectorAll(':scope>div')) part.hidden = !part.querySelector('li:not([hidden])');
    command.textContent = '/fabric-starter:new-project ' + Object.entries(needs).map(one => one.join('=')).join(' ');
  };
  form.onchange = draw; draw();
  const nav = document.querySelector('nav'), links = [...nav.querySelectorAll('a')], parts = links.map(a => document.querySelector(a.hash)), line = document.querySelector('.progress span');
  let now = -1;
  const follow = () => {
    line.style.transform = `scaleX(${scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight)})`;
    const n = parts.findLastIndex(p => p.getBoundingClientRect().top < innerHeight * .35);
    if (n === now) return;
    links[now]?.removeAttribute('aria-current'); links[n]?.setAttribute('aria-current', 'true'); now = n;
    if (n >= 0) nav.scrollLeft = links[n].offsetLeft - nav.offsetLeft - 40;
  };
  addEventListener('scroll', follow, { passive: true }); follow();
}

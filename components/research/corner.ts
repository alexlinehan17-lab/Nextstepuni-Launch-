// Keep the generated research files intact. Apply the editorial layout after
// the report has populated its charts, notes and source links.
import layout from './corner.css?raw';
export function presentReport(root: ShadowRoot, assets: string) {
  const style = document.createElement('style');
  style.textContent = layout;
  root.append(style);
  const q = (s: string) => root.querySelector<HTMLElement>(s)!,
    page = q('.page'),
    sections = [
      [
        'distance',
        'Distance',
        'How close is the nearest grind school?',
        'The median distance is 5.9 km for DEIS schools and 6.0 km for other schools. Choose a county to see where that changes.',
      ],
      [
        'gap',
        'College',
        'Who goes on to college?',
        'From 2022 to 2024, 65% of students in DEIS schools went on to college, compared with 98% in fee-paying schools. Each dot represents one school.',
      ],
      [
        'test',
        'Proximity',
        'Does being closer help?',
        'Among DEIS schools, those closest to a grind school had the lowest college progression rate. The figures don’t tell us why.',
      ],
      [
        'who',
        'Take-up',
        'Who takes grinds?',
        'In a 2015–16 survey, 33% of Leaving Cert students in the lowest-income fifth took grinds. In the highest fifth, 63% did.',
      ],
      [
        'price',
        'Cost',
        'One price. Two very different budgets.',
        'About €940 buys weekly grinds in one subject for a school year. That’s 1.9 days of income for the highest tenth of households and 2.9 weeks for the lowest.',
      ],
      ['follows', 'Our pilot'],
    ];
  function scene(name: string) {
    return (
      '<div aria-hidden="true" class="sky ' +
      name +
      '"><div class="trackline"><i></i><i></i><i></i><i></i></div><div class="rider"><img alt="" src="' +
      assets +
      '/' +
      name +
      '.webp"></div>' +
      [
        [6, 26, 17],
        [24, 12, 10],
        [82, 12, 21],
        [90, 69, 12],
        [72, 86, 20],
        [14, 89, 13],
        [37, 75, 8],
        [63, 22, 9],
      ]
        .map(
          ([x, y, d], i) =>
            '<b style="left:' +
            x +
            '%;top:' +
            y +
            '%;width:' +
            d +
            'px;animation-delay:-' +
            i * 0.67 +
            's"></b>',
        )
        .join('') +
      '</div>'
    );
  }
  function fold(title: string, ...items: Element[]) {
    const d = document.createElement('details');
    d.innerHTML = '<summary>' + title + '</summary>';
    d.append(...items);
    return d;
  }
  for (const s of ['.kicker', 'h1', '#deck', '#hero', '#brief']) q(s).remove();
  page.insertAdjacentHTML(
    'afterbegin',
    `
<div class="opening"><div><p class="date">Leaving Cert grinds &nbsp; · &nbsp; December 2026</p>
<h1>Around the corner,<br>out of reach<span>.</span></h1>
<p class="intro">A year of weekly grinds costs some families two days’ income. For others, it’s nearly three weeks.</p></div>${scene('jump')}</div>
<nav aria-label="Report sections">
${sections.map(([id, n]) => '<a href="#' + id + '"><i aria-hidden="true"></i>' + n + '</a>').join('')}
<div class="ship" aria-hidden="true"><img src="${assets}/pilot.webp" alt=""></div>
</nav>`,
  );
  sections.slice(0, 5).forEach(([id, label, title, desc], i) => {
    const s = q('#' + id),
      head = s.querySelector('.sec-head'),
      src = s.querySelector('.src'),
      txt = head.querySelector('.sec-text');
    const more = fold('Sources and context', txt, src);
    if (i === 0) more.append(q('#a-northwest'));
    s.append(more);
    s.querySelector('.fig-no').remove();
    head.innerHTML =
      '<div><p class="num">0' +
      (i + 1) +
      ' &nbsp; ' +
      label +
      '</p><h2>' +
      title +
      '</h2></div><p class="intro">' +
      desc +
      '</p>';
    if (id === 'price') head.insertAdjacentHTML('beforeend', scene('coin'));
  });
  const end = q('#follows'),
    pilot = q('#pilot');
  const notes = fold('What the figures can’t tell us', q('.limits'), q('#count'));
  const method = fold('Method and sources', q('#notes'));
  const further = fold('More about the pilot', pilot.querySelector('.sec-text'));
  end.innerHTML =
    '<div><p class="num">06 &nbsp; Our pilot</p><h2>What if support depended on what you needed<span>?</span></h2><p class="intro">Students with the lowest Junior Cert results were least likely to take grinds. The ESRI found some benefit for students with lower prior results, and little or none for others.</p><p class="intro">We’re working with six DEIS schools in north-east Dublin to make that support affordable and tailor it to each student.</p></div>' +
    scene('pilot');
  end.after(further, notes);
  q('#method').replaceChildren(method);

  page.id = 'top';
  page.insertAdjacentHTML(
    'beforeend',
    '<footer><a class="word" href="/">nextstepuni<span>.</span></a><a href="#top">Back to top ↑</a></footer>',
  );
  const nav = q('nav');
  const links = Array.from(nav.querySelectorAll('a'));
  let current = links.findIndex((link) => link.hash === location.hash);
  if (current < 0) current = 0;
  function show(i: number) {
    nav.style.setProperty('--step', String(i));
    nav.style.setProperty('--column', String(i % 3));
    nav.style.setProperty('--row', String(Math.floor(i / 3)));
  }
  function select(i: number) {
    current = i;
    links.forEach((link, j) => {
      if (j === i) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    show(i);
  }
  select(current);
  links.forEach((link, i) => {
    link.onpointerenter = link.onfocus = () => show(i);
    link.onclick = () => select(i);
  });
  nav.onpointerleave = () => show(current);
  nav.addEventListener('focusout', () => show(current));
}

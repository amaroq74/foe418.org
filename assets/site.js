// Phone menu button, and the photo viewer on album pages.
// Without JavaScript the menu is always shown and photos open as plain images.
document.documentElement.classList.add('js');

const nav = document.querySelector('nav');
const menuButton = nav.querySelector('button');
menuButton.onclick = () =>
  menuButton.setAttribute('aria-expanded', nav.classList.toggle('open'));

const links = [...document.querySelectorAll('.photos a')];
if (links.length && window.HTMLDialogElement) {
  const viewer = document.createElement('dialog');
  viewer.className = 'viewer';
  viewer.setAttribute('aria-label', 'Photo viewer');
  viewer.innerHTML =
    '<button class="prev" aria-label="Previous photo">&#8249;</button>' +
    '<img alt=""><p aria-live="polite"></p>' +
    '<button class="next" aria-label="Next photo">&#8250;</button>' +
    '<button class="close" aria-label="Close">&#215;</button>';
  document.body.append(viewer);
  const img = viewer.querySelector('img');
  let current = 0;

  const show = i => {
    current = (i + links.length) % links.length;
    img.src = links[current].href;
    img.alt = links[current].querySelector('img').alt;
    viewer.querySelector('p').textContent = `${current + 1} of ${links.length}`;
    new Image().src = links[(current + 1) % links.length].href;
  };

  links.forEach((a, i) => a.addEventListener('click', e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    show(i);
    viewer.showModal();
  }));
  viewer.querySelector('.prev').onclick = () => show(current - 1);
  viewer.querySelector('.next').onclick = () => show(current + 1);
  viewer.querySelector('.close').onclick = () => viewer.close();
  viewer.onclick = e => { if (e.target === viewer) viewer.close(); };
  viewer.onkeydown = e => {
    if (e.key === 'ArrowLeft') show(current - 1);
    if (e.key === 'ArrowRight') show(current + 1);
  };
  viewer.onclose = () => { img.removeAttribute('src'); links[current].focus(); };
  let startX = 0;
  viewer.addEventListener('touchstart', e => { startX = e.touches[0].clientX; }, { passive: true });
  viewer.addEventListener('touchend', e => {
    const dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
  });
}

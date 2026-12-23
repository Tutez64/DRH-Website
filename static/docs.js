// Marks in a document's contents the section being read. The page reads and
// links the same without it.
const toc = document.getElementById("toc");
const side = toc.parentElement;
const label = document.querySelector(".here b");
const links = new Map();
for (const link of toc.querySelectorAll("a")) links.set(document.getElementById(link.hash.slice(1)), link);
const heads = [...links.keys()];
const root = document.documentElement;
let current;

function mark() {
  // Just under where a followed link puts its heading.
  const line = parseFloat(getComputedStyle(root).scrollPaddingTop) + 24;
  let head = heads.findLast((h) => h.getBoundingClientRect().top <= line);
  // At the page's end the last sections cannot come up to the line.
  if (scrollY > 0 && innerHeight + scrollY >= root.scrollHeight - 2) {
    const target = document.getElementById(location.hash.slice(1));
    head = links.has(target) && target.getBoundingClientRect().top > line ? target : heads.at(-1);
  }
  if (head === current) return;
  links.get(current)?.removeAttribute("aria-current");
  current = head;
  const link = links.get(head);
  label.textContent = link ? link.textContent : "";
  if (!link) return;
  link.setAttribute("aria-current", "location");
  const box = side.getBoundingClientRect();
  const at = link.getBoundingClientRect();
  if (at.top < box.top || at.bottom > box.bottom) side.scrollTop += at.top - box.top - box.height / 2;
}

let waiting = false;
function soon() {
  if (waiting) return;
  waiting = true;
  requestAnimationFrame(() => { waiting = false; mark(); });
}
addEventListener("scroll", soon, { passive: true });
addEventListener("resize", soon);
addEventListener("hashchange", soon);
toc.addEventListener("click", (event) => {
  if (event.target.closest("a") && toc.matches(":popover-open")) toc.hidePopover();
});
mark();

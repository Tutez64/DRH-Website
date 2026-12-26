// Names the visitor's system on the home page's button, which then starts its
// download. Without this, or on a system DRH has no version for, the button
// leads to the page with them all.
const ua = navigator.userAgent;
const touchMac = /Mac/.test(ua) && navigator.maxTouchPoints > 1;
const other = touchMac || /Android|iPhone|iPad|Mobile|CrOS|aarch64|armv/.test(ua);
const found = [["windows", "Windows", /Windows/], ["macos", "macOS", /Mac OS X/], ["linux", "Linux", /Linux/]].find(([, , is]) => is.test(ua));
if (found && !other) {
  const [id, name] = found;
  const button = document.querySelector(".get-it");
  button.href = `/download/${id}/`;
  button.querySelector("small").textContent = `for ${name}`;
  document.querySelector(".others").hidden = false;
}

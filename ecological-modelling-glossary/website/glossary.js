// Search and topic filter. Without JavaScript, every entry stays visible.
const plain = text => text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[\u2010-\u2015]/g, "-").replace(/\u2019/g, "'").toLowerCase();
const search = document.querySelector("#search");
const buttons = [...document.querySelectorAll(".topics button")];
const letters = [...document.querySelectorAll(".letter")];
const entries = [...document.querySelectorAll(".entry")].map(element => ({
  element,
  // Search the term, definition and R code, but not the lists of links.
  text: plain([...element.querySelectorAll("h3, .definition, code")].map(part => part.textContent).join(" "))
}));
let topic = "";

function update() {
  const words = plain(search.value).split(/\s+/).filter(Boolean);
  let visible = 0;
  for (const { element, text } of entries) {
    element.hidden = !((!topic || element.dataset.topic === topic) && words.every(word => text.includes(word)));
    if (!element.hidden) visible += 1;
  }
  for (const letter of letters) {
    letter.hidden = !letter.querySelector(".entry:not([hidden])");
    document.querySelector(`.alphabet a[href="#${letter.id}"]`)?.classList.toggle("off", letter.hidden);
  }
  document.querySelector("#status").textContent = `Showing ${visible} of ${entries.length} terms`;
  document.querySelector("#empty").hidden = visible > 0;
}

function setTopic(value) {
  topic = value;
  for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.topic === value));
  update();
}

// A link to a hidden entry (for example from "See also") clears the filters first.
function reveal() {
  const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (!target?.hidden) return;
  search.value = "";
  setTopic("");
  target.scrollIntoView();
}

for (const button of buttons) button.addEventListener("click", () => setTopic(button.dataset.topic));
search.addEventListener("input", update);
window.addEventListener("hashchange", reveal);
update();
reveal();

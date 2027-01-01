export const $ = (id) => document.getElementById(id);

export function element(tag, text = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

export function link(text, href) {
  const node = element("a", text);
  if (/^(https?:|tel:)/.test(href)) node.href = href;
  node.target = "_blank";
  node.rel = "noopener";
  return node;
}


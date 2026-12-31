'use strict';

// Small HTML helpers shared by both studies. All numerical inputs are bundled in the page.
const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
};

function table(host, caption, headings, rows) {
  const wrap = el('div', 'tablebox');
  wrap.tabIndex = 0;
  wrap.setAttribute('role', 'region');
  wrap.setAttribute('aria-label', caption);
  const t = el('table');
  t.append(el('caption', 'only-sr', caption));
  function row(node, values, head) {
    const r = node.insertRow();
    values.forEach((item, i) => {
      const c = el(head || i === 0 ? 'th' : 'td');
      if (head || i === 0) c.scope = head ? 'col' : 'row';
      if (item instanceof Node) c.append(item);
      else c.textContent = item;
      r.append(c);
    });
  }
  row(t.createTHead(), headings, true);
  const body = t.createTBody();
  rows.forEach(values => row(body, values, false));
  wrap.append(t);
  $(host).replaceChildren(wrap);
}

function saveFile(name, contents, type) {
  const url = URL.createObjectURL(new Blob([contents], {type}));
  const a = el('a');
  a.href = url;
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
  $('#export-status').textContent = tr('已生成 ', 'Created ') + name;
}

function csv(name, rows) {
  const cell = v => '"' + String(v ?? '').replaceAll('"', '""') + '"';
  saveFile(name, '\ufeff' + rows.map(r => r.map(cell).join(',')).join('\r\n') + '\r\n', 'text/csv;charset=utf-8');
}

const initial = new URLSearchParams(location.search);
const viewParams = new URLSearchParams();
const viewFields = all('.workbench select:not(#preset), .workbench input[type="range"]');
for (const control of viewFields) {
  const value = initial.get(control.id);
  if (value === null) continue;
  if (control.tagName === 'SELECT' && [...control.options].some(o => o.value === value)) control.value = value;
  if (control.type === 'range' && value.trim() && Number(value) >= Number(control.min) && Number(value) <= Number(control.max)) control.value = value;
}

function viewURL() {
  const u = new URL(location.href);
  u.search = viewParams.toString();
  return u;
}
function updateView(extra = {}) {
  for (const control of viewFields) viewParams.set(control.id, control.value);
  for (const [key, v] of Object.entries(extra)) viewParams.set(key, v);
  const u = viewURL();
  // file: can reject history updates with a new query. The copy and language links still work.
  if (location.protocol !== 'file:') history.replaceState(null, '', u);
  other.setAttribute('href', alternate + u.search + u.hash);
  $('#export-status').replaceChildren();
}
addEventListener('hashchange', () => updateView());

$('#share').addEventListener('click', async () => {
  const url = viewURL().href;
  const status = $('#export-status');
  try {
    await navigator.clipboard.writeText(url);
    status.textContent = tr('已复制当前链接', 'View link copied');
  } catch {
    const box = el('input');
    box.readOnly = true;
    box.value = url;
    box.setAttribute('aria-label', tr('选择并复制当前链接', 'Select and copy this link'));
    status.replaceChildren(box);
    box.select();
  }
});

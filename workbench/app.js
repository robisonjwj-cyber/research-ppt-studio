const $ = id => document.getElementById(id);
const categories = {all:"全部模板", advanced:"进阶复刻", slides:"科研汇报页", routes:"技术路线图", favorites:"我的收藏"};
let catalog, selected, timer, revision = 0, group = "all";
let favorites = new Set();
try { favorites = new Set(JSON.parse(localStorage.getItem("research-ppt-favorites") || "[]")); } catch {}
const element = (tag, cls, value) => {
  const node = document.createElement(tag);
  node.className = cls;
  if (value !== undefined) node.textContent = value;
  return node;
};
function render() {
  const {templates, thumbnails, palettes} = catalog;
  const palette = $("palette").value;
  $("swatches").replaceChildren(...palettes[palette].slice(1).map(color => {
    const chip = element("i","");
    chip.style.background = color;
    return chip;
  }));
  const matches = (item, key) => key === "all" || key === item.group ||
    key === "advanced" && item.advanced || key === "favorites" && favorites.has(item.id);
  $("groups").replaceChildren(...Object.entries(categories).map(([key,name]) => {
    const button = element("button","",name);
    button.append(element("span","",templates.filter(item => matches(item,key)).length));
    button.setAttribute("aria-pressed",String(group === key));
    button.onclick = () => {group = key; render(); $("groups").querySelector('[aria-pressed="true"]').focus();};
    return button;
  }));
  const query = $("search").value.trim().toLowerCase();
  const items = templates.filter(item => matches(item,group) &&
    [item.name,item.use,categories[item.group],...Object.values(item.example)].join(" ").toLowerCase().includes(query));
  $("count").textContent = items.length + " 个模板";
  $("gallery").replaceChildren(...items.map(item => {
    const card = element("article","card");
    const open = element("button","open");
    open.setAttribute("aria-label","编辑模板：" + item.name);
    const thumb = element("div","thumb");
    thumb.innerHTML = thumbnails[item.id][palette];
    const body = element("div","card-body");
    body.append(element("span","meta",item.advanced ? "进阶复刻 / " + categories[item.group] : categories[item.group]),
      element("h2","",item.name),element("p","",item.use));
    open.append(thumb,body);
    open.onclick = () => edit(item);
    const bottom = element("div","card-end");
    const favorite = element("button","favorite",favorites.has(item.id) ? "★ 已收藏" : "☆ 收藏");
    favorite.setAttribute("aria-pressed",String(favorites.has(item.id)));
    favorite.onclick = () => {
      if (favorites.has(item.id)) favorites.delete(item.id); else favorites.add(item.id);
      try { localStorage.setItem("research-ppt-favorites",JSON.stringify([...favorites])); } catch {}
      render();
      ($("gallery").querySelector('[data-template="' + item.id + '"] .favorite') || $("search")).focus();
    };
    card.dataset.template = item.id;
    bottom.append(element("span","","原生 PPTX"),favorite);
    card.append(open,bottom);
    return card;
  }));
  if (!items.length) $("gallery").append(element("p","","没有符合条件的模板。"));
}
function payload() {
  return {template:selected.id,palette:$("palette").value,fields:Object.fromEntries(new FormData($("fields")))};
}
async function request(path,data) {
  const response = await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
  if (!response.ok) throw new Error(await response.text());
  return response;
}
function edit(item) {
  selected = item;
  $("edit-title").textContent = item.name;
  $("use").textContent = item.use;
  $("brief").value = "";
  $("status").textContent = "";
  $("preview").innerHTML = catalog.thumbnails[item.id][$("palette").value];
  $("fields").replaceChildren(...Object.entries(catalog.fields).map(([key,name]) => {
    const label = element("label",["title","claim","foot","unit"].includes(key) ? "wide" : "",name);
    const input = element("textarea","");
    input.name = key;
    input.rows = key.startsWith("d") ? 2 : 1;
    input.value = item.example[key];
    input.maxLength = catalog.limits[key];
    label.append(input);
    return label;
  }));
  $("editor").showModal();
}
function save(blob,filename) {
  const url = URL.createObjectURL(blob);
  const link = element("a","");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
$("editor").onclose = () => { clearTimeout(timer); revision++; };
$("fields").oninput = () => {
  clearTimeout(timer);
  const token = ++revision;
  const data = payload();
  timer = setTimeout(async () => {
    try {
      const output = await (await request("/preview",data)).text();
      if (token === revision) { $("preview").innerHTML = output; $("status").textContent = ""; }
    } catch (error) { if (token === revision) $("status").textContent = error.message; }
  },180);
};
$("fields").onsubmit = event => event.preventDefault();
$("export").onclick = async () => {
  const data = payload();
  $("export").disabled = true;
  $("status").textContent = "正在生成…";
  try {
    save(await (await request("/export",data)).blob(),data.template+".pptx");
    $("status").textContent = "PPTX 已交给浏览器下载";
  } catch (error) { $("status").textContent = error.message; }
  finally { $("export").disabled = false; }
};
$("download-brief").onclick = () => {
  const data = payload();
  const brief = ["请使用 $research-ppt-studio 制作科研 PPT。",
    "模板：" + selected.name + " (" + selected.id + ")",
    "配色：" + catalog.palettes[data.palette][0],
    ...Object.entries(data.fields).map(([key,value]) => "- " + catalog.fields[key] + "：" + value),
    "", "补充说明", $("brief").value || "待补充原始资料、听众、时长和用途。",
    "", "模板默认示例仅供参考。正式论断、图表和数值以原始资料为准。"].join("\n");
  save(new Blob([brief],{type:"text/markdown;charset=utf-8"}),"research-ppt-brief.md");
  $("status").textContent = "需求单已交给浏览器下载";
};
async function init() {
  const response = await fetch("/catalog");
  if (!response.ok) throw new Error("模板库读取失败");
  catalog = await response.json();
  for (const [key,palette] of Object.entries(catalog.palettes)) $("palette").add(new Option(palette[0],key));
  $("search").oninput = render;
  $("palette").onchange = render;
  render();
}
init().catch(error => { $("gallery").textContent = "工作台加载失败：" + error.message; });

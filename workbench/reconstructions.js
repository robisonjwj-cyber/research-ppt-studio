const byId = id => document.getElementById(id);
const groups = {"00":"自制可编辑示例","01":"墨绿课题申报","02":"多场耦合路线","06":"暖赭科研架构","13":"深蓝奖项答辩","14":"环形机制体系","15":"红绿纵版路线","16":"蓝红技术架构","20":"闭环与空间结构","21":"等距立体架构"};
let items = [], current = "all";
let defaultStyle = null;
const pageStyles = new Map();
function pageNumbers(value) {
  const pages = new Set();
  const parts = value.trim().replace(/[，、；;]/g,",").split(/[,\s]+/);
  for (const part of parts) {
    const match = /^(\d+)(?:[-–—](\d+))?$/.exec(part);
    if (!match) throw new Error("请填写页码，如 1、3、5-8。");
    const start = Number(match[1]), end = Number(match[2] || match[1]);
    if (start < 1 || end < start || end > 200) throw new Error("页码范围为 1–200，结束页须大于或等于起始页。");
    for (let number = start; number <= end; number++) pages.add(number);
  }
  return [...pages].sort((a,b) => a-b);
}
function describe(item) {
  const origin = item.nativeTemplate ? "；原稿《" + item.source + "》第 " + item.sourcePage + " 页" : "";
  return "「" + groups[item.group] + "」 / " + item.id + "（" + item.title + origin + "）";
}
function updatePlan() {
  const list = byId("page-plan"), lines = ["请按以下样式分配制作 PPT。"];
  list.replaceChildren();
  const add = (label, item, remove) => {
    const row = make("li","",label + "：" + describe(item) + " ");
    const button = make("button","","移除");
    button.setAttribute("aria-label","移除" + label + "的样式");
    button.onclick = () => {remove(); updatePlan();};
    row.append(button);
    list.append(row);
    lines.push("- " + label + "：" + describe(item));
  };
  if (defaultStyle) add("整套默认风格",defaultStyle,() => {defaultStyle = null;});
  for (const [page,item] of [...pageStyles].sort((a,b) => a[0]-b[0])) {
    add("第 " + page + " 页",item,() => pageStyles.delete(page));
  }
  lines.push("指定页的排版优先于整套默认风格。");
  if (!defaultStyle) lines.push("未指定页沿用现有 PPT 风格；新建 PPT 的其余页请结合已选样式统一设计。");
  byId("choice-text").value = lines.join("\n");
  byId("chosen-style").hidden = !defaultStyle && !pageStyles.size;
  byId("choice-status").textContent = "请复制分配清单回聊天。";
}
function choose(item) {
  if (byId("choice-scope").value === "pages") {
    let pages;
    try { pages = pageNumbers(byId("target-pages").value); }
    catch (error) {
      if (byId("original").open) byId("original").close();
      byId("page-error").textContent = error.message;
      byId("target-pages").focus();
      return;
    }
    for (const page of pages) pageStyles.set(page,item);
  } else {
    defaultStyle = item;
  }
  byId("page-error").textContent = "";
  updatePlan();
  if (byId("original").open) byId("original").close();
  byId("chosen-style").scrollIntoView({behavior:"smooth",block:"center"});
}
function make(tag, cls, value) {
  const node = document.createElement(tag);
  node.className = cls;
  if (value !== undefined) node.textContent = value;
  return node;
}
function download(link, item) {
  link.href = item.download || "/reconstructions/" + item.id + ".pptx";
  link.download = item.id + ".pptx";
}
function render() {
  const query = byId("lookup").value.trim().toLowerCase();
  const results = items.filter(item => (current === "all" || item.group === current) &&
    [item.title, item.id, item.source, groups[item.group]].join(" ").toLowerCase().includes(query));
  byId("amount").textContent = results.length + " 款版式";
  byId("rebuilds").replaceChildren(...results.map(item => {
    const card = make("article","card");
    const open = make("button","open");
    open.setAttribute("aria-label","查看原图：" + item.title);
    const img = make("img","source-thumb");
    img.src = item.preview || "/reconstructions/" + item.id + ".webp";
    img.alt = "";
    img.loading = "lazy";
    const body = make("div","card-body");
    body.append(make("span","meta",item.id + " / " + groups[item.group]), make("h2","",item.title));
    open.append(img,body);
    const lower = make("div","card-end");
    const file = make("a","download-link",item.nativeTemplate ? "原始整套 PPTX ↓" : "PPTX ↓");
    download(file,item);
    const select = make("button","primary","选择此风格");
    select.onclick = () => choose(item);
    lower.append(select,file);
    card.append(open,lower);
    open.onclick = () => {
      byId("original-title").textContent = item.title + " / " + item.id;
      byId("original-image").src = img.src;
      byId("original-image").alt = item.title;
      byId("rendered-image").src = item.render || (item.example ? img.src : "/reconstructions/" + item.id + "-render.webp");
      byId("rendered-image").alt = item.title + "的预览";
      byId("original-image").previousElementSibling.textContent = item.nativeTemplate ? "原生模板页" : "截图裁切";
      byId("rendered-image").previousElementSibling.textContent = item.example ? "可编辑结构预览" : "PowerPoint 实际渲染";
      byId("object-count").textContent = "PPTX 图层：原生形状 " + item.native + " 个 · 可编辑文字 " +
        item.text + " 段 · 局部图像 " + item.patches + " 块。";
      download(byId("original-download"),item);
      byId("original-download").textContent = item.nativeTemplate ? "下载原始整套 PPTX ↓" : "下载分层 PPTX ↓";
      byId("choose-original").onclick = () => choose(item);
      byId("original").showModal();
    };
    return card;
  }));
  if (!results.length) byId("rebuilds").append(make("p","","没有匹配的版式。"));
}
async function start() {
  const res = await fetch("/reconstructions/catalog.json");
  if (!res.ok) throw new Error("复刻目录不可用");
  const catalog = await res.json();
  items = catalog.items;
  Object.assign(groups,catalog.groups || {});
  if (items.some(item => item.nativeTemplate)) {
    document.querySelector("h1").textContent = "科研 PPT 样式工作台";
    document.querySelector(".hero p").textContent = "浏览截图版式与原生 PPT 模板页，为整套汇报或每一页选择排版。";
    document.title = "科研 PPT 样式工作台";
  }
  if (items.every(item => item.example)) {
    document.querySelector("h1").textContent = "样式工作台";
    document.querySelector(".hero p").textContent = "浏览自制布局，选择整套或逐页排版样式，并下载可编辑 PPTX 示例。";
    document.querySelector(".hero .eyebrow").textContent = "自制布局 / 可编辑结构";
    document.title = "样式工作台 · Research PPT Studio";
  }
  for (const [id,title] of [["all","全部样式"],...Object.entries(groups).filter(([key]) => items.some(item => item.group === key)).sort()]) {
    const button = make("button","",title);
    button.dataset.series = id;
    button.append(make("span","",items.filter(item => id === "all" || item.group === id).length));
    button.setAttribute("aria-pressed",String(id === current));
    button.onclick = () => {
      current = id;
      for (const peer of byId("series").children) peer.setAttribute("aria-pressed",String(peer === button));
      render();
    };
    byId("series").append(button);
  }
  byId("duplicates").replaceChildren(...Object.entries(catalog.duplicates || {}).map(([key,value]) => make("li","",key+" → "+value)));
  byId("duplicates").parentElement.hidden = !Object.keys(catalog.duplicates || {}).length;
  byId("download-all").hidden = !catalog.bundle;
  byId("lookup").oninput = render;
  byId("choice-scope").onchange = () => {
    byId("target-pages").disabled = byId("choice-scope").value !== "pages";
    if (!byId("target-pages").disabled) byId("target-pages").focus();
  };
  byId("copy-choice").onclick = async () => {
    try {
      await navigator.clipboard.writeText(byId("choice-text").value);
      byId("choice-status").textContent = "已复制，回到聊天粘贴即可。";
    } catch {
      byId("choice-text").focus();
      byId("choice-text").select();
      byId("choice-status").textContent = "请按 Ctrl+C 复制，再粘贴回聊天。";
    }
  };
  render();
}
start().catch(error => { byId("rebuilds").textContent = error.message; });

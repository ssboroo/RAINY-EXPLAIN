const $ = (id) => document.getElementById(id);
const state = { styles: [], categories: [], style: "auto", aspect: "16:9", category: "all", previewBase: "" };

async function api(action, args) {
  const result = await window.studio(action, args);
  if (result.error) throw Error(result.error);
  return result.data;
}

function status(text) { $("status").textContent = text; }

function paintCategories() {
  const bar = $("categoryBar");
  bar.replaceChildren();
  const all = document.createElement("button");
  all.textContent = "Бүгд · 133";
  all.className = state.category === "all" ? "on" : "";
  all.onclick = () => { state.category = "all"; paintCategories(); paintStyles(); };
  bar.append(all);
  for (const category of state.categories) {
    const button = document.createElement("button");
    const count = state.styles.filter((style) => style.station === category.id).length;
    button.textContent = `${category.title} · ${count}`;
    button.className = state.category === category.id ? "on" : "";
    button.onclick = () => { state.category = category.id; paintCategories(); paintStyles(); };
    bar.append(button);
  }
}

function paintStyles() {
  const q = $("filter").value.trim().toLowerCase();
  const grid = $("styleGrid");
  grid.replaceChildren();
  for (const style of state.styles) {
    if (state.category !== "all" && style.station !== state.category) continue;
    const hay = `${style.id} ${style.title} ${style.tagline} ${style.category}`.toLowerCase();
    if (q && !hay.includes(q)) continue;
    const button = document.createElement("button");
    button.className = "card" + (style.id === state.style ? " on" : "");
    button.dataset.style = style.id;
    if (style.cardUrl) {
      const image = document.createElement("img");
      image.src = style.cardUrl;
      image.alt = style.title;
      button.append(image);
    }
    const label = document.createElement("span");
    label.innerHTML = `<b>${style.title}</b><br>${style.category}`;
    button.append(label);
    button.onclick = () => switchStyle(style.id);
    grid.append(button);
  }
}

async function switchStyle(styleId) {
  state.style = styleId;
  $("activeStyle").textContent = styleId === "auto" ? "Стиль: AI өөрөө сонгох" : `Стиль: ${styleId}`;
  paintStyles();
  if ($("prompt").value.trim() || $("script").value.trim()) await preview();
}

async function preview() {
  status("Стиль сольж урьдчилж үзэж байна…");
  const preview = await api("preview", {
    prompt: $("prompt").value, script: $("script").value,
    style: state.style === "auto" ? "" : state.style, aspect: state.aspect,
  });
  state.style = preview.auto ? "auto" : preview.style;
  if (preview.url) {
    const origin = new URL(preview.url).origin;
    state.previewBase = origin;
    paintStyles();
  }
  $("empty").hidden = true;
  $("previewFrame").hidden = false;
  $("previewFrame").src = preview.url;
  $("script").value = preview.lines.join("\n");
  $("activeStyle").textContent = `Стиль: ${preview.style} · ${state.aspect}`;
  status(`Урьдчилсан үзлэг · ${preview.style} · ${state.aspect}`);
}

async function boot() {
  const cfg = await api("init");
  state.styles = cfg.styles;
  state.categories = cfg.categories;
  $("voice").replaceChildren(...cfg.voices.map((name, index) => {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = name;
    return option;
  }));
  paintCategories();
  paintStyles();
  try {
    const license = await api("license6");
    $("licenseStatus").textContent = license.until || "";
  } catch (error) {
    $("licenseStatus").textContent = error.message;
  }
  const models = cfg.models || await api("modelState");
  $("modelCards").replaceChildren(...(models.models || []).map((item) => {
    const row = document.createElement("div");
    row.className = "model";
    const label = document.createElement("div");
    label.innerHTML = `<b>${item.title}</b><br><small>${item.subtitle} · ${item.size_label}</small>`;
    if (item.recommended) {
      const badge = document.createElement("span");
      badge.className = "badge";
      badge.textContent = "Өгөгдмөл";
      label.append(badge);
    }
    const button = document.createElement("button");
    button.textContent = item.downloaded ? "Сонгох" : "Татах";
    button.onclick = async () => {
      status(item.downloaded ? "Загвар сонгож байна…" : "Загвар татаж байна…");
      if (item.downloaded) await api("modelSelect", { id: item.id });
      else await api("modelDownload", { id: item.id });
      status(`${item.subtitle} бэлэн.`);
    };
    row.append(label, button);
    return row;
  }));
  window.rainyReady = true;
}

document.querySelectorAll("[data-aspect]").forEach((button) => {
  button.onclick = async () => {
    state.aspect = button.dataset.aspect;
    document.querySelectorAll("[data-aspect]").forEach((item) => item.classList.toggle("on", item === button));
    if (!$("previewFrame").hidden) await preview();
  };
});
$("filter").oninput = paintStyles;
$("autoStyle").onclick = () => switchStyle("auto");
$("plan").onclick = async () => {
  status("AI найруулж байна…");
  const plan = await api("plan", {
    prompt: $("prompt").value, script: $("script").value,
    style: state.style === "auto" ? "auto" : state.style,
  });
  if (state.style === "auto") $("activeStyle").textContent = `AI сонгосон стиль: ${plan.style}`;
  $("script").value = plan.lines.join("\n");
  status(`Найруулга бэлэн · ${plan.style}`);
};
$("preview").onclick = () => preview().catch((error) => status(error.message));
$("export").onclick = async () => {
  status("1080p MP4 экспортолж байна…");
  const result = await api("export", {
    prompt: $("prompt").value, script: $("script").value,
    style: state.style === "auto" ? "" : state.style,
    aspect: state.aspect, voice: +$("voice").value,
  });
  status(`Хадгаллаа · ${result.mp4}`);
};
$("licenseBuy").onclick = () => $("licenseBox").showModal();
$("licensePay").onclick = () => api("wire6");
$("licenseGoogle").onclick = $("accountBtn").onclick = async () => {
  const data = await api("google6");
  $("accountBtn").textContent = data.email || "Нэвтрэх";
  $("licenseGmail").textContent = data.email || "";
};
$("apiSave").onclick = () => api("modelApi", { base: $("apiBase").value, model: $("apiModel").value, key: $("apiKey").value });
document.querySelectorAll("[data-close]").forEach((button) => button.onclick = () => button.closest("dialog").close());
boot().catch((error) => status(error.message));

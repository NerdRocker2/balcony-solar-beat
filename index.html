const DATA_FILES = {
  feed: "data/intel_feed.json",
  jurisdictions: "data/jurisdictions.json",
  legislation: "data/legislation.json",
  products: "data/products.json",
  articles: "data/articles.json",
};

const STATUS = {
  legal: { label: "Authorized", color: "#2c8b68", value: 3 },
  under_consideration: { label: "Under consideration", color: "#e4a82e", value: 2 },
  illegal: { label: "Expressly prohibited", color: "#c4544d", value: 1 },
  unknown: { label: "No clear determination", color: "#9ca8aa", value: 0 },
};

const TERRITORIES = new Set(["PR", "VI", "GU", "MP", "AS"]);
let state = { jurisdictions: [], articles: [], selectedCategory: "all" };

const escapeHtml = (value = "") => String(value)
  .replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;")
  .replaceAll("'", "&#039;");

const safeUrl = (value = "") => {
  try {
    const url = new URL(value, window.location.href);
    return ["http:", "https:"].includes(url.protocol) ? url.href : "#";
  } catch {
    return "#";
  }
};

const formatDate = (value) => {
  if (!value) return "Not established";
  const date = new Date(`${value.length === 10 ? value + "T12:00:00Z" : value}`);
  return Number.isNaN(date.getTime())
    ? value
    : new Intl.DateTimeFormat("en-US", { year: "numeric", month: "short", day: "numeric" }).format(date);
};

async function loadData() {
  const entries = await Promise.all(Object.entries(DATA_FILES).map(async ([key, path]) => {
    const response = await fetch(path, { cache: "no-store" });
    if (!response.ok) throw new Error(`Could not load ${path}`);
    return [key, await response.json()];
  }));
  return Object.fromEntries(entries);
}

function renderStats(jurisdictions) {
  const counts = { legal: 0, under_consideration: 0, illegal: 0, unknown: 0 };
  jurisdictions.forEach((item) => { counts[item.status in counts ? item.status : "unknown"] += 1; });
  document.querySelector("#stat-legal").textContent = counts.legal;
  document.querySelector("#stat-considering").textContent = counts.under_consideration;
  document.querySelector("#stat-illegal").textContent = counts.illegal;
  document.querySelector("#stat-unknown").textContent = counts.unknown;
}

function sourceLinks(sources = []) {
  if (!sources.length) return '<p class="fine-print">No supporting source has been verified yet.</p>';
  return `<div class="sources">${sources.map((source) =>
    `<a href="${safeUrl(source.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(source.title || source.publisher || "Official source")} ↗</a>`
  ).join("")}</div>`;
}

function showJurisdiction(code) {
  const item = state.jurisdictions.find((record) => record.code === code);
  if (!item) return;
  const status = STATUS[item.status] || STATUS.unknown;
  const measure = item.active_measure;
  const relevantDate = item.status === "legal"
    ? item.legalized_date
    : measure?.introduced_date;
  const dateLabel = item.status === "legal" ? "Legalized" : item.status === "under_consideration" ? "Introduced" : "Key date";
  document.querySelector("#jurisdiction-detail").innerHTML = `
    <p class="card-kicker">${escapeHtml(item.kind)}</p>
    <h3>${escapeHtml(item.name)}</h3>
    <span class="status-pill ${escapeHtml(item.status)}">${status.label}</span>
    <p>${escapeHtml(item.status_summary)}</p>
    <div class="detail-meta">
      <div><span>${dateLabel}</span><strong>${formatDate(relevantDate)}</strong></div>
      <div><span>Last verified</span><strong>${formatDate(item.last_verified)}</strong></div>
    </div>
    ${measure ? `<h4>${escapeHtml(measure.identifier)} · ${escapeHtml(measure.status.replaceAll("_", " "))}</h4><p>${escapeHtml(measure.last_action || measure.title)}</p>` : ""}
    ${item.conditions?.length ? `<h4>Important conditions</h4><ul class="conditions">${item.conditions.map((value) => `<li>${escapeHtml(value)}</li>`).join("")}</ul>` : ""}
    <h4>Sources</h4>
    ${sourceLinks(item.sources)}
  `;
  document.querySelector("#jurisdiction-detail").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function renderTerritories(jurisdictions) {
  const container = document.querySelector("#territory-insets");
  container.innerHTML = jurisdictions.filter((item) => TERRITORIES.has(item.code)).map((item) => `
    <button class="territory-button ${escapeHtml(item.status)}" data-code="${item.code}" title="${escapeHtml((STATUS[item.status] || STATUS.unknown).label)}">
      ${escapeHtml(item.name)}
    </button>
  `).join("");
  container.querySelectorAll("button").forEach((button) => button.addEventListener("click", () => showJurisdiction(button.dataset.code)));
}

function renderJurisdictionGrid(jurisdictions) {
  const container = document.querySelector("#jurisdiction-grid");
  container.innerHTML = jurisdictions.map((item) => `
    <button class="jurisdiction-button" data-code="${item.code}">
      <i class="dot ${item.status === "under_consideration" ? "considering" : item.status}"></i>
      <span>${escapeHtml(item.name)}</span>
    </button>
  `).join("");
  container.querySelectorAll("button").forEach((button) => button.addEventListener("click", () => showJurisdiction(button.dataset.code)));
}

function renderMap(jurisdictions) {
  const states = jurisdictions.filter((item) => !TERRITORIES.has(item.code));
  if (!window.Plotly) {
    document.querySelector("#us-map").hidden = true;
    document.querySelector("#map-fallback").hidden = false;
    return;
  }
  const data = [{
    type: "choropleth",
    locationmode: "USA-states",
    locations: states.map((item) => item.code),
    z: states.map((item) => (STATUS[item.status] || STATUS.unknown).value),
    text: states.map((item) => `${item.name}<br>${(STATUS[item.status] || STATUS.unknown).label}<br>${item.status_summary}`),
    hovertemplate: "%{text}<extra></extra>",
    colorscale: [
      [0, "#9ca8aa"], [0.249, "#9ca8aa"],
      [0.25, "#c4544d"], [0.499, "#c4544d"],
      [0.5, "#e4a82e"], [0.749, "#e4a82e"],
      [0.75, "#2c8b68"], [1, "#2c8b68"],
    ],
    zmin: 0,
    zmax: 3,
    showscale: false,
    marker: { line: { color: "#fffdf7", width: 1.1 } },
  }];
  const layout = {
    geo: { scope: "usa", bgcolor: "rgba(0,0,0,0)", lakecolor: "#fffdf7", showlakes: true },
    paper_bgcolor: "rgba(0,0,0,0)",
    margin: { l: 0, r: 0, t: 0, b: 0 },
    dragmode: false,
    font: { family: "Inter, system-ui, sans-serif", color: "#0c2b36" },
  };
  Plotly.newPlot("us-map", data, layout, { responsive: true, displayModeBar: false, scrollZoom: false });
  document.querySelector("#us-map").on("plotly_click", (event) => showJurisdiction(event.points[0].location));
}

function articleCard(article) {
  return `<article class="article-card" data-category="${escapeHtml(article.category)}">
    <span class="tag">${escapeHtml(article.category.replaceAll("_", " "))}</span>
    <h3><a href="${safeUrl(article.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(article.title)}</a></h3>
    <p class="article-summary">${escapeHtml(article.summary)}</p>
    ${article.why_it_matters ? `<p class="why"><strong>Why it matters:</strong> ${escapeHtml(article.why_it_matters)}</p>` : ""}
    <p class="article-meta">${escapeHtml(article.publisher)} · ${formatDate(article.published_at)}</p>
  </article>`;
}

function renderArticles() {
  const chosen = state.selectedCategory === "all"
    ? state.articles
    : state.articles.filter((item) => item.category === state.selectedCategory);
  document.querySelector("#latest-grid").innerHTML = chosen.length
    ? chosen.slice(0, 12).map(articleCard).join("")
    : '<p class="empty-state">No relevant articles have been verified for this filter yet.</p>';
}

function renderLegislation(measures) {
  const active = measures.filter((item) => ["introduced", "in_committee", "passed_one_chamber", "passed_legislature", "study_or_rulemaking"].includes(item.status));
  document.querySelector("#legislation-list").innerHTML = active.length
    ? active.slice(0, 12).map((item) => `<article class="measure">
        <p class="card-kicker">${escapeHtml(item.jurisdiction_code)} · ${escapeHtml(item.status.replaceAll("_", " "))}</p>
        <h3>${escapeHtml(item.identifier)} — ${escapeHtml(item.title)}</h3>
        <p>${escapeHtml(item.summary)}</p>
        <p class="measure-meta">Introduced ${formatDate(item.introduced_date)} · Latest action ${formatDate(item.last_action_date)}</p>
        ${item.official_url ? `<a href="${safeUrl(item.official_url)}" target="_blank" rel="noopener noreferrer">Official measure ↗</a>` : ""}
      </article>`).join("")
    : '<p class="empty-state">No active qualifying measures have been verified yet.</p>';
}

function renderProducts(products) {
  document.querySelector("#product-grid").innerHTML = products.length
    ? products.map((item) => {
        const specs = Object.entries(item.specifications || {}).filter(([, value]) => value !== null && value !== "");
        return `<article class="product-card ${escapeHtml(item.status)}">
          <p class="product-type">${escapeHtml(item.product_type.replaceAll("_", " "))} · ${escapeHtml(item.status)}</p>
          <h3>${escapeHtml(item.manufacturer)} ${escapeHtml(item.model)}</h3>
          <p class="product-summary">${escapeHtml(item.consumer_summary || item.suitability_summary)}</p>
          <div class="spec-list">${specs.slice(0, 4).map(([key, value]) => `<span>${escapeHtml(key.replaceAll("_", " "))}: ${escapeHtml(value)}</span>`).join("")}</div>
          <div class="why"><strong>Why it fits:</strong> ${escapeHtml(item.suitability_summary)}</div>
          ${sourceLinks(item.sources?.slice(0, 2))}
        </article>`;
      }).join("")
    : '<p class="empty-state">The automated product baseline has not completed yet.</p>';
}

function renderMilitary(record) {
  const installations = record.installations || [];
  document.querySelector("#military-content").innerHTML = `
    <p class="military-summary">${escapeHtml(record.summary || "No public installation-specific guidance has been verified yet.")}</p>
    ${installations.length ? `<div class="installation-grid">${installations.slice(0, 12).map((item) => `<article class="installation">
      <p class="card-kicker">${escapeHtml(item.state_code)} · ${escapeHtml(item.status.replaceAll("_", " "))}</p>
      <h3>${escapeHtml(item.name)}</h3>
      <p>${escapeHtml(item.summary)}</p>
      ${sourceLinks(item.sources?.slice(0, 2))}
    </article>`).join("")}</div>` : '<p class="empty-state">No installation-specific policy has been verified. Residents should check with their housing office and housing operator.</p>'}
  `;
}

function bindControls() {
  document.querySelectorAll(".filter").forEach((button) => button.addEventListener("click", () => {
    document.querySelectorAll(".filter").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    state.selectedCategory = button.dataset.category;
    renderArticles();
  }));

  document.querySelector("#jurisdiction-search").addEventListener("input", (event) => {
    const query = event.target.value.trim().toLowerCase();
    if (query.length < 2) return;
    const match = state.jurisdictions.find((item) => item.name.toLowerCase().includes(query) || item.code.toLowerCase() === query);
    if (match) showJurisdiction(match.code);
  });
}

async function init() {
  bindControls();
  try {
    const data = await loadData();
    state.jurisdictions = data.jurisdictions.jurisdictions || [];
    state.articles = data.articles.articles || [];
    document.querySelector("#last-updated").textContent = `Research last updated ${formatDate(data.feed.generated_at)}.`;
    renderStats(state.jurisdictions);
    renderMap(state.jurisdictions);
    renderTerritories(state.jurisdictions);
    renderJurisdictionGrid(state.jurisdictions);
    renderArticles();
    renderLegislation(data.legislation.measures || []);
    renderProducts(data.products.products || []);
    renderMilitary(data.jurisdictions.military_housing || {});
  } catch (error) {
    console.error(error);
    document.querySelector("#last-updated").textContent = "The latest datasets could not be loaded.";
    document.querySelectorAll(".empty-state").forEach((item) => { item.textContent = "Data is temporarily unavailable."; });
  }
}

document.addEventListener("DOMContentLoaded", init);

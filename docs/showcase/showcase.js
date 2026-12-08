"use strict";

const byId = (id) => document.getElementById(id);
const themeControl = byId("theme");
const themeModes = ["system", "light", "dark"];
const themeKey = "hsl-showcase-appearance";
let storedTheme;

try {
  storedTheme = localStorage.getItem(themeKey);
} catch {
  // Private browsing and some file previews disable storage.
}

function setTheme(mode) {
  if (mode === "system") {
    delete document.documentElement.dataset.theme;
  } else {
    document.documentElement.dataset.theme = mode;
  }
}

themeControl.value = themeModes.includes(storedTheme) ? storedTheme : "system";
setTheme(themeControl.value);
themeControl.addEventListener("change", () => {
  setTheme(themeControl.value);
  try {
    localStorage.setItem(themeKey, themeControl.value);
  } catch {
    // The selector still works for the current page.
  }
});

const workflowSearch = byId("workflow-search");
const complexityControl = byId("complexity");
const sortControl = byId("rank-sort");
const results = byId("workflow-list");
const detail = byId("workflow-detail");
let selected = null;
const readableLabel = (s) => s.replaceAll("_", " ");
const numberFormat = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 1 });

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

for (const name of [...new Set(DEMO_WORKFLOWS.map((row) => row.complexity))].sort()) {
  const option = element("option", readableLabel(name).toLowerCase());
  option.value = name;
  complexityControl.append(option);
}

function addField(list, name, value) {
  const group = element("div");
  group.append(element("dt", name), element("dd", value));
  list.append(group);
}

function showDetail(row) {
  const title = element("h3", row ? row.title : "Workflow details");
  title.id = "detail-title";
  detail.replaceChildren(title);
  if (!row) {
    detail.append(element("p", "Try a different search or complexity filter."));
    return;
  }

  const fields = element("dl");
  addField(fields, "Overall score", row.overall_score.toFixed(2) + " / 10");
  addField(fields, "Daily-life practicality", row.daily_life_practicality_score.toFixed(2) + " / 10");
  addField(fields, "Metadata Completeness", numberFormat.format(row.confidence_score) + "%");
  addField(fields, "Static security risk", readableLabel(row.security_risk_level));
  addField(fields, "Estimated cost class", readableLabel(row.cost_class));
  addField(fields, "Identified services", row.services.join(", ") || "None identified");

  const evidence = element("details");
  evidence.append(element("summary", "View 12 scoring criteria"));
  const criteria = element("ul");
  for (const item of row.criteria) {
    criteria.append(element("li",
      readableLabel(item.criterion) + " · " + item.raw_score.toFixed(1) +
      " / 10 · " + numberFormat.format(item.weight * 100) + "% weight"));
  }
  evidence.append(criteria);
  detail.append(element("p", row.problem_it_solves, "description"), fields, evidence);
}

function renderWorkflows() {
  const query = workflowSearch.value.trim().toLowerCase();
  const sortKey = sortControl.value;
  const filtered = DEMO_WORKFLOWS.filter((row) => {
    const matchesComplexity = !complexityControl.value || row.complexity === complexityControl.value;
    const searchText = [row.title, ...row.services].join(" ").toLowerCase();
    return matchesComplexity && searchText.includes(query);
  }).sort((a, b) => b[sortKey] - a[sortKey] || a.title.localeCompare(b.title));

  if (!filtered.includes(selected)) selected = filtered[0] || null;
  byId("results-status").textContent = filtered.length + " of " +
    DEMO_WORKFLOWS.length + " synthetic workflows";
  const fragment = document.createDocumentFragment();
  filtered.forEach((row, index) => {
    const li = element("li");
    const button = element("button");
    button.type = "button";
    button.setAttribute("aria-pressed", String(row === selected));
    button.setAttribute("aria-controls", "workflow-detail");
    const position = element("span", String(index + 1), "position");
    const title = element("span", row.title);
    title.append(element("span", readableLabel(row.complexity).toLowerCase() +
      " · " + readableLabel(row.cost_class).toLowerCase(), "row-meta"));
    const score = sortKey === "confidence_score" ? numberFormat.format(row[sortKey]) + "%" : row[sortKey].toFixed(2);
    button.append(position, title, element("span", score, "number"));
    button.addEventListener("click", () => {
      selected = row;
      for (const item of results.querySelectorAll("button")) {
        item.setAttribute("aria-pressed", String(item === button));
      }
      showDetail(row);
    });
    li.append(button);
    fragment.append(li);
  });
  results.replaceChildren(fragment);
  showDetail(selected);
}

workflowSearch.addEventListener("input", renderWorkflows);
complexityControl.addEventListener("change", renderWorkflows);
sortControl.addEventListener("change", renderWorkflows);
renderWorkflows();

const currency = new Intl.NumberFormat("en-IN", {
  style: "currency", currency: "INR", maximumFractionDigits: 0
});
const percent = new Intl.NumberFormat("en-IN", {
  style: "percent", maximumFractionDigits: 1
});
const roiForm = byId("roi-form");

function nonnegative(input) {
  const value = input.valueAsNumber;
  return Number.isFinite(value) ? Math.min(Number(input.max), Math.max(0, value)) : 0;
}

function updateRoi() {
  const workflows = Math.floor(nonnegative(byId("workflows")));
  const manual = nonnegative(byId("manual"));
  const assisted = nonnegative(byId("assisted"));
  const hourly = nonnegative(byId("hourly"));
  const savedPerWorkflow = Math.max(0, manual - assisted);
  const minutesSaved = workflows * savedPerWorkflow;
  const roundedMinutes = Math.round(minutesSaved);
  const hours = Math.floor(roundedMinutes / 60);
  const minutes = roundedMinutes % 60;
  byId("weekly").value = numberFormat.format(hours) + " h " + minutes + " min";
  byId("monthly").value = currency.format(minutesSaved / 60 * hourly * 52 / 12);
  byId("reduction").value = percent.format(workflows && manual ? savedPerWorkflow / manual : 0);
}

roiForm.addEventListener("input", updateRoi);
roiForm.addEventListener("reset", () => requestAnimationFrame(updateRoi));
roiForm.addEventListener("submit", (event) => event.preventDefault());
updateRoi();

const MISSING_REPORT = "Не удалось загрузить данные отчёта.";
const MISSING_SCENARIO = "Для этого числа смены нет готового сценария.";

const state = {
  report: null,
  monthId: "august",
  lens: "warm",
  managers: "7",
  contractor: false,
};

const fallback = document.querySelector("#fallback");
const reportNode = document.querySelector("#report");
const advice = document.querySelector("#advice");

function showFallback(text) {
  fallback.hidden = false;
  fallback.textContent = text;
  reportNode.hidden = true;
}

function month() {
  return state.report.months.find((item) => item.id === state.monthId) || null;
}

function loadKey() {
  if (state.contractor) {
    return state.report.slider.contractor;
  }
  return state.managers;
}

function setPressed(selector, attribute, value) {
  document.querySelectorAll(selector).forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset[attribute] === value));
  });
}

function renderBars() {
  const root = document.querySelector("#bars");
  root.replaceChildren();
  state.report.months.forEach((item) => {
    const row = document.createElement("div");
    row.className = "bar-row";
    row.dataset.month = item.id;
    if (item.id === state.monthId) {
      row.classList.add("is-selected");
    }
    const label = document.createElement("span");
    label.className = "bar-label";
    label.textContent = item.label;
    const track = document.createElement("span");
    track.className = "bar-track";
    const fill = document.createElement("span");
    fill.className = "bar-fill";
    fill.style.width = item.bar_percent;
    track.append(fill);
    const value = document.createElement("span");
    value.className = "bar-value";
    value.textContent = item.warm;
    row.append(label, track, value);
    root.append(row);
  });
}

function renderMonth() {
  const current = month();
  if (!current) {
    showFallback(MISSING_REPORT);
    return;
  }
  document.querySelector("#metric-warm").textContent = current.warm;
  document.querySelector("#metric-hot").textContent = current.hot;
  document.querySelector("#metric-hours").textContent = current.hours;
  document.querySelector("#metric-shift").textContent = current.on_shift;
  document.querySelector("#metric-ratio").textContent = current.hot_per_warm;
  setPressed("button[data-month]", "month", state.monthId);
  document.querySelectorAll(".bar-row").forEach((row) => {
    row.classList.toggle("is-selected", row.dataset.month === state.monthId);
  });
  renderFunnel();
  renderLoad();
}

function renderFunnel() {
  const current = month();
  const funnel = current.funnel[state.lens];
  if (!funnel) {
    showFallback(MISSING_REPORT);
    return;
  }
  document.querySelectorAll(".funnel li").forEach((item) => {
    const stage = item.dataset.stage;
    item.querySelector(".funnel-count").textContent = funnel[`${stage}_count`];
    item.querySelector(".funnel-fill").style.width = funnel[`${stage}_width`];
    item.querySelector(".funnel-rate").textContent = `${funnel[`${stage}_rate`]} из 100`;
  });
  setPressed("button[data-lens]", "lens", state.lens);
}

function renderLoad() {
  const current = month();
  const key = loadKey();
  const load = current.loads[key];
  const label = document.querySelector("#manager-label");
  const status = document.querySelector("#load-status");
  label.textContent = key;
  const slider = document.querySelector("#managers");
  slider.value = state.contractor ? "9" : state.managers;
  document.querySelector("#contractor-shift").setAttribute("aria-pressed", String(state.contractor));
  if (!load) {
    document.querySelector("#load-hours").textContent = "—";
    status.textContent = MISSING_SCENARIO;
    status.dataset.status = "";
    return;
  }
  document.querySelector("#load-hours").textContent = load.hours;
  status.textContent = load.status;
  status.dataset.status = load.status;
}

function renderStatic(report) {
  const decision = report.decision;
  document.querySelector("#decision-title").textContent = decision.title;
  document.querySelector("#decision-lead").textContent =
    `В смене нужно ${decision.on_shift_need} человека, на график ставим ${decision.on_shift_scheduled}. ` +
    `База 5/2 — ${decision.base_5_2}, с резервом — ${decision.reserve}.`;
  document.querySelector("#figure-shift").textContent = decision.on_shift_scheduled;
  document.querySelector("#figure-base").textContent = decision.base_5_2;
  document.querySelector("#figure-reserve").textContent = decision.reserve;
  document.querySelector("#evening-share").textContent = `${report.evening.share}%`;
  document.querySelector("#evening-window").textContent = report.evening.window;
  document.querySelector("#evening-days").textContent = report.evening.days;
  document.querySelector("#speed-touch").textContent = report.speed.first_touch;
  document.querySelector("#speed-15").textContent = report.speed.within_15_min;
  document.querySelector("#speed-3h").textContent = report.speed.within_3_hours;
  document.querySelector("#speed-auto").textContent = report.speed.automation;
  document.querySelector("#staff-six").textContent = decision.six_shifts;
  document.querySelector("#staff-base").textContent = decision.base_5_2;
  document.querySelector("#staff-reserve").textContent = decision.reserve;
  document.querySelector("#launch-note").textContent =
    `Средний запуск ${report.launch.average_contacts} контактов — около ${report.launch.average_on_shift} в смене. ` +
    `Пик ${report.launch.peak_contacts} — около ${report.launch.peak_on_shift}. ` +
    `Это ${report.evening.peak_days} дня и в резерв ${decision.reserve} не входит.`;
  document.querySelector("#contractor-staff").textContent = report.contractor.staff;
  document.querySelector("#contractor-shift-value").textContent = report.contractor.on_shift;
  document.querySelector("#contractor-calls").textContent = report.contractor.calls;
  document.querySelector("#contractor-messages").textContent = report.contractor.messages;
  document.querySelector("#contractor-phone").textContent = report.contractor.phone_minutes;
  document.querySelector("#contractor-activity").textContent = report.contractor.activity;
  document.querySelector("#contractor-shift").textContent = `${report.slider.contractor}, как у подрядчика`;
  document.querySelector("#advice-text").textContent = report.recommendation;
  const slider = document.querySelector("#managers");
  slider.min = String(report.slider.min);
  slider.max = String(report.slider.max);
}

function bind() {
  document.querySelectorAll("button[data-month]").forEach((button) => {
    button.addEventListener("click", () => {
      state.monthId = button.dataset.month;
      renderMonth();
    });
  });
  document.querySelectorAll("button[data-lens]").forEach((button) => {
    button.addEventListener("click", () => {
      state.lens = button.dataset.lens;
      renderFunnel();
    });
  });
  document.querySelector("#managers").addEventListener("input", (event) => {
    state.contractor = false;
    state.managers = event.target.value;
    renderLoad();
  });
  document.querySelector("#contractor-shift").addEventListener("click", () => {
    state.contractor = true;
    renderLoad();
  });
  document.querySelector("#show-advice").addEventListener("click", () => {
    advice.showModal();
  });
  document.querySelector("#close-advice").addEventListener("click", () => {
    advice.close();
  });
}

async function start() {
  try {
    const response = await fetch("report.json");
    if (!response.ok) {
      throw new Error("report");
    }
    const report = await response.json();
    if (!report.decision || !report.months) {
      throw new Error("shape");
    }
    state.report = report;
    state.monthId = report.default_month;
    renderStatic(report);
    renderBars();
    renderMonth();
    bind();
    fallback.hidden = true;
    reportNode.hidden = false;
  } catch {
    showFallback(MISSING_REPORT);
  }
}

start();

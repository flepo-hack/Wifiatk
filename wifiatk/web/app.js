/* WifiATK dashboard - no frameworks, no external requests. */

const I18N = {
  en: {
    tagline: "WPS audit console for Termux",
    safety_title: "Authorized use only.",
    safety_body: "Scan and attack only networks you own or have written permission to test.",
    status_title: "Environment",
    refresh: "Refresh",
    root: "Root",
    interface: "Interface",
    engine: "WPS backend",
    python: "Socket",
    terms: "Terms",
    choose_iface: "Wireless interface",
    target_title: "Target",
    none: "none",
    target_empty: "Pick a network from the scan table.",
    mode: "Attack mode",
    mode_pixie: "Pixie Dust",
    mode_pixie_desc: "WPS exchange via wpa_supplicant + pixiewps. No monitor mode.",
    mode_brute: "PIN attempt",
    mode_brute_desc: "Try default and MAC-derived PINs with wpa_supplicant.",
    mode_pbc: "PBC",
    mode_pbc_desc: "Press the router's WPS button when prompted.",
    mode_auto: "Auto sweep",
    mode_auto_desc: "Try default PINs on every WPS network.",
    opt_report: "HTML report",
    opt_check: "Check vulnerability",
    opt_signal: "Signal analysis",
    opt_mac: "Change MAC",
    opt_force: "Pixie force",
    opt_locks: "Ignore locks",
    confirm_label: "Confirm authorization: type the SSID or OWN",
    preview: "Preview command",
    run: "Run attack",
    run_note: "The WPS backend runs locally. Stop it with Ctrl+C in the terminal.",
    scan_title: "Nearby networks",
    wps_only: "WPS only",
    scan: "Scan",
    ssid: "SSID",
    bssid: "BSSID",
    ch: "Ch",
    signal: "Signal",
    wps: "WPS",
    lock: "Lock",
    security: "Security",
    device: "Device",
    action: "Action",
    scan_empty: "No scan yet. Press Scan.",
    console_title: "Live output",
    idle: "idle",
    clear: "Clear",
    reports_title: "Results",
    tab_reports: "Reports",
    tab_cracked: "Cracked",
    tab_sessions: "Sessions",
    footer_local: "Local only. No telemetry.",
    terms_title: "Authorized use",
    terms_body: "WifiATK audits WPS settings on networks you own or are authorized to test. Unauthorized access is a crime.",
    terms_confirm: "Type OWN to confirm you have permission",
    cancel: "Cancel",
    accept: "Accept",
    help_title: "Guide",
    close: "Close",
    status_ready: "ready",
    status_no_root: "no root",
    demo: "demo",
    root_yes: "available",
    root_no: "missing",
    terms_yes: "accepted",
    terms_no: "not accepted",
    engine_ok: "ready",
    engine_missing: "not available",
    iface_none: "none",
    scanning: "Scanning...",
    scan_failed: "Scan failed",
    found: "{count} networks, {wps} WPS",
    no_wps: "No WPS networks found.",
    no_networks: "No networks found.",
    hidden: "(hidden)",
    target_selected: "selected",
    select: "Select",
    select_target: "Pick a network from the table.",
    no_target: "Pick a target first.",
    confirm_mismatch: "Confirmation does not match. Type the SSID or OWN.",
    terms_required: "Accept the terms first.",
    root_required: "Root is missing. Run: wifiatk root web",
    attack_started: "Attack running...",
    attack_done: "Finished.",
    attack_failed: "The run failed.",
    busy: "Another run is already running.",
    preview_ready: "Command:",
    reports_empty: "No reports yet. Run an attack with the report option.",
    cracked_empty: "No cracked networks yet.",
    sessions_empty: "No saved sessions.",
    col_file: "File",
    col_size: "Size",
    col_date: "Date",
    col_attempts: "Attempts",
    col_updated: "Updated",
    col_pin: "WPS PIN",
    col_psk: "WPA PSK",
    copy_path: "Copy path",
    copied: "Copied.",
    job_running: "running",
    job_done: "done",
    job_error: "error",
    console_ready: "WifiATK ready.",
    wps_none: "This network has no WPS. Choose a WPS target.",
    wps_locked: "WPS is locked. Wait or use the lock delay.",
    open: "open",
    locked: "locked",
    yes: "yes",
    no: "no",
    target_auto: "All WPS networks",
    select_wps: "Show only WPS networks",
    no_engine: "WPS backend not available. Run: wifiatk doctor --fix",
    copied_command: "Command copied.",
    saved: "Saved.",
    no_token: "Missing session token. Reopen the URL printed by wifiatk web.",
  },
  fi: {
    tagline: "WPS-auditointi Termuxissa",
    safety_title: "Vain luvalliseen käyttöön.",
    safety_body: "Skannaa ja testaa vain verkkoja, jotka omistat tai joiden testaamiseen sinulla on lupa.",
    status_title: "Ympäristö",
    refresh: "Päivitä",
    root: "Root",
    interface: "Liittymä",
    engine: "WPS-tausta",
    python: "Socket",
    terms: "Ehdot",
    choose_iface: "Verkkoliittymä",
    target_title: "Kohde",
    none: "ei mitään",
    target_empty: "Valitse verkko skannaustaulukosta.",
    mode: "Hyökkäystapa",
    mode_pixie: "Pixie Dust",
    mode_pixie_desc: "WPS-kättely wpa_supplicantilla + pixiewps. Ei monitor-tilaa.",
    mode_brute: "PIN-yritys",
    mode_brute_desc: "Kokeile oletus- ja MAC-pohjaisia PINejä wpa_supplicantilla.",
    mode_pbc: "PBC",
    mode_pbc_desc: "Paina reitittimen WPS-painiketta, kun pyydetään.",
    mode_auto: "Auto-kiertue",
    mode_auto_desc: "Kokeile oletus-PINejä kaikkiin WPS-verkkoihin.",
    opt_report: "HTML-raportti",
    opt_check: "Tarkista haavoittuvuus",
    opt_signal: "Signaalianalyysi",
    opt_mac: "Vaihda MAC",
    opt_force: "Pixie force",
    opt_locks: "Ohita lukot",
    confirm_label: "Vahvista lupa: kirjoita SSID tai OWN",
    preview: "Esikatsele komento",
    run: "Aja hyökkäys",
    run_note: "WPS-tausta ajetaan paikallisesti. Pysäytä se terminaalissa Ctrl+C:llä.",
    scan_title: "Lähellä olevat verkot",
    wps_only: "Vain WPS",
    scan: "Skannaa",
    ssid: "SSID",
    bssid: "BSSID",
    ch: "Kanava",
    signal: "Signaali",
    wps: "WPS",
    lock: "Lukko",
    security: "Suojaus",
    device: "Laite",
    action: "Toiminto",
    scan_empty: "Ei skannausta. Paina Skannaa.",
    console_title: "Reaaliaikainen tuloste",
    idle: "valmis",
    clear: "Tyhjennä",
    reports_title: "Tulokset",
    tab_reports: "Raportit",
    tab_cracked: "Murretut",
    tab_sessions: "Istunnot",
    footer_local: "Vain paikallisesti. Ei telemetriaa.",
    terms_title: "Luvallinen käyttö",
    terms_body: "WifiATK auditoi WPS-asetuksia verkoissa, jotka omistat tai joiden testaamiseen sinulla on lupa. Luvaton käyttö on rikos.",
    terms_confirm: "Kirjoita OWN vahvistaaksesi luvan",
    cancel: "Peruuta",
    accept: "Hyväksy",
    help_title: "Opas",
    close: "Sulje",
    status_ready: "valmis",
    status_no_root: "ei rootia",
    demo: "demo",
    root_yes: "käytettävissä",
    root_no: "puuttuu",
    terms_yes: "hyväksytty",
    terms_no: "ei hyväksytty",
    engine_ok: "valmis",
    engine_missing: "ei käytettävissä",
    iface_none: "ei mitään",
    scanning: "Skannataan...",
    scan_failed: "Skannaus epäonnistui",
    found: "{count} verkkoa, {wps} WPS",
    no_wps: "Ei WPS-verkkoja.",
    no_networks: "Ei verkkoja.",
    hidden: "(piilotettu)",
    target_selected: "valittu",
    select: "Valitse",
    select_target: "Valitse verkko taulukosta.",
    no_target: "Valitse kohde ensin.",
    confirm_mismatch: "Vahvistus ei vastaa SSID:tä. Kirjoita SSID tai OWN.",
    terms_required: "Hyväksy käyttöehdot ensin.",
    root_required: "Root puuttuu. Aja: wifiatk root web",
    attack_started: "Hyökkäys käynnissä...",
    attack_done: "Valmis.",
    attack_failed: "Ajo epäonnistui.",
    busy: "Toinen ajo on jo käynnissä.",
    preview_ready: "Komento:",
    reports_empty: "Ei raportteja. Aja hyökkäys raporttivalinnalla.",
    cracked_empty: "Ei murrettuja verkkoja.",
    sessions_empty: "Ei tallennettuja istuntoja.",
    col_file: "Tiedosto",
    col_size: "Koko",
    col_date: "Päivä",
    col_attempts: "Yritykset",
    col_updated: "Päivitetty",
    col_pin: "WPS PIN",
    col_psk: "WPA PSK",
    copy_path: "Kopioi polku",
    copied: "Kopioitu.",
    job_running: "käynnissä",
    job_done: "valmis",
    job_error: "virhe",
    console_ready: "WifiATK valmis.",
    wps_none: "Verkossa ei ole WPS:ää. Valitse WPS-kohde.",
    wps_locked: "WPS on lukittu. Odota tai käytä lock delay -asetusta.",
    open: "auki",
    locked: "lukittu",
    yes: "kyllä",
    no: "ei",
    target_auto: "Kaikki WPS-verkot",
    select_wps: "Näytä vain WPS-verkot",
    no_engine: "WPS-tausta ei ole käytettävissä. Aja: wifiatk doctor --fix",
    copied_command: "Komento kopioitu.",
    saved: "Tallennettu.",
    no_token: "Istuntotoken puuttuu. Avaa uudelleen wifiatk web -komennon tulostama osoite.",
  },
};

const state = {
  token: "",
  lang: "en",
  status: null,
  networks: [],
  selected: null,
  reports: { reports: [], sessions: [], cracked: [] },
  help: [],
  tab: "reports",
  scanSummary: null,
  source: null,
  jobRunning: false,
  pendingAttack: null,
  toastTimer: null,
};

const $ = (id) => document.getElementById(id);

function t(key, vars) {
  const table = I18N[state.lang] || I18N.en;
  let text = table[key] || I18N.en[key] || key;
  if (vars) {
    Object.keys(vars).forEach((name) => {
      text = text.replace(new RegExp("\\{" + name + "\\}", "g"), String(vars[name]));
    });
  }
  return text;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

async function api(path, options = {}) {
  const headers = Object.assign({ "X-WifiATK-Token": state.token }, options.headers || {});
  const response = await fetch(path, Object.assign({}, options, { headers }));
  const text = await response.text();
  let data = {};
  try {
    data = text ? JSON.parse(text) : {};
  } catch (_err) {
    data = { raw: text };
  }
  if (!response.ok) {
    const error = new Error(data.error || response.statusText);
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}

function showToast(message, kind = "") {
  const toast = $("toast");
  toast.textContent = message;
  toast.className = "show" + (kind ? " " + kind : "");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => {
    toast.className = "";
  }, 3600);
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
  } catch (_err) {
    const area = document.createElement("textarea");
    area.value = text;
    document.body.appendChild(area);
    area.select();
    try {
      document.execCommand("copy");
    } catch (_err2) {
      /* ignore */
    }
    area.remove();
  }
  showToast(t("copied"), "ok");
}

function applyLang() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    node.textContent = t(node.dataset.i18n);
  });
  $("lang-toggle").textContent = state.lang === "fi" ? "EN" : "FI";
  renderStatus();
  renderScan();
  renderTarget();
  renderReports();
  renderHelpNav();
  renderScanNote();
}

async function refreshStatus() {
  try {
    const data = await api("/api/status");
    state.status = data;
    if (data.lang && data.lang !== state.lang) {
      state.lang = data.lang;
      applyLang();
    }
    renderStatus();
    $("version").textContent = data.version || "?";
  } catch (err) {
    showToast(err.message, "error");
  }
}

function renderStatus() {
  const data = state.status;
  if (!data) return;
  const pill = $("status-pill");
  const text = $("status-text");
  pill.className = "pill";
  if (data.demo) {
    pill.classList.add("demo");
    text.textContent = t("demo");
  } else if (data.root) {
    pill.classList.add("ok");
    text.textContent = t("status_ready");
  } else {
    pill.classList.add("fail");
    text.textContent = t("status_no_root");
  }

  const root = $("kv-root");
  root.textContent = data.root ? t("root_yes") : t("root_no");
  root.className = data.root ? "ok" : "fail";

  const iface = $("kv-iface");
  iface.textContent = data.iface || t("iface_none");
  iface.className = data.iface ? "" : "warn";

  const engine = $("kv-engine");
  const engineOk = data.engine && data.engine.ok;
  engine.textContent = engineOk ? (data.engine.version || "ready") : t("engine_missing");
  engine.className = engineOk ? "ok" : "fail";

  const python = $("kv-python");
  python.textContent = (data.engine && data.engine.dir) || "?";
  python.className = engineOk ? "ok" : "warn";

  const terms = $("kv-terms");
  terms.textContent = data.terms_accepted ? t("terms_yes") : t("terms_no");
  terms.className = data.terms_accepted ? "ok" : "warn";

  const select = $("iface-select");
  const previous = select.value || data.iface || "";
  const names = (data.interfaces && data.interfaces.length ? data.interfaces : []).slice();
  if (!names.length && data.demo) names.push("wlan0");
  select.innerHTML = "";
  if (!names.length) {
    const option = el("option", "", t("iface_none"));
    option.value = "";
    select.appendChild(option);
  } else {
    names.forEach((name) => {
      const option = el("option", "", name);
      option.value = name;
      select.appendChild(option);
    });
    select.value = names.includes(previous) ? previous : names[0];
  }
}

function signalNode(dbm) {
  const wrap = el("span", "signal");
  let level = 0;
  if (dbm >= -50) level = 5;
  else if (dbm >= -60) level = 4;
  else if (dbm >= -70) level = 3;
  else if (dbm >= -80) level = 2;
  else if (dbm < 0) level = 1;
  for (let i = 0; i < 5; i += 1) {
    wrap.appendChild(el("span", "bar" + (i < level ? " on" : "")));
  }
  wrap.appendChild(el("span", "dbm", dbm ? dbm + " dBm" : "?"));
  return wrap;
}

function wpsTag(net) {
  if (!net.wps) return el("span", "tag", t("no"));
  if (net.wps_locked === true) return el("span", "tag bad", t("locked"));
  if (net.wps_locked === false) return el("span", "tag good", t("open"));
  return el("span", "tag warn", t("yes"));
}

function lockTag(net) {
  if (net.wps_locked === true) return el("span", "tag bad", t("locked"));
  if (net.wps_locked === false) return el("span", "tag good", t("open"));
  return el("span", "tag", "-");
}

function renderScan() {
  const body = $("scan-body");
  if (!body) return;
  const onlyWps = $("wps-only").checked;
  const networks = state.networks.filter((net) => (onlyWps ? net.wps : true));
  body.innerHTML = "";
  if (!networks.length) {
    const row = el("tr");
    const cell = el("td", "empty", state.networks.length ? t("no_wps") : t("scan_empty"));
    cell.colSpan = 10;
    row.appendChild(cell);
    body.appendChild(row);
    return;
  }
  networks.forEach((net, index) => {
    const row = el("tr");
    if (state.selected && state.selected.bssid === net.bssid) row.classList.add("selected");
    row.appendChild(el("td", "mono", String(index + 1)));
    row.appendChild(el("td", "ssid", net.ssid || t("hidden")));
    row.appendChild(el("td", "mono", net.bssid));
    row.appendChild(el("td", "mono", net.channel ? String(net.channel) : "?"));
    const signal = el("td");
    signal.appendChild(signalNode(net.signal));
    row.appendChild(signal);
    const wps = el("td");
    wps.appendChild(wpsTag(net));
    row.appendChild(wps);
    const lock = el("td");
    lock.appendChild(lockTag(net));
    row.appendChild(lock);
    row.appendChild(el("td", "mono", net.security || "?"));
    row.appendChild(el("td", "mono", net.device_name || net.model || net.manufacturer || "-"));
    const action = el("td");
    const button = el("button", "btn ghost row-target", t("select"));
    button.type = "button";
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      selectTarget(net);
    });
    action.appendChild(button);
    row.appendChild(action);
    row.addEventListener("click", () => selectTarget(net));
    body.appendChild(row);
  });
}

function selectTarget(net) {
  if (!net.wps) {
    showToast(t("wps_none"), "error");
    return;
  }
  state.selected = net;
  renderTarget();
  renderScan();
  if (net.wps_locked === true) showToast(t("wps_locked"), "error");
}

function renderTarget() {
  const net = state.selected;
  const empty = $("target-empty");
  const details = $("target-details");
  const badge = $("target-badge");
  if (!net) {
    empty.hidden = false;
    details.hidden = true;
    badge.textContent = t("none");
    badge.className = "badge muted";
    return;
  }
  empty.hidden = true;
  details.hidden = false;
  $("target-ssid").textContent = net.ssid || t("hidden");
  $("target-meta").textContent = [
    net.bssid,
    "ch " + (net.channel || "?"),
    net.signal ? net.signal + " dBm" : "?",
    net.security || "?",
    net.wps ? "WPS" : "no WPS",
  ].join(" · ");
  badge.textContent = net.wps ? t("target_selected") : "no WPS";
  badge.className = "badge " + (net.wps ? "good" : "warn");
  const input = $("confirm-input");
  if (input) input.placeholder = net.ssid || "OWN";
}

async function scan() {
  const button = $("scan-btn");
  button.disabled = true;
  const original = button.textContent;
  button.textContent = t("scanning");
  $("scan-note").textContent = "";
  try {
    const iface = $("iface-select").value;
    const data = await api("/api/scan?iface=" + encodeURIComponent(iface));
    state.networks = data.networks || [];
    renderScan();
    const wps = state.networks.filter((net) => net.wps).length;
    state.scanSummary = { count: state.networks.length, wps, source: data.source || "iw", demo: Boolean(data.demo) };
    renderScanNote();
    if (!state.networks.length) showToast(t("no_networks"), "error");
    else if (!wps) showToast(t("no_wps"), "error");
  } catch (err) {
    showToast(t("scan_failed") + ": " + err.message, "error");
  } finally {
    button.disabled = false;
    button.textContent = original;
  }
}

function renderScanNote() {
  const note = $("scan-note");
  if (!note) return;
  if (!state.scanSummary) {
    note.textContent = "";
    return;
  }
  const summary = state.scanSummary;
  note.textContent = (summary.demo ? t("demo") : summary.source) + " · " + t("found", { count: summary.count, wps: summary.wps });
}

function attackOptions() {
  return {
    html_report: $("opt-report").checked,
    check_vuln: $("opt-check").checked,
    signal_analysis: $("opt-signal").checked,
    mac_changer: $("opt-mac").checked,
    pixie_force: $("opt-force").checked,
    ignore_locks: $("opt-locks").checked,
  };
}

function openConsole() {
  const panel = $("console-panel");
  if (panel && panel.scrollIntoView) panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function clearConsole() {
  $("console").innerHTML = "";
}

function appendConsole(line) {
  const consoleNode = $("console");
  const span = el("span", "line");
  const text = String(line);
  if (text.startsWith("[X]") || text.startsWith("[!]")) span.classList.add("err");
  else if (text.startsWith("[+]") || text.startsWith("[OK]")) span.classList.add("ok");
  else if (text.startsWith("[i]") || text.startsWith("[DEMO]")) span.classList.add("info");
  else if (text.startsWith("#")) span.classList.add("dim");
  span.textContent = text;
  consoleNode.appendChild(span);
  consoleNode.scrollTop = consoleNode.scrollHeight;
}

function setJobState(status) {
  const badge = $("job-state");
  const labels = { running: t("job_running"), done: t("job_done"), error: t("job_error"), idle: t("idle") };
  badge.textContent = labels[status] || status;
  badge.className = "badge " + (status === "done" ? "good" : status === "error" ? "bad" : status === "running" ? "warn" : "muted");
}

function setButtons(disabled) {
  $("run-btn").disabled = disabled;
  $("preview-btn").disabled = disabled;
}

async function runAttack(dryRun) {
  if (state.jobRunning) {
    showToast(t("busy"), "error");
    return;
  }
  const modeNode = document.querySelector('input[name="mode"]:checked');
  const mode = modeNode ? modeNode.value : "brute";
  const net = state.selected;
  if (mode !== "auto" && !net) {
    showToast(t("no_target"), "error");
    return;
  }
  const confirmInput = $("confirm-input");
  const confirm = confirmInput.value.trim();
  if (!confirm) {
    showToast(t("confirm_label"), "error");
    confirmInput.focus();
    return;
  }
  const payload = {
    iface: $("iface-select").value,
    bssid: mode === "auto" ? "" : net.bssid,
    ssid: mode === "auto" ? t("target_auto") : net.ssid || "",
    mode,
    confirm,
    options: attackOptions(),
    dry_run: Boolean(dryRun),
  };
  try {
    const data = await api("/api/attack", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (data.dry_run) {
      openConsole();
      clearConsole();
      appendConsole("[i] " + t("preview_ready"));
      appendConsole(data.command);
      copyText(data.command);
      showToast(t("copied_command"), "ok");
      return;
    }
    openConsole();
    clearConsole();
    appendConsole("[i] " + t("attack_started"));
    state.jobRunning = true;
    setButtons(true);
    setJobState("running");
    connectStream(data.job_id);
  } catch (err) {
    if (err.status === 403 && err.data && err.data.code === "terms_required") {
      openTerms(() => runAttack(dryRun));
      return;
    }
    if (err.status === 403 && err.data && err.data.code === "root_required") {
      showToast(t("root_required"), "error");
      return;
    }
    if (err.status === 409) {
      showToast(t("busy"), "error");
      return;
    }
    if (err.status === 503) {
      showToast(t("no_engine"), "error");
      return;
    }
    showToast(err.message, "error");
  }
}

function connectStream(jobId) {
  if (state.source) state.source.close();
  const url = "/api/jobs/" + encodeURIComponent(jobId) + "/stream?token=" + encodeURIComponent(state.token);
  const source = new EventSource(url);
  state.source = source;
  source.onmessage = (event) => {
    try {
      appendConsole(JSON.parse(event.data));
    } catch (_err) {
      appendConsole(event.data);
    }
  };
  source.addEventListener("done", (event) => {
    let data = {};
    try {
      data = JSON.parse(event.data);
    } catch (_err) {
      data = {};
    }
    source.close();
    state.source = null;
    state.jobRunning = false;
    setButtons(false);
    setJobState(data.status === "done" ? "done" : "error");
    if (data.status === "done") {
      appendConsole("[OK] " + t("attack_done"));
      showToast(t("attack_done"), "ok");
    } else {
      appendConsole("[X] " + t("attack_failed"));
      showToast(t("attack_failed"), "error");
    }
    loadReports();
  });
  source.onerror = () => {
    source.close();
    state.source = null;
    state.jobRunning = false;
    setButtons(false);
    setJobState("error");
  };
}

async function loadReports() {
  try {
    state.reports = await api("/api/reports");
    renderReports();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function emptyBlock(message) {
  return el("div", "empty", message);
}

function tableFor(headers, rows, withCopy) {
  const wrap = el("div", "table-wrap");
  const table = el("table");
  const thead = el("thead");
  const headRow = el("tr");
  headers.forEach((header) => headRow.appendChild(el("th", "", header)));
  if (withCopy) headRow.appendChild(el("th", "", ""));
  thead.appendChild(headRow);
  table.appendChild(thead);
  const tbody = el("tbody");
  rows.forEach((row) => {
    const tr = el("tr");
    row.slice(0, headers.length).forEach((cell) => tr.appendChild(el("td", "", cell)));
    if (withCopy) {
      const td = el("td");
      const button = el("button", "btn ghost small", t("copy_path"));
      button.type = "button";
      button.addEventListener("click", () => copyText(row[row.length - 1]));
      td.appendChild(button);
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);
  wrap.appendChild(table);
  return wrap;
}

function renderReports() {
  const container = $("reports-content");
  if (!container) return;
  container.innerHTML = "";
  const data = state.reports || { reports: [], sessions: [], cracked: [] };
  if (state.tab === "reports") {
    if (!data.reports.length) {
      container.appendChild(emptyBlock(t("reports_empty")));
      return;
    }
    container.appendChild(
      tableFor(
        [t("col_file"), t("col_size"), t("col_date")],
        data.reports.map((item) => [item.name, item.size_human, item.date, item.path]),
        true
      )
    );
  } else if (state.tab === "cracked") {
    if (!data.cracked.length) {
      container.appendChild(emptyBlock(t("cracked_empty")));
      return;
    }
    container.appendChild(
      tableFor(
        [t("ssid"), t("bssid"), t("col_pin"), t("col_psk"), t("col_date")],
        data.cracked.map((item) => [item.essid || "-", item.bssid || "-", item.pin || "-", item.psk || "-", item.date || "-"]),
        false
      )
    );
  } else {
    if (!data.sessions.length) {
      container.appendChild(emptyBlock(t("sessions_empty")));
      return;
    }
    container.appendChild(
      tableFor(
        [t("bssid"), t("col_attempts"), t("col_updated"), t("col_file")],
        data.sessions.map((item) => [item.bssid || "-", String(item.attempts || "?"), item.updated || "-", item.name || "-"]),
        false
      )
    );
  }
}

async function loadHelp() {
  try {
    const data = await api("/api/help");
    state.help = data.sections || [];
    renderHelpNav();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function renderHelpNav() {
  const nav = $("help-sections");
  if (!nav) return;
  nav.innerHTML = "";
  state.help.forEach((section, index) => {
    const button = el("button", index === 0 ? "active" : "", section.title);
    button.type = "button";
    button.addEventListener("click", () => {
      nav.querySelectorAll("button").forEach((node) => node.classList.remove("active"));
      button.classList.add("active");
      $("help-body").textContent = section.body;
    });
    nav.appendChild(button);
  });
  if (state.help.length) {
    $("help-body").textContent = state.help[0].body;
  }
}

function openHelp() {
  if (!state.help.length) loadHelp();
  const dialog = $("help-dialog");
  if (dialog.showModal) dialog.showModal();
  else dialog.setAttribute("open", "");
}

function closeHelp() {
  const dialog = $("help-dialog");
  if (dialog.close) dialog.close();
  else dialog.removeAttribute("open");
}

function openTerms(retry) {
  state.pendingAttack = retry || null;
  const dialog = $("terms-dialog");
  $("terms-input").value = "";
  if (dialog.showModal) dialog.showModal();
  else dialog.setAttribute("open", "");
  setTimeout(() => $("terms-input").focus(), 50);
}

function closeTerms() {
  const dialog = $("terms-dialog");
  if (dialog.close) dialog.close();
  else dialog.removeAttribute("open");
}

async function acceptTerms() {
  const value = $("terms-input").value.trim();
  if (!value) {
    showToast(t("terms_confirm"), "error");
    return;
  }
  try {
    await api("/api/terms/accept", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ confirm: value }),
    });
    closeTerms();
    await refreshStatus();
    const retry = state.pendingAttack;
    state.pendingAttack = null;
    if (retry) retry();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function toggleLang() {
  state.lang = state.lang === "fi" ? "en" : "fi";
  applyLang();
  try {
    await api("/api/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lang: state.lang }),
    });
  } catch (_err) {
    /* the UI language still changed locally */
  }
  await loadHelp();
}

function bind() {
  $("scan-btn").addEventListener("click", scan);
  $("refresh-status").addEventListener("click", () => {
    refreshStatus();
    loadReports();
  });
  $("wps-only").addEventListener("change", renderScan);
  $("iface-select").addEventListener("change", async (event) => {
    try {
      await api("/api/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ iface: event.target.value }),
      });
      showToast(t("saved"), "ok");
    } catch (err) {
      showToast(err.message, "error");
    }
  });
  $("run-btn").addEventListener("click", () => runAttack(false));
  $("preview-btn").addEventListener("click", () => runAttack(true));
  $("clear-console").addEventListener("click", () => {
    clearConsole();
    appendConsole("[i] " + t("console_ready"));
  });
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      state.tab = tab.dataset.tab;
      document.querySelectorAll(".tab").forEach((node) => {
        node.classList.toggle("active", node === tab);
        node.setAttribute("aria-selected", node === tab ? "true" : "false");
      });
      renderReports();
    });
  });
  $("help-open").addEventListener("click", openHelp);
  $("help-close").addEventListener("click", closeHelp);
  $("lang-toggle").addEventListener("click", toggleLang);
  $("terms-accept").addEventListener("click", acceptTerms);
  $("terms-cancel").addEventListener("click", closeTerms);
  $("terms-input").addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      acceptTerms();
    }
  });
  $("confirm-input").addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      runAttack(false);
    }
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeHelp();
      closeTerms();
    }
    if (event.ctrlKey && event.key === "Enter") {
      event.preventDefault();
      runAttack(false);
    }
  });
  window.addEventListener("beforeunload", () => {
    if (state.source) state.source.close();
  });
}

async function init() {
  const params = new URLSearchParams(window.location.search);
  const urlToken = params.get("token");
  if (urlToken) {
    sessionStorage.setItem("wifiatk_token", urlToken);
    params.delete("token");
    const clean = window.location.pathname + (params.toString() ? "?" + params.toString() : "");
    window.history.replaceState({}, "", clean);
  }
  state.token = sessionStorage.getItem("wifiatk_token") || "";
  if (!state.token) {
    showToast(t("no_token"), "error");
  }
  bind();
  clearConsole();
  appendConsole("[i] " + t("console_ready"));
  await refreshStatus();
  await loadHelp();
  await loadReports();
}

document.addEventListener("DOMContentLoaded", init);

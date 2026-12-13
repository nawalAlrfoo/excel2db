// excel2db web: runs the real Python library in the browser with Pyodide.
(() => {
  // every module that excel2db/__init__.py needs (tests/test_excel2db.py checks this list)
  const LIB_FILES = ["__init__.py", "loader.py", "schema.py", "relations.py", "review.py", "export.py", "analysis.py"];
  const BADGE_COLORS = ["#F3D86E", "#F5B8D8", "#A7B46C", "#B8C9EE", "#EDE6D6", "#F2C9A0"];

  const T = {
    en: {
      general: "General", tools: "Tools", nav_overview: "Overview", nav_tables: "Tables", nav_relations: "Relationships",
      nav_diagram: "Diagram", nav_export: "Export", lang_switch: "العربية",
      privacy: "Your file stays in your browser. Nothing is uploaded.",
      drop: "Drop an Excel or CSV file here, or click to choose", try: "Try:", nav_docs: "Docs & commands",
      hello: "Turn your Excel file into a database",
      lead_empty: "Every sheet becomes a table. excel2db finds the Primary Key of each table and the relationships between them, then writes the SQL for you.",
      lead_file: "{file} has {tables} table(s) and {rels} relationship(s). Check them, change anything that looks wrong, then export.",
      stat_tables: "Tables", stat_rel: "Relationships", stat_rows: "Rows", stat_rows_sub: "ready to insert", stat_check: "Check",
      check_ok: "OK", check_ok_sub: "plan looks good", check_bad_sub: "problems to fix",
      many_sub: "{n} many-to-many", tables_sub: "{n} with a Primary Key",
      tables: "Tables", details: "Table details", diagram: "Diagram", relations: "Relationships", export: "Export",
      no_file: "No file yet.", pick_table: "Choose a table to see its columns.",
      col: "Column", type: "Type", pk: "Primary Key", fk: "Foreign Key", rows: "rows", cols: "columns", stats: "Values",
      unique_n: "{n} unique", missing_n: "{n} empty", need_pkg: "Loading support for {ext} files…", no_ods: "Could not load support for {ext} files here. Save the file as .xlsx and try again.",
      preview: "First rows", no_pk: "no Primary Key", composite: "composite key",
      add_rel: "Add a relationship", add: "Add", remove: "Remove",
      no_rels: "No relationships found. Columns that end in _id and match another table's key are linked.",
      problems: "Fix these before exporting:", plan_ok: "Plan looks good. Ready to export.",
      dl_sql: "Download .sql", dl_db: "SQLite .db", dl_plan: "Plan .json", copy: "Copy SQL", copied: "Copied",
      loading_py: "Loading Python in your browser (first time takes a few seconds)…",
      loading_pkgs: "Loading pandas and openpyxl…", ready: "Ready. Choose an Excel file.",
      reading: "Reading {file}…", failed: "Could not read this file: {msg}", py_failed: "The library could not load: {msg}. Check your internet connection and refresh with Ctrl+F5.",
      made_by: "Made by Nawal Alrfoo",
      kind_mm: "many-to-many via {t}",
    },
    ar: {
      general: "عام", tools: "أدوات", nav_overview: "نظرة عامة", nav_tables: "الجداول", nav_relations: "العلاقات",
      nav_diagram: "المخطط", nav_export: "التصدير", lang_switch: "English",
      privacy: "ملفك يبقى في متصفحك ولا يُرفع لأي مكان.",
      drop: "اسحب ملف Excel أو CSV هنا، أو اضغط لاختياره", try: "جرّب:", nav_docs: "الشرح والأوامر",
      hello: "حوّل ملف Excel إلى قاعدة بيانات",
      lead_empty: "كل ورقة تصبح جدولاً. المكتبة تحدد Primary Key لكل جدول والعلاقات بين الجداول، ثم تكتب SQL جاهزاً.",
      lead_file: "في {file}: عدد الجداول {tables}، وعدد العلاقات {rels}. راجعها، وعدّل ما يحتاج تعديلاً، ثم صدّر.",
      stat_tables: "الجداول", stat_rel: "العلاقات", stat_rows: "الصفوف", stat_rows_sub: "جاهزة للإدخال", stat_check: "الفحص",
      check_ok: "سليم", check_ok_sub: "الخطة جاهزة", check_bad_sub: "مشاكل تحتاج تصحيحاً",
      many_sub: "{n} من نوع many-to-many", tables_sub: "{n} لها Primary Key",
      tables: "الجداول", details: "تفاصيل الجدول", diagram: "المخطط", relations: "العلاقات", export: "التصدير",
      no_file: "لم تختر ملفاً بعد.", pick_table: "اختر جدولاً لترى أعمدته.",
      col: "العمود", type: "النوع", pk: "Primary Key", fk: "Foreign Key", rows: "صف", cols: "أعمدة", stats: "القيم",
      unique_n: "{n} مختلفة", missing_n: "{n} فارغة", need_pkg: "جارٍ تحميل دعم ملفات {ext}…", no_ods: "تعذّر تحميل دعم ملفات {ext} هنا. احفظ الملف بصيغة xlsx وجرّب مرة ثانية.",
      preview: "أول الصفوف", no_pk: "بلا Primary Key", composite: "مفتاح مركّب",
      add_rel: "إضافة علاقة", add: "أضف", remove: "حذف",
      no_rels: "لا توجد علاقات. الأعمدة التي تنتهي بـ _id وتطابق مفتاح جدول آخر تُربط تلقائياً.",
      problems: "صحّح هذه قبل التصدير:", plan_ok: "الخطة سليمة وجاهزة للتصدير.",
      dl_sql: "تنزيل ‎.sql", dl_db: "قاعدة ‎.db", dl_plan: "الخطة ‎.json", copy: "نسخ SQL", copied: "تم النسخ",
      loading_py: "جارٍ تحميل Python في المتصفح (أول مرة تأخذ ثواني)…",
      loading_pkgs: "جارٍ تحميل pandas و openpyxl…", ready: "جاهز. اختر ملف Excel.",
      reading: "جارٍ قراءة {file}…", failed: "تعذّرت قراءة الملف: {msg}", py_failed: "تعذّر تحميل المكتبة: {msg}. تأكد من الإنترنت وحدّث الصفحة بـ Ctrl+F5.",
      made_by: "تصميم وتطوير نوال الرفوع",
      kind_mm: "many-to-many عبر {t}",
    },
  };

  const S = { lang: "en", plan: null, preview: null, problems: [], selected: null, dialect: "mysql", file: "", sql: "" };
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const t = (key, vars = {}) => (T[S.lang][key] ?? key).replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? "");

  // ---------- language ----------
  function setLang(lang) {
    S.lang = lang;
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
    try { localStorage.setItem("excel2db-lang", lang); } catch (e) { /* storage may be blocked */ }
    if (S.file) { $("dropText").textContent = S.file; }
    status(S.statusKey ? t(S.statusKey, S.statusVars) : "");
    render();
  }

  let statusTimer;
  function status(text, isError = false) {
    const el = $("status");
    el.textContent = text;
    el.classList.toggle("err", isError);
  }
  function setStatus(key, vars = {}, isError = false) {
    S.statusKey = key; S.statusVars = vars;
    status(t(key, vars), isError);
    clearTimeout(statusTimer);
    if (key === "ready") statusTimer = setTimeout(() => { S.statusKey = null; status(""); }, 4000);
  }

  // ---------- python ----------
  let py = null;
  let bridgeMod = null;
  const ready = (async () => {
    setStatus("loading_py");
    if (typeof loadPyodide !== "function") throw new Error("pyodide missing");
    py = await loadPyodide();
    setStatus("loading_pkgs");
    await py.loadPackage(["pandas", "sqlite3", "micropip"]);
    // openpyxl is not built into Pyodide: micropip installs it from PyPI
    await py.pyimport("micropip").install("openpyxl");
    py.FS.mkdirTree("/lib/excel2db");
    for (const name of LIB_FILES) {
      const res = await fetch(`/src/excel2db/${name}`);
      if (!res.ok) throw new Error(`could not load ${name}`);
      py.FS.writeFile(`/lib/excel2db/${name}`, await res.text());
    }
    const bridge = await (await fetch("/web/bridge.py")).text();
    py.FS.writeFile("/lib/bridge.py", bridge);
    py.runPython("import sys; sys.path.insert(0, '/lib')");
    bridgeMod = py.pyimport("bridge");
    setStatus("ready");
    return py;
  })().catch((e) => {
    console.error(e);
    const msg = String(e.message || e).trim().split("\n").filter(Boolean).pop();
    setStatus("py_failed", { msg }, true);
    throw e;
  });

  const call = (fn, ...args) => bridgeMod[fn](...args);
  const loadedExtras = new Set();

  // ---------- file handling ----------
  async function openFile(name, bytes) {
    try {
      await ready;
    } catch (e) { return; }
    const ext = (name.match(/\.[^.]+$/) || [".xlsx"])[0].toLowerCase();
    const extra = { ".xls": "xlrd", ".ods": "odfpy" }[ext];
    if (extra && !loadedExtras.has(extra)) {
      setStatus("need_pkg", { ext });
      try {
        await py.pyimport("micropip").install(extra);
        loadedExtras.add(extra);
      } catch (e) { console.error(e); setStatus("no_ods", { ext }, true); return; }
    }
    setStatus("reading", { file: name });
    try {
      // keep the real file name: a CSV file's table is named after it
      const safe = name.replace(/[\\/:*?"<>|]/g, "_");
      py.FS.mkdirTree("/tmp/up");
      const path = "/tmp/up/" + safe;
      py.FS.writeFile(path, new Uint8Array(bytes));
      const data = JSON.parse(call("analyze", path));
      S.plan = data.plan; S.preview = data.preview; S.profile = data.profile; S.file = name;
      S.selected = Object.keys(S.preview)[0] || null;
      $("dropText").textContent = name;
      S.statusKey = null; status("");
      runCheck();
    } catch (e) {
      console.error(e);
      const msg = String(e.message || e).trim().split("\n").pop();
      setStatus("failed", { msg }, true);
    }
  }

  function runCheck() {
    if (!S.plan) return;
    S.problems = JSON.parse(call("check", JSON.stringify(S.plan)));
    S.sql = S.problems.length ? "" : call("sql", JSON.stringify(S.plan), S.dialect);
    render();
  }

  // ---------- rendering ----------
  function manyToMany() {
    const out = [];
    for (const [name, info] of Object.entries(S.plan.tables)) {
      const refs = S.plan.relationships.filter((r) => r.table === name && info.primary_key.includes(r.column)).map((r) => r.references.split(".")[0]);
      if (info.primary_key.length === 2 && refs.length === 2) out.push([refs[0], refs[1], name]);
    }
    return out;
  }

  function render() {
    const has = !!S.plan;
    ["dlSql", "dlDb", "dlPlan", "copySql"].forEach((id) => { $(id).disabled = !has || S.problems.length > 0; });
    $("addForm").hidden = !has;
    if (!has) return;
    const names = Object.keys(S.plan.tables);
    const rels = S.plan.relationships;
    const mm = manyToMany();
    const rows = names.reduce((n, k) => n + (S.preview[k]?.count || 0), 0);

    $("lead").textContent = t("lead_file", { file: S.file, tables: names.length, rels: rels.length });
    $("sTables").textContent = names.length;
    $("sTablesSub").textContent = t("tables_sub", { n: names.filter((k) => S.plan.tables[k].primary_key.length).length });
    $("sRel").textContent = rels.length;
    $("sRelSub").textContent = t("many_sub", { n: mm.length });
    $("sRows").textContent = rows.toLocaleString(S.lang === "ar" ? "ar" : "en");
    $("sCheck").textContent = S.problems.length ? S.problems.length : t("check_ok");
    $("sCheckSub").textContent = S.problems.length ? t("check_bad_sub") : t("check_ok_sub");

    renderTables(names);
    renderDetails();
    renderRelations(rels, mm);
    renderProblems();
    renderDiagram(names);
    $("sqlBox").hidden = !S.sql;
    $("sqlBox").textContent = S.sql;
  }

  function renderTables(names) {
    $("tlist").innerHTML = names.map((name, i) => {
      const info = S.plan.tables[name];
      const pk = info.primary_key.length ? info.primary_key.join(", ") : t("no_pk");
      return `<li><button type="button" class="${name === S.selected ? "on" : ""}" data-table="${esc(name)}">
        <span class="tbadge" style="background:${BADGE_COLORS[i % BADGE_COLORS.length]}">${esc(name.slice(0, 2).toUpperCase())}</span>
        <span><span class="tname">${esc(name)}</span><br><span class="tmeta">${t("pk")}: ${esc(pk)}</span></span>
        <span class="tcount">${S.preview[name].count}</span></button></li>`;
    }).join("");
  }

  function renderDetails() {
    const name = S.selected;
    if (!name || !S.plan.tables[name]) { $("details").innerHTML = `<p class="empty">${t("pick_table")}</p>`; return; }
    const info = S.plan.tables[name];
    const prev = S.preview[name];
    const fkOf = (col) => S.plan.relationships.find((r) => r.table === name && r.column === col);
    const kind = info.primary_key.length > 1 ? `<span class="tag">${t("composite")}</span>` : "";
    const cols = Object.entries(info.columns).map(([col, type]) => {
      const fk = fkOf(col);
      const pr = S.profile?.[name]?.columns?.[col];
      const stat = pr ? `${t("unique_n", { n: pr.unique })}${pr.missing ? " · " + t("missing_n", { n: pr.missing }) : ""}` : "";
      return `<tr><td>${esc(col)}</td>
        <td><input type="text" value="${esc(type)}" data-type-col="${esc(col)}" aria-label="${t("type")} ${esc(col)}"></td>
        <td><input type="checkbox" ${info.primary_key.includes(col) ? "checked" : ""} data-pk-col="${esc(col)}" aria-label="${t("pk")} ${esc(col)}"></td>
        <td>${fk ? `<span class="fk" dir="ltr">→ ${esc(fk.references)}</span>` : ""}</td>
        <td class="stat">${esc(stat)}</td></tr>`;
    }).join("");
    const head = prev.columns.map((c) => `<th>${esc(c)}</th>`).join("");
    const body = prev.rows.map((r) => `<tr>${r.map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`).join("");
    $("details").innerHTML = `
      <div class="dhead"><b>${esc(name)}</b><span>${kind} <span class="tag">${prev.count} ${t("rows")}</span> <span class="tag">${prev.columns.length} ${t("cols")}</span></span></div>
      <table class="cols"><tr><th>${t("col")}</th><th>${t("type")}</th><th>${t("pk")}</th><th>${t("fk")}</th><th>${t("stats")}</th></tr>${cols}</table>
      <p class="prev-title">${t("preview")}</p>
      <div class="prev"><table><tr>${head}</tr>${body}</table></div>`;
  }

  function renderRelations(rels, mm) {
    if (!rels.length) {
      $("rlist").innerHTML = `<li class="empty">${t("no_rels")}</li>`;
    } else {
      const items = rels.map((r, i) => `<li class="rel">
          <span class="dot">⇄</span>
          <div><div class="what">${esc(r.table)}.${esc(r.column)}<br>→ ${esc(r.references)}</div>
            <select data-kind="${i}" aria-label="kind">
              ${["one-to-many", "one-to-one"].map((k) => `<option ${k === r.kind ? "selected" : ""}>${k}</option>`).join("")}
            </select></div>
          <button type="button" class="x" data-remove="${i}" title="${t("remove")}" aria-label="${t("remove")}">×</button></li>`);
      const extra = mm.map(([a, b, via]) => `<li class="rel mm"><span class="dot">✳</span>
          <div class="what">${esc(a)} ↔ ${esc(b)}<br><span style="font-family:var(--font)">${esc(t("kind_mm", { t: via }))}</span></div><span></span></li>`);
      $("rlist").innerHTML = items.concat(extra).join("");
    }
    // add-relationship selects
    const cols = [], keys = [];
    for (const [name, info] of Object.entries(S.plan.tables)) {
      Object.keys(info.columns).forEach((c) => cols.push(`${name}.${c}`));
      if (info.primary_key.length === 1) keys.push(`${name}.${info.primary_key[0]}`);
    }
    $("addFrom").innerHTML = cols.map((c) => `<option>${esc(c)}</option>`).join("");
    $("addTo").innerHTML = keys.map((c) => `<option>${esc(c)}</option>`).join("");
  }

  function renderProblems() {
    const box = $("problems");
    box.hidden = false;
    box.classList.toggle("ok", !S.problems.length);
    box.innerHTML = S.problems.length
      ? `<b>${t("problems")}</b><ul>${S.problems.map((p) => `<li class="mono" dir="ltr">${esc(p)}</li>`).join("")}</ul>`
      : `<b>${t("plan_ok")}</b>`;
  }

  // ---------- diagram ----------
  function renderDiagram(names) {
    const W = 210, ROW = 22, HEAD = 34, GAP_X = 70, GAP_Y = 40, PAD = 10;
    const perRow = Math.max(1, Math.min(names.length, Math.floor(($("diagramBox").clientWidth - 36 + GAP_X) / (W + GAP_X)) || 3));
    const boxes = {};
    let y = PAD, maxW = 0;
    for (let i = 0; i < names.length; i += perRow) {
      const line = names.slice(i, i + perRow);
      let rowH = 0;
      line.forEach((name, j) => {
        const cols = Object.keys(S.plan.tables[name].columns);
        const h = HEAD + cols.length * ROW + 8;
        boxes[name] = { x: PAD + j * (W + GAP_X), y, h, cols, idx: names.indexOf(name) };
        rowH = Math.max(rowH, h);
        maxW = Math.max(maxW, PAD + (j + 1) * (W + GAP_X) - GAP_X + PAD);
      });
      y += rowH + GAP_Y;
    }
    const H = y - GAP_Y + PAD;
    const colY = (b, col) => b.y + HEAD + b.cols.indexOf(col) * ROW + ROW / 2 + 2;
    let links = "";
    S.plan.relationships.forEach((r) => {
      const a = boxes[r.table], [rt, rc] = r.references.split(".");
      const b = boxes[rt];
      if (!a || !b) return;
      const y1 = colY(a, r.column), y2 = colY(b, rc);
      const fromRight = a.x <= b.x;
      const x1 = fromRight ? a.x + W : a.x, x2 = fromRight ? b.x : b.x + W;
      const sameCol = a.x === b.x;
      const c = sameCol ? 60 : Math.max(40, Math.abs(x2 - x1) / 2);
      const ax = sameCol ? a.x + W : x1, bx = sameCol ? b.x + W : x2;
      const d = sameCol ? `M${ax},${y1} C${ax + c},${y1} ${bx + c},${y2} ${bx},${y2}` : `M${x1},${y1} C${x1 + (fromRight ? c : -c)},${y1} ${x2 + (fromRight ? -c : c)},${y2} ${x2},${y2}`;
      links += `<path d="${d}" fill="none" stroke="#161616" stroke-width="1.6" opacity=".75"/>
        <circle cx="${sameCol ? bx : x2}" cy="${y2}" r="4" fill="#161616"/>`;
    });
    let tables = "";
    for (const [name, b] of Object.entries(boxes)) {
      const info = S.plan.tables[name];
      const fks = new Set(S.plan.relationships.filter((r) => r.table === name).map((r) => r.column));
      const color = BADGE_COLORS[b.idx % BADGE_COLORS.length];
      tables += `<g><rect x="${b.x}" y="${b.y}" width="${W}" height="${b.h}" rx="14" fill="#FBF8F0" stroke="#d9d0bc"/>
        <path d="M${b.x},${b.y + 14} a14,14 0 0 1 14,-14 h${W - 28} a14,14 0 0 1 14,14 v${HEAD - 14} h-${W} z" fill="${color}"/>
        <text x="${b.x + 12}" y="${b.y + 22}" font-family="JetBrains Mono, Tajawal, monospace" font-size="13" font-weight="600" fill="#161616">${esc(name)}</text>`;
      b.cols.forEach((col, i) => {
        const yy = b.y + HEAD + i * ROW + 16;
        const mark = info.primary_key.includes(col) ? "PK" : fks.has(col) ? "FK" : "";
        tables += `<text x="${b.x + 12}" y="${yy}" font-family="JetBrains Mono, Tajawal, monospace" font-size="11.5" fill="#161616">${esc(col.length > 20 ? col.slice(0, 19) + "…" : col)}</text>`;
        if (mark) tables += `<text x="${b.x + W - 12}" y="${yy}" text-anchor="end" font-family="DM Sans, sans-serif" font-size="10" font-weight="700" fill="${mark === "PK" ? "#B8407D" : "#5d6a2a"}">${mark}</text>`;
      });
      tables += `</g>`;
    }
    $("diagramBox").innerHTML = `<svg dir="ltr" width="${maxW}" height="${H}" viewBox="0 0 ${maxW} ${H}" role="img" aria-label="Diagram of tables and relationships">${links}${tables}</svg>`;
  }

  // ---------- downloads ----------
  function download(name, data, type) {
    const url = URL.createObjectURL(new Blob([data], { type }));
    const a = Object.assign(document.createElement("a"), { href: url, download: name });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  const base = () => (S.file || "excel2db").replace(/\.[^.]+$/, "");

  // ---------- events ----------
  $("file").addEventListener("change", async (e) => {
    const f = e.target.files[0];
    if (f) openFile(f.name, await f.arrayBuffer());
    e.target.value = "";
  });
  const drop = $("drop");
  ["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
  drop.addEventListener("drop", async (e) => {
    const f = e.dataTransfer.files[0];
    if (f) openFile(f.name, await f.arrayBuffer());
  });
  document.querySelectorAll("[data-sample]").forEach((b) => b.addEventListener("click", async () => {
    const res = await fetch(`/web/samples/${b.dataset.sample}`);
    openFile(b.dataset.sample, await res.arrayBuffer());
  }));

  $("tlist").addEventListener("click", (e) => {
    const b = e.target.closest("[data-table]");
    if (b) { S.selected = b.dataset.table; render(); }
  });
  $("details").addEventListener("change", (e) => {
    const info = S.plan.tables[S.selected];
    if (e.target.dataset.typeCol) {
      info.columns[e.target.dataset.typeCol] = e.target.value.trim() || "VARCHAR(255)";
    } else if (e.target.dataset.pkCol) {
      const col = e.target.dataset.pkCol;
      info.primary_key = e.target.checked
        ? Object.keys(info.columns).filter((c) => c === col || info.primary_key.includes(c))
        : info.primary_key.filter((c) => c !== col);
    } else return;
    runCheck();
  });
  $("rlist").addEventListener("change", (e) => {
    if (e.target.dataset.kind) { S.plan.relationships[+e.target.dataset.kind].kind = e.target.value; runCheck(); }
  });
  $("rlist").addEventListener("click", (e) => {
    const b = e.target.closest("[data-remove]");
    if (b) { S.plan.relationships.splice(+b.dataset.remove, 1); runCheck(); }
  });
  $("addForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const [table, ...rest] = $("addFrom").value.split(".");
    const column = rest.join(".");
    const references = $("addTo").value;
    if (!table || !references || references.startsWith(table + ".")) return;
    S.plan.relationships = S.plan.relationships.filter((r) => !(r.table === table && r.column === column));
    S.plan.relationships.push({ table, column, references, kind: $("addKind").value });
    runCheck();
  });
  $("dialects").addEventListener("click", (e) => {
    const b = e.target.closest("[data-dialect]");
    if (!b) return;
    S.dialect = b.dataset.dialect;
    document.querySelectorAll("[data-dialect]").forEach((x) => x.classList.toggle("on", x === b));
    runCheck();
  });
  $("dlSql").addEventListener("click", () => download(`${base()}.sql`, S.sql, "text/plain;charset=utf-8"));
  $("dlPlan").addEventListener("click", () => download(`${base()}.plan.json`, JSON.stringify(S.plan, null, 2), "application/json"));
  $("dlDb").addEventListener("click", () => {
    const path = call("sqlite", JSON.stringify(S.plan));
    download(`${base()}.db`, py.FS.readFile(path), "application/vnd.sqlite3");
  });
  $("copySql").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(S.sql); } catch (e) { return; }
    const btn = $("copySql");
    btn.textContent = t("copied");
    setTimeout(() => { btn.textContent = t("copy"); }, 1500);
  });
  $("langBtn").addEventListener("click", () => setLang(S.lang === "en" ? "ar" : "en"));
  document.querySelectorAll(".side nav a[href^='#']").forEach((a) => a.addEventListener("click", () => {
    document.querySelectorAll(".side nav a").forEach((x) => x.classList.toggle("active", x === a));
  }));
  window.addEventListener("resize", () => { if (S.plan) renderDiagram(Object.keys(S.plan.tables)); });

  let saved = "en";
  try { saved = localStorage.getItem("excel2db-lang") || "en"; } catch (e) { /* ignore */ }
  setLang(saved === "ar" ? "ar" : "en");
})();

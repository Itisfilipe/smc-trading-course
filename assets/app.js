(() => {
  "use strict";

  const langKey = (document.documentElement.lang || "pt-BR").toLowerCase();
  const locale = langKey.startsWith("en") ? "en" : langKey.startsWith("es") ? "es" : "pt";

  const I18N = {
    pt: {
      numberFormat: "pt-BR",
      storageFull: "<strong>Espaço de salvamento cheio neste navegador. Exporte um backup JSON agora.</strong>",
      lightMode: "Modo claro",
      darkMode: "Modo escuro",
      zeroResults: "0 resultados",
      calcZero: "Nenhum contrato cabe no limite de risco.",
      calcInvalid: "Use valores positivos e risco de até 100%.",
      calcPrior: "Dados salvos iguais aos do antigo exemplo fictício. Confira os quatro campos antes de usar.",
      calcSaved: "Dados salvos neste navegador. Confira antes de usar.",
      tradeColumns: [
        ["numero", "Nº"], ["data", "Data"], ["dia_semana", "Dia"], ["mercado", "Mercado"], ["sessao", "Sessão"],
        ["tipo_dia", "Tipo de dia"], ["lado", "Lado"], ["contratos", "Contratos"], ["setup", "Setup"],
        ["confluencias", "Confluências"], ["nota_contexto", "Nota contexto"], ["tempo_execucao", "Tempo"],
        ["hora_entrada", "Hora"], ["entrada", "Entrada"], ["stop", "Stop"], ["tipo_stop", "Tipo stop"], ["alvo", "Alvo"],
        ["pre_clique", "Pré-clique / troca viés"], ["resultado_r", "R"], ["resultado_dinheiro", "Dinheiro"],
        ["desfecho", "Desfecho"], ["seguiu_plano", "Seguiu plano?"], ["erro", "Erro"], ["emocao", "Emoção"],
        ["noticia", "Notícia"], ["print_antes", "Print antes"], ["print_depois", "Print depois"],
      ],
      dayColumns: [
        ["data", "Data"], ["trades", "Trades"], ["resultado", "Resultado (R / $)"], ["tipo_dia", "Tipo de dia (prev. × real)"],
        ["emocao", "Estado emocional"], ["atitude", "Atitude"], ["hesitacoes_obs", "Hesitações / Troca de viés / Obs"],
      ],
      tradesFile: "diario_trades.csv",
      daysFile: "diario_dias.csv",
      backupPrefix: "kit_smc_backup_",
      decimalSep: ",",
      yesRegex: /^(?:s|sim|y|yes)\b/i,
      noDiscRegex: /(?:\b(?:n[aã]o|sem|no|not|without|sin)\b|\b(?:indisc|undisc))/i,
      clearDayDone: "Checklists do dia limpos!",
      clearDayLabel: "Limpar só checklists do dia",
      noStorageExport: "O armazenamento local está desativado neste navegador; não há dados salvos para exportar.",
      warnStorageExport: "Aviso: houve falha recente de espaço ao salvar; confira o arquivo exportado.",
      noStorageImport: "O armazenamento local está desativado neste navegador; não é possível importar backup.",
      invalidStructure: "estrutura inválida",
      invalidField: (k) => `campo ${k} inválido`,
      quotaExceeded: "Espaço insuficiente no navegador para importar este backup. Seus dados anteriores foram preservados.",
      invalidBackup: (msg) => "Arquivo de backup inválido: " + msg,
      eraseConfirm: "Clique de novo para apagar TUDO",
      eraseDone: "Tudo apagado",
      eraseLabel: "Apagar tudo do kit",
      copyDone: "Copiado ✓",
      copyLabel: "Copiar checklist",
      clearListDone: "Limpo ✓",
      studyOff: "Modo estudo: ocultar desfechos",
      studyOn: "Modo estudo ativo · Mostrar tudo",
      studyHint: "Esconde título, resumo, cabeçalho e toda a parte pós-entrada em M15 e M1 para testar sua leitura às cegas.",
      revealCase: "Revelar leitura e desfecho",
      hideCase: "Ocultar novamente",
      curtainLabel: "Clique para revelar o desfecho",
      maskTop: "Modo estudo · Leia M15 e M1 antes de revelar",
      maskM15: "M15 futuro oculto",
      maskM1Hdr: "2. M1 · Gráfico antes do desfecho",
      blindSuffix: "Estudo às cegas",
      expandCases: "Expandir todos",
      collapseCases: "Recolher todos",
      expandExamples: "Expandir exemplos",
      collapseExamples: "Recolher exemplos",
    },
    en: {
      numberFormat: "en-US",
      storageFull: "<strong>Browser storage is full. Export a JSON backup now.</strong>",
      lightMode: "Light mode",
      darkMode: "Dark mode",
      zeroResults: "0 results",
      calcZero: "No whole contract fits this risk budget.",
      calcInvalid: "Enter positive values and risk no greater than 100%.",
      calcPrior: "Saved values match the previous fictional example. Check all four fields before use.",
      calcSaved: "Saved in this browser. Check the values before use.",
      tradeColumns: [
        ["numero", "#"], ["data", "Date"], ["dia_semana", "Day"], ["mercado", "Market"], ["sessao", "Session"],
        ["tipo_dia", "Day type"], ["lado", "Side"], ["contratos", "Contracts"], ["setup", "Setup"],
        ["confluencias", "Confluences"], ["nota_contexto", "Context grade"], ["tempo_execucao", "Timeframe"],
        ["hora_entrada", "Entry time"], ["entrada", "Entry"], ["stop", "Stop"], ["tipo_stop", "Stop type"], ["alvo", "Target"],
        ["pre_clique", "Pre-click / bias flip"], ["resultado_r", "R"], ["resultado_dinheiro", "P&L ($)"],
        ["desfecho", "Outcome"], ["seguiu_plano", "Followed plan?"], ["erro", "Error"], ["emocao", "Emotion"],
        ["noticia", "News"], ["print_antes", "Before chart"], ["print_depois", "After chart"],
      ],
      dayColumns: [
        ["data", "Date"], ["trades", "Trades"], ["resultado", "Result (R / $)"], ["tipo_dia", "Day type (exp. × actual)"],
        ["emocao", "Emotional state"], ["atitude", "Attitude"], ["hesitacoes_obs", "Hesitations / Bias flip / Notes"],
      ],
      tradesFile: "trade_journal.csv",
      daysFile: "daily_journal.csv",
      backupPrefix: "smc_kit_backup_",
      decimalSep: ".",
      yesRegex: /^(?:y|yes|s|sim|s[ií])\b/i,
      noDiscRegex: /(?:\b(?:no|not|without|n[aã]o|sem|sin)\b|\b(?:undisc|indisc))/i,
      clearDayDone: "Daily checklists cleared!",
      clearDayLabel: "Clear daily checklists only",
      noStorageExport: "Local storage is disabled in this browser; there is no saved data to export.",
      warnStorageExport: "Warning: a recent storage error occurred while saving; please check the exported file.",
      noStorageImport: "Local storage is disabled in this browser; backup import is unavailable.",
      invalidStructure: "invalid structure",
      invalidField: (k) => `invalid ${k} field`,
      quotaExceeded: "Insufficient browser storage to import this backup. Your previous data was preserved.",
      invalidBackup: (msg) => "Invalid backup file: " + msg,
      eraseConfirm: "Click again to erase ALL",
      eraseDone: "All erased",
      eraseLabel: "Erase entire kit",
      copyDone: "Copied ✓",
      copyLabel: "Copy checklist",
      clearListDone: "Cleared ✓",
      studyOff: "Study mode: hide outcomes",
      studyOn: "Study mode on · Show all",
      studyHint: "Hides titles, notes, headers, and all post-entry M15 and M1 bars so you can read each chart blind.",
      revealCase: "Reveal read & outcome",
      hideCase: "Hide again",
      curtainLabel: "Click to reveal outcome",
      maskTop: "Study mode · Read M15 & M1 before revealing",
      maskM15: "Future M15 hidden",
      maskM1Hdr: "2. M1 · Chart before outcome",
      blindSuffix: "Blind study",
      expandCases: "Expand all",
      collapseCases: "Collapse all",
      expandExamples: "Expand examples",
      collapseExamples: "Collapse examples",
    },
    es: {
      numberFormat: "es-419",
      storageFull: "<strong>El almacenamiento del navegador está lleno. Exporta un respaldo JSON ahora.</strong>",
      lightMode: "Modo claro",
      darkMode: "Modo oscuro",
      zeroResults: "0 resultados",
      calcZero: "Ningún contrato cabe dentro del límite de riesgo.",
      calcInvalid: "Usa valores positivos y un riesgo de hasta 100%.",
      calcPrior: "Los datos guardados coinciden con el ejemplo ficticio anterior. Revisa los cuatro campos antes de usar.",
      calcSaved: "Guardado en este navegador. Revisa los valores antes de usar.",
      tradeColumns: [
        ["numero", "N.º"], ["data", "Fecha"], ["dia_semana", "Día"], ["mercado", "Mercado"], ["sessao", "Sesión"],
        ["tipo_dia", "Tipo de día"], ["lado", "Lado"], ["contratos", "Contratos"], ["setup", "Setup"],
        ["confluencias", "Confluencias"], ["nota_contexto", "Nota contexto"], ["tempo_execucao", "Temporalidad"],
        ["hora_entrada", "Hora"], ["entrada", "Entrada"], ["stop", "Stop"], ["tipo_stop", "Tipo stop"], ["alvo", "Objetivo"],
        ["pre_clique", "Pre-clic / cambio sesgo"], ["resultado_r", "R"], ["resultado_dinheiro", "Dinero"],
        ["desfecho", "Resultado"], ["seguiu_plano", "¿Siguió plan?"], ["erro", "Error"], ["emocao", "Emoción"],
        ["noticia", "Noticia"], ["print_antes", "Captura antes"], ["print_depois", "Captura después"],
      ],
      dayColumns: [
        ["data", "Fecha"], ["trades", "Trades"], ["resultado", "Resultado (R / $)"], ["tipo_dia", "Tipo de día (prev. × real)"],
        ["emocao", "Estado emocional"], ["atitude", "Actitud"], ["hesitacoes_obs", "Dudas / Cambio de sesgo / Notas"],
      ],
      tradesFile: "diario_trades.csv",
      daysFile: "diario_dias.csv",
      backupPrefix: "kit_smc_respaldo_",
      decimalSep: ".",
      yesRegex: /^(?:s|s[ií]|sim|y|yes)\b/i,
      noDiscRegex: /(?:\b(?:no|sin|not|without|n[aã]o|sem)\b|\b(?:indisc|undisc))/i,
      clearDayDone: "¡Checklists del día limpiados!",
      clearDayLabel: "Limpiar solo checklists del día",
      noStorageExport: "El almacenamiento local está desactivado en este navegador; no hay datos para exportar.",
      warnStorageExport: "Aviso: hubo un error reciente al guardar; revisa el archivo exportado.",
      noStorageImport: "El almacenamiento local está desactivado en este navegador; no es posible importar respaldos.",
      invalidStructure: "estructura inválida",
      invalidField: (k) => `campo ${k} inválido`,
      quotaExceeded: "Espacio insuficiente para importar este respaldo. Tus datos anteriores se conservaron.",
      invalidBackup: (msg) => "Archivo de respaldo inválido: " + msg,
      eraseConfirm: "Haz clic otra vez para borrar TODO",
      eraseDone: "Todo borrado",
      eraseLabel: "Borrar todo el kit",
      copyDone: "Copiado ✓",
      copyLabel: "Copiar checklist",
      clearListDone: "Limpio ✓",
      studyOff: "Modo estudio: ocultar resultados",
      studyOn: "Modo estudio activo · Mostrar todo",
      studyHint: "Oculta títulos, notas, encabezados y todo lo posterior a la entrada en M15 y M1 para practicar a ciegas.",
      revealCase: "Revelar lectura y resultado",
      hideCase: "Ocultar de nuevo",
      curtainLabel: "Clic para revelar resultado",
      maskTop: "Modo estudio · Lee M15 y M1 antes de revelar",
      maskM15: "M15 futuro oculto",
      maskM1Hdr: "2. M1 · Gráfico antes del resultado",
      blindSuffix: "Estudio a ciegas",
      expandCases: "Expandir todos",
      collapseCases: "Contraer todos",
      expandExamples: "Expandir ejemplos",
      collapseExamples: "Contraer ejemplos",
    },
  };

  const T = I18N[locale];
  const toc = document.getElementById("curso-nav");
  const article = document.querySelector("main");
  const btnMenu = document.getElementById("btn-menu");
  const navBackdrop = document.getElementById("nav-backdrop");
  const btnTop = document.getElementById("btn-top");
  const dismiss = document.getElementById("dismiss");
  const narrow = matchMedia("(max-width:900px)");

  function drawerState(open) {
    if (!toc || !article) return;
    toc.inert = narrow.matches && !open;
    article.inert = open;
    if (open && dismiss) dismiss.focus();
  }

  function setNavOpen(open) {
    document.body.classList.toggle("nav-open", open);
    if (btnMenu) btnMenu.setAttribute("aria-expanded", String(open));
    const hadFocus = toc && toc.contains(document.activeElement);
    if (navBackdrop) navBackdrop.hidden = !open;
    drawerState(open);
    if (!open && hadFocus && narrow.matches && btnMenu) btnMenu.focus();
  }

  if (btnMenu) btnMenu.addEventListener("click", () => setNavOpen(!document.body.classList.contains("nav-open")));
  if (navBackdrop) navBackdrop.addEventListener("click", () => setNavOpen(false));
  if (dismiss) dismiss.addEventListener("click", () => setNavOpen(false));
  narrow.addEventListener("change", () => setNavOpen(false));
  drawerState(false);

  if (btnTop) {
    window.addEventListener("scroll", () => { btnTop.hidden = window.scrollY < 500; }, { passive: true });
    btnTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  }

  // --- Collapsible sidebar chapters (concept chapters open by default) ---
  function expand(group, open) {
    group.hidden = !open;
    const button = group.previousElementSibling;
    if (button && button.classList.contains("branch")) {
      button.textContent = open ? "−" : "+";
      button.setAttribute("aria-expanded", String(open));
    }
  }

  if (toc) {
    const contents = [...toc.querySelectorAll(":scope > ol > li")];
    let unit = 0;
    contents.forEach((item, index) => {
      const a = item.querySelector("a");
      if (!a) return;
      const number = document.createElement("span");
      number.className = "unit-number";
      const labelNum = item.dataset.num || String(unit++).padStart(2, "0");
      number.textContent = labelNum + " ";
      a.prepend(number);

      const group = item.querySelector("ol");
      if (!group) return;
      group.id = "topics-" + index;
      const button = document.createElement("button");
      button.type = "button";
      button.className = "branch";
      button.setAttribute("aria-label", a.textContent);
      button.setAttribute("aria-controls", group.id);
      group.before(button);
      button.addEventListener("click", () => expand(group, group.hidden));
      a.addEventListener("click", () => expand(group, true));

      const hashMatch = !!location.hash && !!item.querySelector('a[href="#' + CSS.escape(location.hash.slice(1)) + '"]');
      const startOpen = item.hasAttribute("data-open") || hashMatch;
      expand(group, startOpen);
    });
  }

  // --- Active section scrollspy (opens active branch without collapsing user-opened ones) ---
  if ("IntersectionObserver" in window && toc) {
    const navLinks = [...toc.querySelectorAll('a[href^="#"]')];
    const linkById = new Map(navLinks.map(a => [a.getAttribute("href").slice(1), a]));
    const observed = [...document.querySelectorAll("h2[id], h3[id], h4[id], details[id]")].filter(el => linkById.has(el.id));
    let currentActive = null;
    const io = new IntersectionObserver(entries => {
      const visible = entries.filter(e => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
      if (!visible.length) return;
      const nextLink = linkById.get(visible[0].target.id);
      if (nextLink && nextLink !== currentActive) {
        if (currentActive) currentActive.classList.remove("active-sec");
        nextLink.classList.add("active-sec");
        currentActive = nextLink;
        const group = nextLink.closest("ol[id]");
        if (group && group.hidden && !toc.contains(document.activeElement)) {
          expand(group, true);
        }
      }
    }, { rootMargin: "-8% 0px -75% 0px" });
    observed.forEach(h => io.observe(h));
  }

  // --- Preserve current anchor when switching language ---
  if (article) {
    const headings = [...article.querySelectorAll("h2[id], h3[id], h4[id], details[id]")];
    function currentSection() {
      return headings.filter(h => h.getClientRects().length && h.getBoundingClientRect().top <= 115).pop();
    }
    const langSelect = document.getElementById("lang-select");
    if (langSelect) {
      langSelect.addEventListener("change", () => {
        const dest = langSelect.value;
        if (!dest) return;
        const current = currentSection();
        location.href = dest + (current ? "#" + current.id : "");
      });
    }
  }

  // --- Details anchor navigation ---
  function openTarget(hash, smooth = false) {
    const id = (hash || location.hash).replace(/^#/, "");
    const target = id && document.getElementById(id);
    if (!target) return;
    let openedDetails = false;
    let el = target;
    while (el) {
      if (el.tagName === "DETAILS" && !el.open) {
        el.open = true;
        openedDetails = true;
      }
      el = el.parentElement;
    }
    if (smooth || openedDetails) {
      target.scrollIntoView({ behavior: smooth ? "smooth" : "auto", block: "start" });
    }
  }

  window.addEventListener("hashchange", () => openTarget());
  document.querySelectorAll('a[href^="#"]').forEach(link => {
    link.addEventListener("click", event => {
      const href = link.getAttribute("href");
      const id = href && href.slice(1);
      const anchor = id && document.getElementById(id);
      if (!anchor) return;
      event.preventDefault();
      if (link.closest("nav")) setNavOpen(false);
      history.pushState(null, "", href);
      openTarget(href, true);
      if (anchor.matches("h2,h3,h4")) {
        anchor.tabIndex = -1;
        anchor.focus({ preventScroll: true });
      }
    });
  });

  openTarget();

  // --- Print state ---
  let prePrintDetailsState = null;
  window.addEventListener("beforeprint", () => {
    if (!prePrintDetailsState) {
      prePrintDetailsState = [...document.querySelectorAll("details.kit")].map(d => [d, d.open]);
    }
    document.querySelectorAll("details.kit").forEach(d => { d.open = true; });
  });
  window.addEventListener("afterprint", () => {
    document.body.classList.remove("print-kit");
    if (prePrintDetailsState) {
      prePrintDetailsState.forEach(([d, wasOpen]) => { d.open = wasOpen; });
      prePrintDetailsState = null;
    }
  });

  // --- LocalStorage helpers ---
  const kitPrefix = "smc-kit-";
  function storageAvailable() {
    try { localStorage.setItem(kitPrefix + "teste", "1"); localStorage.removeItem(kitPrefix + "teste"); return true; }
    catch { return false; }
  }
  const canSave = storageAvailable();
  const saveWarnEl = document.getElementById("kit-sem-salvar");
  if (!canSave && saveWarnEl) saveWarnEl.hidden = false;
  let storageWriteFailed = false;
  function save(key, value) {
    if (!canSave) return false;
    try {
      localStorage.setItem(kitPrefix + key, value);
      return true;
    } catch {
      storageWriteFailed = true;
      if (saveWarnEl) {
        saveWarnEl.hidden = false;
        saveWarnEl.innerHTML = T.storageFull;
      }
      return false;
    }
  }
  function load(key) { return canSave ? localStorage.getItem(kitPrefix + key) : null; }

  // --- Dark mode ---
  const themeBtn = document.getElementById("btn-tema");
  const ICON_MOON = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
  const ICON_SUN = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';
  function renderThemeBtn(dark) {
    if (!themeBtn) return;
    const label = dark ? T.lightMode : T.darkMode;
    themeBtn.innerHTML = `${dark ? ICON_SUN : ICON_MOON}<span class="btn-label">${label}</span>`;
    themeBtn.setAttribute("aria-label", label);
    themeBtn.title = label;
  }
  function applyTheme(dark) {
    document.body.classList.toggle("dark", dark);
    renderThemeBtn(dark);
    save("pref-dark", dark ? "1" : "0");
  }
  if (load("pref-dark") === "1") applyTheme(true);
  else renderThemeBtn(false);
  if (themeBtn) themeBtn.addEventListener("click", () => applyTheme(!document.body.classList.contains("dark")));

  // --- Internal search ---
  const searchInput = document.getElementById("curso-busca");
  const searchNav = document.getElementById("search-nav");
  const searchStatus = document.getElementById("search-status");
  let searchTimer = null;
  let searchMarks = [];
  let searchPos = -1;
  let lastQuery = "";

  function clearMarks() {
    document.querySelectorAll("mark.hit").forEach(m => {
      const parent = m.parentNode;
      parent.replaceChild(document.createTextNode(m.textContent), m);
      parent.normalize();
    });
    searchMarks = [];
    searchPos = -1;
  }
  function foldText(s) {
    return String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }
  function focusSearchHit(index) {
    if (!searchMarks.length) return;
    if (searchMarks[searchPos]) searchMarks[searchPos].classList.remove("current");
    searchPos = ((index % searchMarks.length) + searchMarks.length) % searchMarks.length;
    const mark = searchMarks[searchPos];
    mark.classList.add("current");
    let el = mark.parentElement;
    while (el) {
      if (el.tagName === "DETAILS") el.open = true;
      el = el.parentElement;
    }
    mark.scrollIntoView({ behavior: "instant", block: "center" });
    if (searchStatus) searchStatus.textContent = `${searchPos + 1}/${searchMarks.length}`;
  }
  function runSearch(term) {
    lastQuery = term.trim();
    clearMarks();
    const q = foldText(term.trim());
    if (q.length < 2) { if (searchNav) searchNav.hidden = true; return; }
    const walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const p = node.parentElement;
        if (!p || p.closest("script, style, input, select, button, textarea")) return NodeFilter.FILTER_REJECT;
        if (p.isContentEditable || p.closest("[hidden]")) return NodeFilter.FILTER_REJECT;
        return foldText(node.nodeValue).includes(q) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(node => {
      const text = node.nodeValue;
      const folded = foldText(text);
      if (folded.length !== text.length) return;
      let idx = 0, pos;
      const frag = document.createDocumentFragment();
      while ((pos = folded.indexOf(q, idx)) !== -1) {
        if (pos > idx) frag.appendChild(document.createTextNode(text.slice(idx, pos)));
        const mark = document.createElement("mark");
        mark.className = "hit";
        mark.textContent = text.slice(pos, pos + q.length);
        frag.appendChild(mark);
        searchMarks.push(mark);
        idx = pos + q.length;
      }
      if (idx < text.length) frag.appendChild(document.createTextNode(text.slice(idx)));
      node.parentNode.replaceChild(frag, node);
    });
    if (searchNav) searchNav.hidden = false;
    if (searchMarks.length) {
      focusSearchHit(0);
    } else if (searchStatus) {
      searchStatus.textContent = T.zeroResults;
    }
  }

  if (searchInput && searchStatus) {
    searchStatus.setAttribute("role", "status");
    searchInput.addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => runSearch(searchInput.value), 220);
    });
    searchInput.addEventListener("keydown", event => {
      if (event.key === "Enter" && searchInput.value.trim() !== lastQuery) {
        clearTimeout(searchTimer);
        runSearch(searchInput.value);
        event.preventDefault();
      } else if (event.key === "Enter" && searchMarks.length) {
        event.preventDefault();
        focusSearchHit(searchPos + (event.shiftKey ? -1 : 1));
      }
      if (narrow.matches && event.key === "Enter" && searchMarks.length) {
        setNavOpen(false);
      }
    });
    document.getElementById("search-prev")?.addEventListener("click", () => focusSearchHit(searchPos - 1));
    document.getElementById("search-next")?.addEventListener("click", () => focusSearchHit(searchPos + 1));
  }

  // --- Position size calculator ---
  const calcFields = ["ativo", "conta", "risco-pct", "stop"].map(key => document.getElementById("calc-" + key));
  const calcSource = document.getElementById("calc-source");
  const calcKeys = ["ativo", "conta", "pct", "stop"];
  const calcResults = ["risco-val", "contratos", "risco-real", "1r", "2r", "3r"];
  const calcFormat = new Intl.NumberFormat(T.numberFormat, { maximumSignificantDigits: 12 });

  function updateCalc() {
    if (calcFields.some(el => !el)) return;
    const fields = calcFields.map(el => el.value);
    save("calc-state", JSON.stringify(Object.fromEntries(calcKeys.map((key, i) => [key, fields[i]]))));
    const [point, account, percent, distance] = fields.map(Number);
    const budget = account * (percent / 100);
    const unit = point * distance;
    function decimal(value) {
      const [base, power = "0"] = value.toString().split("e");
      const places = (base.split(".")[1] || "").length;
      return [BigInt(base.replace(".", "")), Number(power) - places];
    }
    let lots = NaN;
    if ([account, percent, distance, point].every(x => Number.isFinite(x) && x > 0)) {
      const [[a, ea], [p, ep], [s, es], [v, ev]] = [account, percent, distance, point].map(decimal);
      const scale = ea + ep - es - ev - 2;
      lots = Number((a * p * 10n ** BigInt(Math.max(0, scale))) /
                    (s * v * 10n ** BigInt(Math.max(0, -scale))));
    }
    const risk = lots * unit;
    const warning = document.getElementById("calc-aviso");
    const valid = [point, account, percent, distance, budget, unit].every(x => Number.isFinite(x) && x > 0)
      && percent <= 100 && Number.isSafeInteger(lots) && Number.isFinite(3 * Math.max(risk, distance));
    if (warning) {
      warning.hidden = valid ? lots > 0 : fields.includes("");
      warning.textContent = valid ? T.calcZero : T.calcInvalid;
    }
    const fmt = calcFormat.format;
    const values = valid ? [fmt(budget), String(lots), fmt(risk),
      ...[1, 2, 3].map(r => fmt(distance * r) + " pts (" + fmt(risk * r) + ")")] : [];
    calcResults.forEach((key, i) => {
      const out = document.getElementById("calc-" + key);
      if (out) out.textContent = values[i] ?? "—";
    });
  }

  if (calcFields.every(Boolean)) {
    try {
      const state = JSON.parse(load("calc-state") || "{}");
      calcFields.forEach((el, i) => {
        const raw = String(state[calcKeys[i]] ?? "");
        el.value = i === 0 ? raw.split("|")[0] : raw;
      });
      if (calcSource && calcFields.some(el => el.value !== "")) {
        const priorExample = calcFields.every((el, i) => Number(el.value) === [2, 50000, 0.5, 40][i]);
        calcSource.textContent = priorExample ? T.calcPrior : T.calcSaved;
        calcSource.hidden = false;
      }
    } catch { /* ignore invalid backup */ }
    calcFields.forEach(el => el.addEventListener("input", () => { if (calcSource) calcSource.hidden = true; updateCalc(); }));
    updateCalc();
  }

  // --- Editing, parsing, and CSV helpers (with Formula Injection protection) ---
  function pastePlainText(event) {
    event.preventDefault();
    const text = event.clipboardData.getData("text/plain");
    const selection = window.getSelection();
    if (!selection || !selection.rangeCount) return;
    selection.deleteFromDocument();
    selection.getRangeAt(0).insertNode(document.createTextNode(text));
    selection.collapseToEnd();
    event.target.dispatchEvent(new Event("input", { bubbles: true }));
  }
  function csvLine(values) {
    return values.map(value => {
      const s = String(value);
      const safe = /^[=@\t\r]|^[+-](?!\d+(?:[.,]\d+)?$)/.test(s) ? "'" + s : s;
      return '"' + safe.replace(/"/g, '""') + '"';
    }).join(",");
  }
  function downloadBlob(content, filename, mime) {
    const file = new Blob([content], { type: mime });
    const url = URL.createObjectURL(file);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function parseNumR(str) {
    let norm = String(str || "").trim().replace(/[\u2212\u2013\u2014]/g, "-");
    if (!norm) return NaN;
    const isParenNeg = /^\(.*\)$/.test(norm);
    if (norm.includes(".") && norm.includes(",")) {
      if (norm.lastIndexOf(",") > norm.lastIndexOf(".")) {
        norm = norm.replace(/\./g, "").replace(",", ".");
      } else {
        norm = norm.replace(/,/g, "");
      }
    } else {
      norm = norm.replace(/(\d)\.(\d{3})(?=(?:,\d+|\D|$))/g, "$1$2").replace(",", ".");
    }
    const m = norm.match(/([+-])?\s*(?:US\$|R\$|\$)?\s*(\d+(?:\.\d+)?|\.\d+)/i);
    if (!m) return NaN;
    const val = parseFloat(m[2]);
    if (!Number.isFinite(val)) return NaN;
    const neg = isParenNeg || m[1] === "-" || (!m[1] && /^\s*-/.test(norm));
    return neg ? -val : val;
  }

  // --- Editable kit fields, checkboxes, and 20-trade challenge bubbles ---
  document.querySelectorAll("details.kit [data-hint]").forEach(field => {
    const key = field.dataset.key;
    field.contentEditable = "true";
    field.setAttribute("role", "textbox");
    field.setAttribute("aria-label", field.dataset.hint);
    field.addEventListener("paste", pastePlainText);
    if (load(key)) field.innerText = load(key);
    field.addEventListener("input", () => {
      const text = field.innerText.trim();
      if (!text) field.innerHTML = "";
      save(key, text);
    });
  });

  document.querySelectorAll("input[type=checkbox][data-key]").forEach(box => {
    const key = box.dataset.key;
    box.checked = load(key) === "1";
    box.addEventListener("change", () => save(key, box.checked ? "1" : ""));
  });

  document.querySelectorAll("details.kit .grid20 span").forEach(bubble => {
    const key = "desafio-bolinha-" + bubble.textContent;
    bubble.tabIndex = 0;
    bubble.setAttribute("role", "checkbox");
    bubble.classList.toggle("done", load(key) === "1");
    bubble.setAttribute("aria-checked", bubble.classList.contains("done"));
    const toggle = () => {
      const done = bubble.classList.toggle("done");
      bubble.setAttribute("aria-checked", done);
      save(key, done ? "1" : "");
    };
    bubble.addEventListener("click", toggle);
    bubble.addEventListener("keydown", event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); toggle(); } });
  });

  // --- Journal E.1 (Per trade) ---
  const tradeColumns = T.tradeColumns;
  const tradesTable = document.getElementById("kit-trades");
  function normalizeTradeRow(row) {
    if (!Array.isArray(row)) return null;
    const vals = row.map(v => (v == null ? "" : String(v)));
    if (vals.length === 25) {
      return [...vals.slice(0, 5), "", ...vals.slice(5, 24), "", vals[24]];
    }
    while (vals.length < tradeColumns.length) vals.push("");
    return vals.slice(0, tradeColumns.length);
  }
  function tradeRows() {
    return tradesTable ? [...tradesTable.tBodies[0].rows].map(row => [...row.cells].map(cell => cell.innerText.trim())) : [];
  }
  function updateTradeStats() {
    if (!tradesTable) return;
    const idxR = tradeColumns.findIndex(([k]) => k === "resultado_r");
    const idxPlan = tradeColumns.findIndex(([k]) => k === "seguiu_plano");
    const filled = tradeRows().filter(r => r.some(Boolean));
    let total = filled.length, wins = 0, losses = 0, sumR = 0, planYes = 0, planCount = 0;
    filled.forEach(r => {
      const rv = parseNumR(r[idxR]);
      if (!Number.isNaN(rv)) {
        sumR += rv;
        if (rv > 0) wins++;
        else if (rv < 0) losses++;
      }
      const pl = (r[idxPlan] || "").trim().toLowerCase();
      if (pl) { planCount++; if (T.yesRegex.test(pl)) planYes++; }
    });
    document.getElementById("st-total").textContent = String(total);
    document.getElementById("st-wr").textContent = (wins + losses) ? `${((wins / (wins + losses)) * 100).toFixed(0)}% (${wins}W/${losses}L)` : "—";
    document.getElementById("st-r").textContent = `${sumR >= 0 ? "+" : ""}${sumR.toFixed(1).replace(".", T.decimalSep)}R`;
    document.getElementById("st-disc").textContent = planCount ? `${((planYes / planCount) * 100).toFixed(0)}%` : "—";
  }
  function saveTrades() { save("diario-trades", JSON.stringify(tradeRows())); updateTradeStats(); }
  function addTradeRow(values = []) {
    if (!tradesTable) return;
    const safe = Array.isArray(values) ? values : [];
    const row = tradesTable.tBodies[0].insertRow();
    tradeColumns.forEach(([, label], index) => {
      const cell = row.insertCell();
      cell.contentEditable = "true";
      cell.setAttribute("aria-label", label);
      cell.innerText = safe[index] || "";
      cell.addEventListener("input", saveTrades);
      cell.addEventListener("paste", pastePlainText);
    });
  }
  function resetTrades(rows) {
    if (!tradesTable) return;
    tradesTable.tBodies[0].innerHTML = "";
    const valid = (Array.isArray(rows) ? rows : []).map(normalizeTradeRow).filter(Boolean);
    (valid.length ? valid : [[], [], []]).forEach(values => addTradeRow(values));
    updateTradeStats();
  }
  if (tradesTable) {
    tradesTable.tHead.innerHTML = "<tr>" + tradeColumns.map(([, label]) => `<th>${label}</th>`).join("") + "</tr>";
    let savedTrades = [];
    try {
      const parsed = JSON.parse(load("diario-trades") || "[]");
      if (Array.isArray(parsed)) savedTrades = parsed;
    } catch { savedTrades = []; }
    resetTrades(savedTrades);
    document.getElementById("kit-trades-linha")?.addEventListener("click", () => { addTradeRow(); saveTrades(); });
    document.getElementById("kit-trades-csv")?.addEventListener("click", () => {
      const filled = tradeRows().filter(values => values.some(Boolean));
      const lines = [csvLine(tradeColumns.map(([name]) => name)), ...filled.map(csvLine)];
      downloadBlob("\ufeff" + lines.join("\r\n"), T.tradesFile, "text/csv;charset=utf-8");
    });
  }

  // --- Journal E.2 (Per day) ---
  const dayColumns = T.dayColumns;
  const daysTable = document.getElementById("kit-dias");
  function normalizeDayRow(row) {
    if (!Array.isArray(row)) return null;
    const vals = row.map(v => (v == null ? "" : String(v)));
    if (vals.length === 6) return [vals[0], vals[1], vals[2], "", vals[3], vals[4], vals[5]];
    while (vals.length < dayColumns.length) vals.push("");
    return vals.slice(0, dayColumns.length);
  }
  function migrateLegacyDays() {
    if (!canSave || load("diario-dias")) return [];
    const migrated = [];
    for (let r = 1; r <= 5; r++) {
      const cols = [1, 2, 3, 4, 5, 6].map(c => load(`dia-${r}-${c}`) || "");
      if (cols.some(Boolean)) migrated.push([cols[0], cols[1], cols[2], "", cols[3], cols[4], cols[5]]);
    }
    if (migrated.length) save("diario-dias", JSON.stringify(migrated));
    return migrated;
  }
  function dayRows() {
    return daysTable ? [...daysTable.tBodies[0].rows].map(row => [...row.cells].map(cell => cell.innerText.trim())) : [];
  }
  function updateDayStats() {
    if (!daysTable) return;
    const filled = dayRows().filter(r => r.some(Boolean));
    let pos = 0, posCount = 0, disc = 0, discCount = 0;
    filled.forEach(r => {
      const rv = parseNumR(r[2]);
      if (!Number.isNaN(rv)) {
        posCount++;
        if (rv > 0) pos++;
      }
      const at = (r[5] || "").trim().toLowerCase();
      if (at) {
        discCount++;
        if (!T.noDiscRegex.test(at) && /\b(disc|sim|yes|s[ií]|segu)/i.test(at)) disc++;
      }
    });
    document.getElementById("sd-total").textContent = String(filled.length);
    document.getElementById("sd-pos").textContent = posCount ? `${((pos / posCount) * 100).toFixed(0)}%` : "—";
    document.getElementById("sd-disc").textContent = discCount ? `${((disc / discCount) * 100).toFixed(0)}%` : "—";
  }
  function saveDays() { save("diario-dias", JSON.stringify(dayRows())); updateDayStats(); }
  function addDayRow(values = []) {
    if (!daysTable) return;
    const safe = Array.isArray(values) ? values : [];
    const row = daysTable.tBodies[0].insertRow();
    dayColumns.forEach(([, label], index) => {
      const cell = row.insertCell();
      cell.contentEditable = "true";
      cell.setAttribute("aria-label", label);
      cell.innerText = safe[index] || "";
      cell.addEventListener("input", saveDays);
      cell.addEventListener("paste", pastePlainText);
    });
  }
  function resetDays(rows) {
    if (!daysTable) return;
    daysTable.tBodies[0].innerHTML = "";
    const valid = (Array.isArray(rows) ? rows : []).map(normalizeDayRow).filter(Boolean);
    (valid.length ? valid : [[], [], [], [], []]).forEach(values => addDayRow(values));
    updateDayStats();
  }
  if (daysTable) {
    daysTable.tHead.innerHTML = "<tr>" + dayColumns.map(([, label]) => `<th>${label}</th>`).join("") + "</tr>";
    let savedDays = [];
    try {
      const raw = load("diario-dias");
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) savedDays = parsed;
      } else {
        savedDays = migrateLegacyDays();
      }
    } catch { savedDays = []; }
    resetDays(savedDays);
    document.getElementById("kit-dias-linha")?.addEventListener("click", () => { addDayRow(); saveDays(); });
    document.getElementById("kit-dias-csv")?.addEventListener("click", () => {
      const filled = dayRows().filter(values => values.some(Boolean));
      const lines = [csvLine(dayColumns.map(([name]) => name)), ...filled.map(csvLine)];
      downloadBlob("\ufeff" + lines.join("\r\n"), T.daysFile, "text/csv;charset=utf-8");
    });
  }

  // --- Clear daily checklists only ---
  const dailyFieldKeys = new Set([
    "cenario-principal-se-entao", "cenario-alternativo-so-vale-se-o-grafico-provar",
    "quando-nao-fazer-nada", "hoje-e-dia-de-operar-calendario-estado-mercado",
  ]);
  const weeklyHeading = document.getElementById("kit-ck-semana");
  const weeklyBox = weeklyHeading ? weeklyHeading.nextElementSibling : null;
  const clearDayBtn = document.getElementById("kit-limpar-dia");
  let clearDayTimer = null;
  if (clearDayBtn) {
    clearDayBtn.addEventListener("click", () => {
      document.querySelectorAll("input[type=checkbox][data-key]").forEach(box => {
        if (weeklyBox && weeklyBox.contains(box)) return;
        const inDailyKit = box.closest("#kit-checklists") || box.closest("#kit-premercado") || box.closest("#kit-plano");
        const inPlaybookChecklist = box.dataset.key && (box.dataset.key.startsWith("pb1-") || box.dataset.key.startsWith("pb2-"));
        if (inDailyKit || inPlaybookChecklist) {
          box.checked = false;
          save(box.dataset.key, "");
        }
      });
      document.querySelectorAll("details.kit [data-hint]").forEach(field => {
        if (dailyFieldKeys.has(field.dataset.key)) {
          field.innerHTML = "";
          save(field.dataset.key, "");
        }
      });
      clearTimeout(clearDayTimer);
      clearDayBtn.textContent = T.clearDayDone;
      clearDayTimer = setTimeout(() => { clearDayBtn.textContent = T.clearDayLabel; }, 2000);
    });
  }

  // --- Print Kit only ---
  document.getElementById("kit-imprimir")?.addEventListener("click", () => {
    prePrintDetailsState = [...document.querySelectorAll("details.kit")].map(d => [d, d.open]);
    document.body.classList.add("print-kit");
    document.querySelectorAll("details.kit").forEach(d => { d.open = true; });
    window.print();
  });

  // --- Export / Import JSON backup ---
  document.getElementById("kit-export-json")?.addEventListener("click", () => {
    if (!canSave) { alert(T.noStorageExport); return; }
    if (storageWriteFailed) alert(T.warnStorageExport);
    const dump = {};
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      if (k && k.startsWith(kitPrefix)) dump[k.slice(kitPrefix.length)] = localStorage.getItem(k);
    }
    const stamp = new Date().toISOString().slice(0, 10);
    downloadBlob(JSON.stringify(dump, null, 2), `${T.backupPrefix}${stamp}.json`, "application/json;charset=utf-8");
  });

  const importFile = document.getElementById("kit-import-file");
  document.getElementById("kit-import-json")?.addEventListener("click", () => {
    if (!canSave) { alert(T.noStorageImport); return; }
    importFile?.click();
  });

  importFile?.addEventListener("change", () => {
    const f = importFile.files && importFile.files[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const data = JSON.parse(String(reader.result || ""));
        if (!data || typeof data !== "object" || Array.isArray(data)) throw new Error(T.invalidStructure);
        for (const tableKey of ["diario-trades", "diario-dias"]) {
          if (tableKey in data) {
            const rows = JSON.parse(String(data[tableKey]));
            if (!Array.isArray(rows) || rows.some(r => !Array.isArray(r))) throw new Error(T.invalidField(tableKey));
          }
        }
        if ("calc-state" in data) {
          const csObj = JSON.parse(String(data["calc-state"]));
          if (!csObj || typeof csObj !== "object" || Array.isArray(csObj)) throw new Error(T.invalidField("calc-state"));
        }
        const prevSnapshot = {};
        for (let i = 0; i < localStorage.length; i++) {
          const k = localStorage.key(i);
          if (k && k.startsWith(kitPrefix)) prevSnapshot[k] = localStorage.getItem(k);
        }
        Object.keys(prevSnapshot).forEach(k => localStorage.removeItem(k));
        storageWriteFailed = false;
        let allOk = true;
        for (const [k, v] of Object.entries(data)) {
          if (v !== null && v !== undefined) {
            save(k, String(v));
            if (storageWriteFailed) { allOk = false; break; }
          }
        }
        if (!allOk) {
          for (let i = localStorage.length - 1; i >= 0; i--) {
            const k = localStorage.key(i);
            if (k && k.startsWith(kitPrefix)) localStorage.removeItem(k);
          }
          Object.entries(prevSnapshot).forEach(([k, v]) => { try { localStorage.setItem(k, v); } catch { /* ignore */ } });
          alert(T.quotaExceeded);
          return;
        }
        location.reload();
      } catch (err) { alert(T.invalidBackup(err.message)); }
    };
    reader.readAsText(f);
    importFile.value = "";
  });

  // --- Erase all kit data ---
  const clearButton = document.getElementById("kit-limpar");
  let clearArmed = false;
  let clearTimer = null;
  clearButton?.addEventListener("click", () => {
    if (!clearArmed) {
      clearArmed = true;
      clearButton.textContent = T.eraseConfirm;
      clearTimeout(clearTimer);
      clearTimer = setTimeout(() => { clearArmed = false; clearButton.textContent = T.eraseLabel; }, 4000);
      return;
    }
    clearTimeout(clearTimer);
    if (canSave) {
      const keysToRemove = [];
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (k && k.startsWith(kitPrefix) && k !== kitPrefix + "pref-dark") keysToRemove.push(k);
      }
      keysToRemove.forEach(k => localStorage.removeItem(k));
    }
    document.querySelectorAll("details.kit [data-hint]").forEach(field => { field.innerHTML = ""; });
    document.querySelectorAll("input[type=checkbox][data-key]").forEach(box => { box.checked = false; });
    document.querySelectorAll("details.kit .grid20 span").forEach(bubble => {
      bubble.classList.remove("done");
      bubble.setAttribute("aria-checked", false);
    });
    if (calcSource) calcSource.hidden = true;
    calcFields.forEach(el => { if (el) el.value = ""; });
    updateCalc();
    resetTrades([]);
    resetDays([]);
    clearArmed = false;
    clearButton.textContent = T.eraseDone;
    clearTimer = setTimeout(() => { clearButton.textContent = T.eraseLabel; }, 2000);
  });

  // --- Image lightbox zoom ---
  let lastZoomTrigger = null;
  const zoomBox = document.getElementById("zoom");
  const zoomImg = zoomBox?.querySelector("img");
  const zoomClose = document.getElementById("zoom-close");

  function openZoom(img) {
    if (!zoomBox || !zoomImg) return;
    if (document.body.classList.contains("study-mode") && img.closest(".case-card:not(.revealed)")) return;
    lastZoomTrigger = img;
    zoomImg.src = img.src;
    zoomImg.alt = img.alt;
    zoomBox.classList.remove("zoomed");
    zoomBox.style.display = "block";
    for (const child of document.body.children) {
      if (child !== zoomBox && !child.inert) { child.dataset.zoomInert = ""; child.inert = true; }
    }
    zoomClose?.focus();
  }
  function closeZoom() {
    if (!zoomBox || zoomBox.style.display === "none" || zoomBox.style.display === "") return;
    zoomBox.style.display = "none";
    for (const child of document.querySelectorAll("[data-zoom-inert]")) {
      child.inert = false;
      delete child.dataset.zoomInert;
    }
    zoomBox.classList.remove("zoomed");
    if (lastZoomTrigger) { lastZoomTrigger.focus(); lastZoomTrigger = null; }
  }
  zoomBox?.addEventListener("click", event => {
    if (event.target === zoomImg) zoomBox.classList.toggle("zoomed");
    else closeZoom();
  });
  zoomClose?.addEventListener("click", event => { event.stopPropagation(); closeZoom(); });
  if (zoomImg) {
    zoomImg.tabIndex = 0;
    zoomImg.setAttribute("role", "button");
    zoomImg.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); zoomImg.click(); }
    });
  }
  document.querySelectorAll("figure img").forEach((img, idx) => {
    img.tabIndex = 0;
    img.setAttribute("role", "button");
    img.addEventListener("click", () => openZoom(img));
    img.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); openZoom(img); }
    });
    const caption = img.nextElementSibling;
    if (caption) {
      caption.id = "caption-" + idx;
      if (img.alt !== caption.textContent) img.setAttribute("aria-describedby", caption.id);
    }
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      closeZoom();
      setNavOpen(false);
    }
  });

  // --- Accessible table headers & daily status ---
  document.querySelectorAll("main table").forEach(table => {
    if (table.closest("details.kit") || !table.querySelector("th")) return;
    table.querySelectorAll("tr:first-child th:not([scope])").forEach(th => { th.scope = "col"; });
  });

  const dailyStatus = document.getElementById("daily-status");
  function showStorage() {
    if (!dailyStatus) return;
    dailyStatus.textContent = canSave && !storageWriteFailed ? dailyStatus.dataset.ok : dailyStatus.dataset.error;
  }
  showStorage();
  article?.addEventListener("change", showStorage);
  clearDayBtn?.addEventListener("click", () => {
    showStorage();
    if (dailyStatus && canSave && !storageWriteFailed) dailyStatus.textContent = clearDayBtn.textContent;
  });
  document.getElementById("daily-reset")?.addEventListener("click", () => {
    if (dailyStatus && clearDayBtn && confirm(dailyStatus.dataset.confirm)) clearDayBtn.click();
  });

  // --- Playbook interactive checklist Copy (Markdown) & Clear ---
  function buildChecklistMarkdown(container) {
    const lines = [];
    const title = (container.querySelector(".pb-ck-head h4") || container.querySelector("summary"))?.textContent?.trim();
    if (title) lines.push("## " + title, "");
    container.querySelectorAll(".checklist").forEach(block => {
      const sub = block.querySelector("p strong")?.textContent?.trim();
      if (sub) lines.push("### " + sub);
      block.querySelectorAll("label").forEach(lbl => {
        const cb = lbl.querySelector('input[type="checkbox"]');
        const mark = cb && cb.checked ? "x" : " ";
        const text = lbl.textContent.replace(/\s+/g, " ").trim();
        if (text) lines.push(`- [${mark}] ${text}`);
      });
      lines.push("");
    });
    return lines.join("\n").trim() + "\n";
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(() => fallbackCopy(text));
    }
    return Promise.resolve(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); } catch {}
    document.body.removeChild(ta);
  }

  document.querySelectorAll("[data-copy-checklist]").forEach(btn => {
    btn.addEventListener("click", () => {
      const wrap = btn.closest(".pb-ck-wrap");
      if (!wrap) return;
      const md = buildChecklistMarkdown(wrap);
      const orig = btn.dataset.origLabel || btn.textContent;
      btn.dataset.origLabel = orig;
      copyText(md).then(() => {
        btn.textContent = T.copyDone;
        btn.classList.add("copied");
        setTimeout(() => {
          btn.textContent = orig;
          btn.classList.remove("copied");
        }, 1800);
      });
    });
  });

  document.querySelectorAll("[data-clear-checklist]").forEach(btn => {
    btn.addEventListener("click", () => {
      const wrap = btn.closest(".pb-ck-wrap");
      if (!wrap) return;
      wrap.querySelectorAll('input[type="checkbox"]').forEach(cb => {
        cb.checked = false;
        if (cb.dataset.key) save(cb.dataset.key, "");
      });
      const orig = btn.dataset.origLabel || btn.textContent;
      btn.dataset.origLabel = orig;
      btn.textContent = T.clearListDone;
      setTimeout(() => { btn.textContent = orig; }, 1400);
    });
  });

  // --- Study Mode: hide/reveal outcomes on real chart cases ---
  const STUDY_CUTS = {
    pb1_01_risk_short: [72.6, 45.6],
    pb1_02_risk_long: [61.8, 47.1],
    pb1_03_risk_mt50: [63.0, 47.1],
    pb1_04_sniper_win: [45.6, 48.0],
    pb1_05_sniper_reentry: [57.4, 49.2],
    pb1_06_sniper_cancel: [60.1, 52.9],
    pb1_07_confirm_win: [65.4, 45.1],
    pb1_08_confirm_be: [65.8, 45.1],
    pb1_09_risk_loss: [69.2, 42.7],
    pb1_10_veto_skip: [66.8, 49.0],
    pb2_01_t1_long: [71.4, 50.7],
    pb2_02_t1_short: [69.8, 53.4],
    pb2_03_t2_long: [69.8, 50.6],
    pb2_04_t2_short: [71.4, 50.7],
    pb2_05_cont_fvg: [71.4, 50.7],
    pb2_06_bpr: [71.4, 50.7],
    pb2_07_breaker: [68.1, 51.5],
    pb2_08_t1_loss: [71.4, 50.7],
    pb2_09_pm_be: [68.1, 51.3],
    pb2_10_news: [69.8, 50.7],
    pb2_11_veto_barrier: [71.4, 47.4],
    pb2_12_chop: [66.4, 48.3],
    ict22_01_bull_nq: [70.9, 48.2],
    ict22_02_bear_nq: [69.2, 27.0],
  };

  const caseCards = Array.from(document.querySelectorAll(".case-card"));
  if (caseCards.length) {
    const studyButtons = [];
    const syncStudyUI = (active) => {
      document.body.classList.toggle("study-mode", active);
      studyButtons.forEach(b => {
        b.textContent = active ? T.studyOn : T.studyOff;
        b.setAttribute("aria-pressed", String(active));
      });
      if (!active) {
        caseCards.forEach(c => {
          c.classList.remove("revealed");
          const rb = c.querySelector(".case-reveal-btn");
          if (rb) rb.textContent = T.revealCase;
        });
      }
    };

    ["ob-exemplos", "ict2022-exemplos", "fvg-exemplos"].forEach(secId => {
      const h = document.getElementById(secId);
      if (!h) return;
      const anchor = h.nextElementSibling && h.nextElementSibling.tagName === "P" ? h.nextElementSibling : h;
      const bar = document.createElement("div");
      bar.className = "study-bar";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "study-toggle";
      btn.textContent = T.studyOff;
      btn.setAttribute("aria-pressed", "false");
      btn.addEventListener("click", () => syncStudyUI(!document.body.classList.contains("study-mode")));

      // Collect sibling details.case-card elements belonging to this section
      const secCards = [];
      let cur = anchor.nextElementSibling;
      while (cur && !/^H[23]$/.test(cur.tagName)) {
        if (cur.matches("details.case-card")) secCards.push(cur);
        cur = cur.nextElementSibling;
      }

      const expBtn = document.createElement("button");
      expBtn.type = "button";
      expBtn.className = "cases-toggle";
      expBtn.textContent = T.expandCases;
      const syncExpBtn = () => {
        const allOpen = secCards.length > 0 && secCards.every(c => c.open);
        expBtn.textContent = allOpen ? T.collapseCases : T.expandCases;
      };
      expBtn.addEventListener("click", () => {
        const openAll = !secCards.every(c => c.open);
        secCards.forEach(c => { c.open = openAll; });
        syncExpBtn();
      });
      secCards.forEach(c => c.addEventListener("toggle", syncExpBtn));

      const hint = document.createElement("span");
      hint.className = "study-hint";
      hint.textContent = T.studyHint;
      bar.append(btn);
      if (secCards.length) bar.append(expBtn);
      bar.append(hint);
      anchor.insertAdjacentElement("afterend", bar);
      studyButtons.push(btn);
    });

    caseCards.forEach(card => {
      const summary = card.querySelector("summary");
      const fig = card.querySelector("figure");
      const img = fig?.querySelector("img");
      const firstStrong = card.querySelector(":scope > p strong");

      // Mask spoiler title in <summary> during Study Mode
      if (summary) {
        const badge = summary.querySelector(".badge");
        const realSpan = document.createElement("span");
        realSpan.className = "case-title-real";
        const nodes = [];
        for (const node of Array.from(summary.childNodes)) {
          if (node === badge) break;
          nodes.push(node);
        }
        nodes.forEach(n => realSpan.appendChild(n));
        const rawTitle = realSpan.textContent.trim();
        const casePrefix = rawTitle.split("·")[0].trim() || rawTitle;
        const dateChunk = firstStrong ? firstStrong.textContent.replace(/:$/, "").trim() : "";
        const blindSpan = document.createElement("span");
        blindSpan.className = "case-title-blind";
        blindSpan.textContent = dateChunk ? `${casePrefix} · ${dateChunk} · ${T.blindSuffix}` : `${casePrefix} · ${T.blindSuffix}`;
        if (badge) {
          summary.insertBefore(realSpan, badge);
          summary.insertBefore(blindSpan, badge);
        } else {
          summary.append(realSpan, blindSpan);
        }
      }

      const toggleCard = () => {
        const rev = card.classList.toggle("revealed");
        btn.textContent = rev ? T.hideCase : T.revealCase;
      };
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "case-reveal-btn";
      btn.textContent = T.revealCase;
      btn.addEventListener("click", toggleCard);
      if (fig) {
        fig.insertAdjacentElement("beforebegin", btn);
        if (img) {
          const stem = (img.getAttribute("src") || "").split("/").pop().replace(/\.png$/i, "");
          const [m15Cut, m1Cut] = STUDY_CUTS[stem] || [68, 46];
          const wrap = document.createElement("div");
          wrap.className = "case-fig-wrap";
          wrap.style.setProperty("--m15-cut", m15Cut + "%");
          wrap.style.setProperty("--m1-cut", m1Cut + "%");
          img.parentNode.insertBefore(wrap, img);
          wrap.appendChild(img);

          const maskTop = document.createElement("div");
          maskTop.className = "case-mask case-mask-top";
          maskTop.textContent = T.maskTop;

          const maskM15 = document.createElement("div");
          maskM15.className = "case-mask case-mask-m15";
          const m15Lbl = document.createElement("span");
          m15Lbl.textContent = T.maskM15;
          maskM15.appendChild(m15Lbl);

          const maskM1Hdr = document.createElement("div");
          maskM1Hdr.className = "case-mask case-mask-m1hdr";
          maskM1Hdr.textContent = T.maskM1Hdr;

          const curtain = document.createElement("button");
          curtain.type = "button";
          curtain.className = "case-curtain";
          curtain.setAttribute("aria-label", T.revealCase);
          const lbl = document.createElement("span");
          lbl.textContent = T.curtainLabel;
          curtain.appendChild(lbl);
          curtain.addEventListener("click", toggleCard);

          const maskBot = document.createElement("div");
          maskBot.className = "case-mask case-mask-bottom";

          wrap.append(maskTop, maskM15, maskM1Hdr, curtain, maskBot);
        }
      }
    });
  }

  // --- Global toggle for all foldable visual examples ---
  const btnExamples = document.getElementById("btn-examples");
  if (btnExamples) {
    const folds = Array.from(document.querySelectorAll("details.example-fold"));
    const syncExBtn = () => {
      const allOpen = folds.length > 0 && folds.every(d => d.open);
      const lbl = btnExamples.querySelector(".btn-label");
      const text = allOpen ? T.collapseExamples : T.expandExamples;
      if (lbl) lbl.textContent = text;
      btnExamples.title = text;
      btnExamples.setAttribute("aria-label", text);
      btnExamples.setAttribute("aria-pressed", String(allOpen));
      btnExamples.classList.toggle("active-toggle", allOpen);
    };
    btnExamples.addEventListener("click", () => {
      const openAll = !folds.every(d => d.open);
      folds.forEach(d => { d.open = openAll; });
      syncExBtn();
    });
    folds.forEach(d => d.addEventListener("toggle", syncExBtn));
    syncExBtn();
  }
})();

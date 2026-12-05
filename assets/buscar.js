/* AtencionPrimaria.org · buscador: resultados al teclear 3 letras, varias palabras, siglas y palabras de la calle, sin acentos y tolerante a erratas. */
(function () {
  "use strict";
  var me = document.currentScript || document.querySelector('script[src*="assets/buscar.js"]');
  var VER = ((me && me.getAttribute("src")) || "").split("v=")[1] || "1";
  var LANG = (document.documentElement.lang || "es").slice(0, 2) === "en" ? "en" : "es";
  var ES = LANG === "es";
  var PAGE = ES ? "/buscar/" : "/en/search/";
  var PRE = "";
  var TX = ES
    ? { ph: "Tema, síntoma, vacuna, sigla…", btn: "Buscar", open: "Buscar en AtencionPrimaria.org", none: "Sin resultados. Prueba con otra palabra o una sigla (HTA, EPOC, DM2…).", more: "Ver todos los resultados", partial: "Ninguna página contiene todas las palabras. Resultados que contienen alguna:", hint: "Escribe al menos 3 letras", n: function (n) { return n === 1 ? "1 resultado" : n + " resultados"; }, close: "Cerrar" }
    : { ph: "Topic, symptom, vaccine, acronym…", btn: "Search", open: "Search AtencionPrimaria.org", none: "No results. Try another word or an acronym (COPD, HbA1c, UTI…).", more: "See all results", partial: "No page contains every word. Results containing some of them:", hint: "Type at least 3 letters", n: function (n) { return n === 1 ? "1 result" : n + " results"; }, close: "Close" };

  // Siglas y palabras de la calle -> términos que aparecen en las fichas
  var SYN = {
    hta: "hipertension|hypertension", tension: "hipertension|presion arterial|tension arterial", presion: "presion arterial|hipertension", hypertension: "hipertension|blood pressure", bp: "blood pressure|hypertension",
    dm: "diabetes", dm2: "diabetes tipo 2|type 2 diabetes", dm1: "diabetes tipo 1|type 1 diabetes", azucar: "diabetes|glucosa|glucemia", sugar: "diabetes|glucose", glucosa: "glucosa|diabetes|glucemia",
    hba1c: "hba1c|hemoglobina glicada|glycated", glicada: "hba1c|hemoglobina glicada",
    colesterol: "colesterol|dislipemia|lipidos|cholesterol", ldl: "colesterol ldl|dislipemia|cholesterol", cholesterol: "cholesterol|lipid|dyslipidaemia",
    epoc: "epoc|enfermedad pulmonar obstructiva|copd", copd: "copd|chronic obstructive|epoc", asma: "asma|asthma", asthma: "asthma|asma", espirometria: "espirometria|spirometry", ahogo: "disnea|falta de aire|breathlessness", disnea: "disnea|breathlessness",
    ic: "insuficiencia cardiaca|heart failure", icc: "insuficiencia cardiaca|heart failure", fa: "fibrilacion auricular|atrial fibrillation", af: "atrial fibrillation|fibrilacion auricular", corazon: "cardiaca|cardiovascular|corazon|heart", heart: "heart|cardiac|cardiovascular",
    acv: "ictus|accidente cerebrovascular|stroke", ictus: "ictus|stroke", stroke: "stroke|ictus", infarto: "infarto|cardiopatia isquemica|heart attack",
    erc: "enfermedad renal cronica|chronic kidney disease", ckd: "chronic kidney disease|enfermedad renal", rinon: "renal|rinon|kidney", itu: "infeccion urinaria|infeccion del tracto urinario|urinary tract infection", uti: "urinary tract infection|infeccion urinaria", orina: "urinaria|orina|incontinencia",
    its: "infecciones de transmision sexual|sexually transmitted", ets: "infecciones de transmision sexual|sexually transmitted", sti: "sexually transmitted|transmision sexual", vih: "vih|hiv", hiv: "hiv|vih", vph: "vph|papiloma|hpv", hpv: "hpv|papillomavirus|vph",
    gripe: "gripe|influenza|flu", flu: "influenza|flu|gripe", catarro: "resfriado|infecciones respiratorias|catarro|common cold", resfriado: "resfriado|infecciones respiratorias|cold", tos: "tos|cough", fiebre: "fiebre|fever", covid: "covid|sars-cov-2",
    vacunas: "vacunacion|vacuna|vaccination|vaccine", vacuna: "vacunacion|vacuna|vaccine", vacunacion: "vacunacion|vaccination", vaccine: "vaccination|vaccine|vacuna", jab: "vaccine|vaccination",
    antibioticos: "antibioticos|antibiotico|antimicrobianos|antibiotics", antibiotics: "antibiotic|antimicrobial", pastillas: "medicamentos|farmacos|polifarmacia|medicines", medicinas: "medicamentos|medicacion|medicines", pills: "medicines|medication|polypharmacy",
    aine: "aine|antiinflamatorio|nsaid", aines: "aine|antiinflamatorio|nsaid", ibp: "ibp|omeprazol|inhibidores de la bomba", bzd: "benzodiacepinas|benzodiazepines", benzos: "benzodiacepinas|benzodiazepines", isrs: "antidepresivos|isrs|ssri", ssri: "antidepressant|ssri",
    polimedicado: "polifarmacia|polypharmacy", polifarmacia: "polifarmacia|deprescripcion|polypharmacy", deprescribir: "deprescripcion|deprescribing",
    ansiedad: "ansiedad|anxiety", nervios: "ansiedad|estres|anxiety|stress", estres: "estres|ansiedad|stress", depresion: "depresion|depression", tristeza: "depresion|duelo|animo|low mood", suicidio: "suicidio|conducta suicida|suicide", duelo: "duelo|perdida|grief", grief: "grief|bereavement|duelo",
    dormir: "insomnio|sueno|sleep", sueno: "sueno|insomnio|sleep", insomnio: "insomnio|insomnia", sleep: "sleep|insomnia",
    tabaco: "tabaco|tabaquismo|fumar|smoking", fumar: "tabaco|tabaquismo|smoking", smoking: "smoking|tobacco|tabaco", alcohol: "alcohol", drogas: "drogas|adicciones|sustancias|drugs", adicciones: "adicciones|addiction",
    peso: "obesidad|sobrepeso|peso|weight", obesidad: "obesidad|obesity", imc: "imc|indice de masa corporal|bmi", bmi: "bmi|body mass index", dieta: "alimentacion|nutricion|dieta|diet", comer: "alimentacion|nutricion|diet", ejercicio: "actividad fisica|ejercicio|physical activity", deporte: "actividad fisica|ejercicio|physical activity", exercise: "physical activity|exercise",
    espalda: "lumbalgia|dolor lumbar|espalda|back pain", lumbago: "lumbalgia|dolor lumbar|low back", lumbalgia: "lumbalgia|dolor lumbar|low back pain", rodilla: "rodilla|artrosis|knee", artrosis: "artrosis|osteoarthritis", huesos: "osteoporosis|hueso|bone", dolor: "dolor|pain",
    caidas: "caidas|prevencion de caidas|falls", caida: "caidas|falls", falls: "falls|caidas", mareo: "mareo|vertigo|dizziness", vertigo: "vertigo|mareo|dizziness",
    mayores: "personas mayores|envejecimiento|fragilidad|older people", abuelos: "personas mayores|envejecimiento|older people", ancianos: "personas mayores|fragilidad|older people", fragilidad: "fragilidad|frailty", frailty: "frailty|fragilidad", demencia: "demencia|deterioro cognitivo|dementia", alzheimer: "demencia|alzheimer|dementia", memoria: "deterioro cognitivo|demencia|memory",
    cuidador: "cuidadoras|cuidadores|carer|caregiver", cuidadora: "cuidadoras|cuidadores|carer", carer: "carer|caregiver|cuidador", paliativos: "cuidados paliativos|final de vida|palliative", palliative: "palliative|end of life",
    ninos: "infancia|pediatria|nino|child", nino: "infancia|pediatria|child", bebe: "lactante|recien nacido|lactancia|baby", bebes: "lactante|recien nacido|baby", ninez: "infancia|childhood", kids: "children|child|paediatric", child: "child|children|paediatric",
    embarazo: "embarazo|gestacion|pregnancy", embarazada: "embarazo|gestacion|pregnancy", pregnancy: "pregnancy|embarazo", lactancia: "lactancia|breastfeeding", menopausia: "menopausia|menopause", regla: "menstruacion|menstrual", anticonceptivos: "anticoncepcion|contraception", contraception: "contraception|anticoncepcion",
    adolescentes: "adolescencia|adolescentes|adolescent", jovenes: "adolescencia|jovenes|young people", violencia: "violencia|maltrato|violence", maltrato: "violencia|maltrato|abuse",
    cancer: "cancer|cribado|screening", cribado: "cribado|screening", screening: "screening|cribado", mamografia: "cancer de mama|mamografia|breast", colon: "cancer colorrectal|colon|colorectal", sangre: "sangre oculta|analitica|blood",
    piel: "piel|dermatitis|skin", ulceras: "ulceras|heridas|ulcer", heridas: "heridas|ulceras|wound", wounds: "wound|ulcer",
    ojo: "ojo|vision|eye", oido: "oido|audicion|hearing", sordera: "audicion|hipoacusia|hearing",
    medico: "medicina familiar|medico de familia|gp|family medicine", gp: "family medicine|general practice|medico de familia", enfermera: "enfermeria|enfermera|nurse", enfermeria: "enfermeria|nursing", nurse: "nursing|nurse|enfermeria",
    cap: "centro de salud|atencion primaria", centro: "centro de salud", ambulatorio: "centro de salud|atencion primaria", eap: "equipo de atencion primaria|primary care team", mfyc: "medicina familiar y comunitaria|family medicine", mir: "mir|residencia|formacion sanitaria", eir: "eir|enfermeria familiar|residencia",
    sns: "sistema nacional de salud", nhs: "nhs|national health service", oms: "oms|organizacion mundial de la salud|who", who: "who|world health organization|oms", papps: "papps|prevencion|promocion",
    receta: "receta|prescripcion|prescription", cita: "cita|visita|consulta|appointment", consulta: "consulta|visita|appointment", visita: "visita|preparar la visita|appointment",
    domicilio: "domicilio|atencion domiciliaria|home care", home: "home care|domicilio", telemedicina: "teleconsulta|telemedicina|digital", teleconsulta: "teleconsulta|telemedicina|remote",
    soledad: "soledad|aislamiento social|loneliness", loneliness: "loneliness|soledad", comunidad: "comunitaria|comunidad|community", community: "community|comunitaria", pobreza: "determinantes sociales|desigualdad|poverty", vivienda: "vivienda|housing|determinantes sociales",
    ecg: "electrocardiograma|ecg", inr: "anticoagulacion|inr|anticoagulation", sintrom: "anticoagulacion|acenocumarol", anticoagulantes: "anticoagulacion|anticoagulation", analitica: "analitica|analisis de sangre|blood test", analisis: "analitica|analisis|blood test"
  };

  var norm = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9ñ -]+/g, " "); };
  var STOP = { de: 1, la: 1, el: 1, los: 1, las: 1, y: 1, en: 1, por: 1, con: 1, del: 1, que: 1, una: 1, uno: 1, un: 1, al: 1, the: 1, of: 1, and: 1, in: 1, for: 1, with: 1, to: 1, a: 1, o: 1, or: 1, es: 1, mi: 1, my: 1, se: 1 };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  var IDX = null, loading = null;
  function load() {
    if (IDX) return Promise.resolve(IDX);
    if (loading) return loading;
    loading = fetch("/assets/search-" + LANG + ".json?v=" + VER).then(function (r) { return r.json(); }).then(function (j) {
      IDX = j.map(function (p) {
        return { p: p, t: norm(p.t), k: norm(p.k), h: norm(p.h), d: norm(p.d), n: norm(p.n), tw: norm(p.t + " " + (p.k || "")).split(/\s+/) };
      });
      return IDX;
    }).catch(function () { IDX = []; return IDX; });
    return loading;
  }

  function lev1(a, b) { // distancia de edición <= 1 (incluye transposición)
    if (a === b) return true;
    var la = a.length, lb = b.length;
    if (Math.abs(la - lb) > 1) return false;
    var i = 0; while (i < la && i < lb && a[i] === b[i]) i++;
    if (la === lb) return a.slice(i + 1) === b.slice(i + 1) || (a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2));
    return la > lb ? a.slice(i + 1) === b.slice(i) : a.slice(i) === b.slice(i + 1);
  }
  function has(field, w) { // la palabra aparece al principio de alguna palabra del campo
    if (!field) return false;
    var i = field.indexOf(w);
    while (i >= 0) { if (i === 0 || field[i - 1] === " " || field[i - 1] === "-") return true; i = field.indexOf(w, i + 1); }
    return false;
  }
  function termScore(e, w) {
    var alts = [w];
    if (SYN[w]) alts = alts.concat(SYN[w].split("|").map(function (x) { return norm(x).trim(); }));
    var best = 0;
    alts.forEach(function (a) {
      if (!a) return;
      var s = 0;
      if (has(e.t, a)) s = e.t.indexOf(a) === 0 ? 14 : 10;
      else if (has(e.k, a)) s = 7;
      else if (has(e.h, a)) s = 5;
      else if (has(e.d, a)) s = 4;
      else if (has(e.n, a)) s = 2;
      else if (a.length >= 3 && e.n.indexOf(a) >= 0) s = 1;
      if (a !== w) s = s * 0.9;
      if (s > best) best = s;
    });
    if (!best && w.length >= 5) { // erratas: una letra de más, de menos o cambiada en el título
      for (var i = 0; i < e.tw.length; i++) { var x = e.tw[i]; if (x.length >= 4 && (lev1(w, x) || (x.length > w.length && lev1(w, x.slice(0, w.length))))) { best = 6; break; } }
    }
    return best;
  }
  function search(q) {
    var words = norm(q).split(/\s+/).filter(function (w) { return w && !STOP[w]; });
    if (!words.length) return { hits: [], partial: false, words: [] };
    var all = [], some = [];
    IDX.forEach(function (e) {
      var tot = 0, n = 0;
      words.forEach(function (w) { var s = termScore(e, w); if (s) { tot += s; n++; } });
      if (!n) return;
      var phrase = words.length > 1 && e.t.indexOf(words.join(" ")) >= 0 ? 8 : 0;
      var r = { p: e.p, s: tot + phrase + (e.p.l ? -0.5 : 0) };
      if (n === words.length) all.push(r); else { r.s = r.s * n / words.length; some.push(r); }
    });
    var by = function (a, b) { return b.s - a.s; };
    if (all.length) return { hits: all.sort(by), partial: false, words: words };
    return { hits: some.sort(by), partial: some.length > 0, words: words };
  }
  function href(p) { return p.u; }
  function mark(text, words) { // resalta todas las palabras buscadas (posiciones del texto normalizado = texto original)
    var src = norm(text), on = new Array(text.length + 1).join("0").split("");
    words.forEach(function (w) {
      if (w.length < 2) return;
      var i = src.indexOf(w);
      while (i >= 0) { if (i === 0 || /[ -]/.test(src[i - 1])) for (var j = i; j < i + w.length; j++) on[j] = "1"; i = src.indexOf(w, i + 1); }
    });
    var out = "", open = false;
    for (var k = 0; k < text.length; k++) {
      if (on[k] === "1" && !open) { out += "<mark>"; open = true; }
      if (on[k] !== "1" && open) { out += "</mark>"; open = false; }
      out += esc(text[k]);
    }
    return out + (open ? "</mark>" : "");
  }
  function snippet(p, words) {
    var d = p.d || "";
    return d.length > 150 ? d.slice(0, 150).replace(/\s+\S*$/, "") + "…" : d;
  }
  function item(r, words, i) {
    var p = r.p;
    return '<a role="option" id="srch-o' + i + '" href="' + esc(href(p)) + '"' + (p.l ? ' hreflang="es"' : "") + '><span class="srch-k">' + esc(p.k || "") + '</span><b>' + mark(p.t, words) + "</b><small>" + esc(snippet(p, words)) + "</small></a>";
  }

  // ---------- estilos ----------
  var css =
    ".srch-pop{position:absolute;left:0;right:0;top:100%;background:#fff;border-bottom:1px solid var(--line);box-shadow:0 14px 30px rgba(10,40,36,.14);z-index:60;padding:14px max(16px,env(safe-area-inset-right,0px)) 16px max(16px,env(safe-area-inset-left,0px))}" +
    ".srch-pop[hidden]{display:none}.srch-in{max-width:760px;margin:0 auto;position:relative}" +
    ".srch-row{display:flex;gap:8px}.srch-row input{flex:1;min-width:0;font:inherit;font-size:17px;padding:11px 14px;border:1.5px solid #205466;border-radius:12px;background:#fff;color:var(--ink)}" +
    ".srch-row input:focus{outline:none;box-shadow:0 0 0 3px rgba(32,84,102,.2)}.srch-x{font:inherit;border:0;background:none;color:inherit;font-size:24px;line-height:1;padding:0 8px;cursor:pointer}" +
    ".srch-list{margin-top:8px;max-height:min(62vh,520px);overflow:auto;border-radius:12px}.srch-list a{display:block;padding:9px 12px;border-radius:10px;text-decoration:none;color:inherit}" +
    ".srch-list a:hover,.srch-list a.on{background:rgba(32,84,102,.09)}.srch-list b{display:block;font-size:15.5px}.srch-list small{display:block;font-size:13.5px;opacity:.78;line-height:1.4}" +
    ".srch-k{display:block;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#205466;font-weight:700}.srch-list mark{background:#f3e3b5;color:inherit;border-radius:3px;padding:0 1px}" +
    ".srch-msg{padding:8px 12px;font-size:14px;opacity:.8}.srch-all{display:block;margin-top:6px;padding:9px 12px;font-weight:700;color:#205466}" +
    ".srch-drop{position:absolute;left:0;right:0;top:calc(100% + 6px);background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 14px 30px rgba(10,40,36,.16);z-index:40;padding:6px;text-align:left}.srch-drop[hidden]{display:none}" +
    ".srch-page .srch-row{max-width:760px}.srch-page .srch-list{max-height:none}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  // ---------- motor de una caja de búsqueda ----------
  function attach(input, list, opts) {
    var cur = -1, timer = null;
    opts = opts || {};
    function render() {
      var v = input.value.trim();
      if (norm(v).replace(/\s/g, "").length < 3) {
        list.innerHTML = opts.hintAlways || v ? '<div class="srch-msg">' + TX.hint + "</div>" : "";
        list.hidden = !(opts.hintAlways || v); cur = -1; return;
      }
      load().then(function () {
        var r = search(v), max = opts.max || 8;
        var html = r.partial ? '<div class="srch-msg">' + TX.partial + "</div>" : "";
        if (!r.hits.length) html += '<div class="srch-msg">' + TX.none + "</div>";
        html += r.hits.slice(0, max).map(function (h, i) { return item(h, r.words, i); }).join("");
        if (r.hits.length > max && !opts.page) html += '<a class="srch-all" href="' + esc(PAGE + PRE + "?q=" + encodeURIComponent(v)) + '">' + TX.more + " (" + TX.n(r.hits.length) + ") →</a>";
        if (opts.page) html = '<div class="srch-msg">' + TX.n(r.hits.length) + "</div>" + html;
        list.innerHTML = html; list.hidden = false; cur = -1;
      });
    }
    input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(render, 90); });
    input.addEventListener("focus", function () { if (input.value.trim()) render(); load(); });
    input.addEventListener("keydown", function (e) {
      var opts_ = list.querySelectorAll("a[href]");
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        if (!opts_.length) return; e.preventDefault();
        cur = (cur + (e.key === "ArrowDown" ? 1 : -1) + opts_.length) % opts_.length;
        opts_.forEach(function (a, i) { a.classList.toggle("on", i === cur); });
        opts_[cur].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter") {
        e.preventDefault();
        var v = input.value.trim();
        if (cur >= 0 && opts_[cur]) location.href = opts_[cur].href;
        else if (opts.page) render();
        else if (norm(v).replace(/\s/g, "").length >= 3) location.href = PAGE + PRE + "?q=" + encodeURIComponent(v);
      } else if (e.key === "Escape" && opts.onEsc) opts.onEsc();
    });
    return render;
  }

  // ---------- lupa de la cabecera (páginas interiores): abre un panel en vez de cambiar de página ----------
  var hs = document.querySelector("header.top a.hsearch");
  var top = document.querySelector("header.top");
  if (hs && top) {
    if (getComputedStyle(top).position === "static") top.style.position = "relative";
    hs.setAttribute("role", "button"); hs.setAttribute("aria-expanded", "false");
    var pop = document.createElement("div");
    pop.className = "srch-pop"; pop.hidden = true; pop.setAttribute("role", "search");
    pop.innerHTML = '<div class="srch-in"><div class="srch-row"><input type="text" inputmode="search" enterkeyhint="search" id="srch-top" autocomplete="off" spellcheck="false" aria-label="' + TX.open + '" placeholder="' + TX.ph + '" role="combobox" aria-controls="srch-top-list" aria-expanded="true"><button type="button" class="srch-x" aria-label="' + TX.close + '">×</button></div><div class="srch-list" id="srch-top-list" role="listbox" hidden></div></div>';
    top.appendChild(pop);
    var inp = pop.querySelector("input"), lst = pop.querySelector(".srch-list");
    var close = function () { pop.hidden = true; hs.setAttribute("aria-expanded", "false"); hs.focus(); };
    attach(inp, lst, { onEsc: close });
    hs.addEventListener("click", function (e) { e.preventDefault(); var o = pop.hidden; pop.hidden = !o; hs.setAttribute("aria-expanded", String(o)); if (o) { inp.focus(); load(); } });
    pop.querySelector(".srch-x").addEventListener("click", close);
    document.addEventListener("click", function (e) { if (!pop.hidden && !pop.contains(e.target) && !hs.contains(e.target)) { pop.hidden = true; hs.setAttribute("aria-expanded", "false"); } });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key !== "/" || /input|textarea|select/i.test((document.activeElement || {}).tagName || "")) return;
    var h = document.getElementById("hero-q");
    if (h) { e.preventDefault(); h.focus(); } else if (hs) { e.preventDefault(); hs.click(); }
  });

  // ---------- buscador grande de la portada ----------
  var hq = document.getElementById("hero-q");
  if (hq) {
    var form = hq.form || hq.parentNode;
    form.style.position = "relative";
    var drop = document.createElement("div");
    drop.className = "srch-drop srch-list"; drop.hidden = true; drop.setAttribute("role", "listbox");
    form.appendChild(drop);
    hq.setAttribute("placeholder", TX.ph);
    attach(hq, drop, { onEsc: function () { drop.hidden = true; } });
    document.addEventListener("click", function (e) { if (!form.contains(e.target)) drop.hidden = true; });
    form.addEventListener("submit", function (e) {
      e.preventDefault(); e.stopImmediatePropagation();
      var v = hq.value.trim(); if (norm(v).replace(/\s/g, "").length >= 3) location.href = PAGE + PRE + "?q=" + encodeURIComponent(v);
    }, true);
  }

  // ---------- página de resultados ----------
  var pg = document.getElementById("srch-page");
  if (pg) {
    pg.innerHTML = '<div class="srch-row"><input type="text" inputmode="search" enterkeyhint="search" id="srch-big" autocomplete="off" spellcheck="false" aria-label="' + TX.open + '" placeholder="' + TX.ph + '"></div><div class="srch-list" id="srch-big-list" role="listbox"></div>';
    var bi = pg.querySelector("input"), bl = pg.querySelector(".srch-list");
    var run = attach(bi, bl, { page: true, max: 60, hintAlways: true });
    var q0 = new URLSearchParams(location.search).get("q") || "";
    bi.value = q0; run(); bi.focus();
    bi.addEventListener("input", function () { try { history.replaceState(null, "", "?q=" + encodeURIComponent(bi.value.trim())); } catch (e) {} });
  }
})();

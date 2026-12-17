/* 먹고 노는 식단연구소 — app v5
   Vanilla ES6. 데이터는 data/meals.json 하나만 고치면 화면·필터·상세가 그대로 늘어난다.
   v4: 초성·동의어·오타 검색 · 재료 다중 선택(OR/AND) · 단계 타이머·조리 모드
       · 준비물 체크 · 실패 복구/안전 주의 · 알레르기 배지 · 팩 환산 · 주간(7일) 플래너
   v5: 모바일 상세 필터 접기 · 핵심 배지만 · 랜덤 원버튼 추천 · 숟가락/종이컵 계량
       · 찜/해 먹었어요(localStorage) · 모바일 플로팅 퀵 바 · 레시피 공유 · 비공개 트래킹 */
(function () {
  "use strict";

  var STORE_KEY = "mealLab.v5";
  var LEGACY_KEYS = ["mealLab.v4", "mealLab.v3"];
  var SLOTS = [
    { id: "breakfast", label: "아침" },
    { id: "lunch", label: "점심" },
    { id: "dinner", label: "저녁" }
  ];
  var DAYS = [
    { id: "mon", label: "월" }, { id: "tue", label: "화" }, { id: "wed", label: "수" },
    { id: "thu", label: "목" }, { id: "fri", label: "금" }, { id: "sat", label: "토" },
    { id: "sun", label: "일" }
  ];
  var CHOSUNG = ["ㄱ", "ㄲ", "ㄴ", "ㄷ", "ㄸ", "ㄹ", "ㅁ", "ㅂ", "ㅃ", "ㅅ", "ㅆ",
    "ㅇ", "ㅈ", "ㅉ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"];

  var DATA = null;
  var mealIndex = {};
  var els = {};
  var toastTimer = null;
  var searchTimer = null;
  var detailState = { slug: null, pushed: false };
  var scores = {};
  var SYN = {};
  var PAGE_SIZE = 10;
  var lastFilterSig = null;

  function emptyPlan() { return { breakfast: null, lunch: null, dinner: null }; }
  function emptyWeek() {
    var w = {};
    DAYS.forEach(function (d) { w[d.id] = emptyPlan(); });
    return w;
  }

  var state = {
    goal: "health",
    ingredients: [],
    ingMode: "or",
    situations: [],
    tools: [],
    q: "",
    sort: "default",
    servings: 1,
    view: "today",
    day: "mon",
    plan: emptyPlan(),
    week: emptyWeek(),
    checks: {},
    onlyFavs: false,
    advOpen: null,
    page: 1
  };

  /* ── 저장 ─────────────────────────────── */
  function readPlan(src) {
    var out = emptyPlan();
    if (!src || typeof src !== "object") return out;
    SLOTS.forEach(function (s) {
      var v = src[s.id];
      if (v && typeof v.mealId === "string") {
        out[s.id] = { mealId: v.mealId, servings: Math.min(4, Math.max(1, parseInt(v.servings, 10) || 1)) };
      }
    });
    return out;
  }

  function load() {
    var raw = null;
    try {
      raw = localStorage.getItem(STORE_KEY);
      for (var k = 0; !raw && k < LEGACY_KEYS.length; k += 1) raw = localStorage.getItem(LEGACY_KEYS[k]);
    } catch (e) { return; }
    if (!raw) return;
    try {
      var saved = JSON.parse(raw);
      if (!saved || typeof saved !== "object") return;
      if (saved.goal) state.goal = saved.goal;
      if (Array.isArray(saved.ingredients)) state.ingredients = saved.ingredients.filter(function (x) { return typeof x === "string"; });
      else if (saved.ingredient && saved.ingredient !== "all") state.ingredients = [saved.ingredient];
      if (saved.ingMode === "and") state.ingMode = "and";
      if (Array.isArray(saved.situations)) state.situations = saved.situations;
      if (Array.isArray(saved.tools)) state.tools = saved.tools;
      if (saved.sort) state.sort = saved.sort;
      if (saved.servings) state.servings = saved.servings;
      if (saved.view === "week") state.view = "week";
      if (saved.day && DAYS.some(function (d) { return d.id === saved.day; })) state.day = saved.day;
      if (saved.plan) state.plan = readPlan(saved.plan);
      if (saved.week && typeof saved.week === "object") {
        DAYS.forEach(function (d) { state.week[d.id] = readPlan(saved.week[d.id]); });
      }
      if (saved.checks && typeof saved.checks === "object") state.checks = saved.checks;
      if (saved.onlyFavs) state.onlyFavs = true;
    } catch (e) { /* 저장값이 깨졌으면 기본값으로 시작한다 */ }
  }

  function save() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { /* 저장이 막힌 경우 */ }
  }

  /* ── 도우미 ───────────────────────────── */
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function num(n, digits) {
    var d = typeof digits === "number" ? digits : 0;
    return Number(n).toLocaleString("ko-KR", { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  function mealById(id) { return mealIndex[id] || null; }
  function goalById(id) {
    for (var i = 0; i < DATA.goals.length; i++) if (DATA.goals[i].id === id) return DATA.goals[i];
    return DATA.goals[0];
  }
  function ingredientById(id) {
    for (var i = 0; i < DATA.ingredients.length; i++) if (DATA.ingredients[i].id === id) return DATA.ingredients[i];
    return DATA.ingredients[0];
  }
  function situationById(id) {
    for (var i = 0; i < DATA.situations.length; i++) if (DATA.situations[i].id === id) return DATA.situations[i];
    return null;
  }
  function toolById(id) {
    for (var i = 0; i < DATA.tools.length; i++) if (DATA.tools[i].id === id) return DATA.tools[i];
    return null;
  }
  function dayLabel(id) {
    for (var i = 0; i < DAYS.length; i++) if (DAYS[i].id === id) return DAYS[i].label + "요일";
    return "";
  }
  var ROOT = (function () {
    var p = location.pathname;
    if (/index\.html?$/i.test(p)) return p.replace(/index\.html?$/i, "");
    return p.replace(/[^/]*$/, "");
  })();

  function pageUrl(rel) { return ROOT + rel; }
  function asset(src) { return /^(data:|https?:)/.test(src) ? src : ROOT + src; }
  function minutes(t) {
    var m = /(\d+)/.exec(t || "");
    return m ? parseInt(m[1], 10) : 99;
  }
  function toast(msg) {
    var t = els.toast;
    if (!t) return;
    t.textContent = msg;
    t.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove("is-on"); }, 1900);
  }

  /* ── 가정용 계량(숟가락·종이컵) ─────────── */
  var MEASURE_CANDIDATES = [];
  (function () {
    var fr = [[0, ""], [0.25, "\u00bc"], [1 / 3, "\u2153"], [0.5, "\u00bd"], [2 / 3, "\u2154"], [0.75, "\u00be"]];
    for (var n = 0; n <= 20; n += 1) {
      for (var i = 0; i < fr.length; i += 1) {
        var v = Math.round((n + fr[i][0]) * 10000) / 10000;
        if (v <= 0) continue;
        MEASURE_CANDIDATES.push([v, n ? String(n) + fr[i][1] : fr[i][1]]);
      }
    }
  })();

  function fmtQty(q) {
    var best = null;
    for (var i = 0; i < MEASURE_CANDIDATES.length; i += 1) {
      var c = MEASURE_CANDIDATES[i];
      var err = Math.abs(c[0] - q) / q;
      if (!best || err < best[0] - 1e-9) best = [err, c[1]];
    }
    if (!best || best[0] > 0.25) return null;
    return (best[0] > 0.02 ? "약 " : "") + best[1];
  }

  function measureOf(amount, unit, name) {
    if (amount === null || amount === undefined) return "";
    var cfg = (DATA && DATA.measure) || {};
    var tbspMl = cfg.tbspMl || 15;
    var cupMl = cfg.cupMl || 200;
    var per = (cfg.perTbsp || {})[name];
    var ml = null;
    var tbsp = null;
    if (unit === "ml") { ml = Number(amount); tbsp = ml / tbspMl; }
    else if (unit === "g" && per) { tbsp = Number(amount) / per; }
    else return "";
    if (ml !== null && ml / cupMl >= 0.24) {
      var cups = fmtQty(ml / cupMl);
      if (cups) return cups + "종이컵";
    }
    var q = tbsp >= 0.75 ? fmtQty(tbsp) : fmtQty(tbsp * 3);
    if (!q) return "";
    return q + (tbsp >= 0.75 ? "큰술" : "작은술");
  }

  function measureTip(mealId) {
    var line = (DATA.measure && DATA.measure.note) || "";
    return '<p class="measure__note">\ud83e\udd44 ' + esc(line) +
      " — 주방 저울이 없어도 숟가락·종이컵으로 따라 만들 수 있어요.</p>";
  }

  function recipeShareUrl(id) {
    try {
      return new URL(pageUrl("recipes/" + id + ".html"), location.href).href;
    } catch (e) {
      return pageUrl("recipes/" + id + ".html");
    }
  }

  /* ── 초성·동의어·오타 검색 ────────────── */
  function chosung(str) {
    var out = "";
    for (var i = 0; i < str.length; i++) {
      var c = str.charCodeAt(i);
      if (c >= 0xAC00 && c <= 0xD7A3) out += CHOSUNG[Math.floor((c - 0xAC00) / 588)];
      else if (/[a-z0-9]/.test(str[i])) out += str[i];
    }
    return out;
  }
  function isChosung(t) { return /^[ㄱ-ㅎ]+$/.test(t); }

  function lev(a, b) {
    if (Math.abs(a.length - b.length) > 1) return 9;
    var prev = [], cur, i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      cur = [i];
      for (j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      }
      prev = cur;
    }
    return prev[b.length];
  }

  function buildSearch() {
    SYN = {};
    var groups = (DATA.search && DATA.search.synonyms) || [];
    groups.forEach(function (g) {
      g.forEach(function (w) {
        var k = String(w).toLowerCase();
        SYN[k] = SYN[k] || [];
        g.forEach(function (x) { if (SYN[k].indexOf(x) < 0) SYN[k].push(x); });
      });
    });

    mealIndex = {};
    DATA.meals.forEach(function (m) {
      mealIndex[m.id] = m;
      var tagLabels = m.tags.map(function (t) { var s = situationById(t); return s ? s.label : ""; });
      var toolLabels = m.tools.map(function (t) { var s = toolById(t); return s ? s.label : ""; });
      var fields = [
        { text: m.name, w: 10, cho: true },
        { text: m.subtitle, w: 7, cho: true },
        { text: m.ingredients.map(function (i) { return i.name; }).join(" "), w: 5, cho: true },
        { text: tagLabels.join(" "), w: 4, cho: false },
        { text: toolLabels.join(" "), w: 3, cho: true },
        { text: m.headline, w: 2, cho: false }
      ];
      m._search = fields.map(function (f) {
        var text = String(f.text || "").toLowerCase();
        var words = text.split(/[\s·,()\/]+/).filter(Boolean);
        return { text: text, w: f.w, cho: f.cho, choWords: words.map(chosung), words: words };
      });
    });
  }

  function fieldScore(token, f, allowTypo) {
    var s = 0;
    if (f.text.indexOf(token) >= 0) return f.w;
    if (f.cho && isChosung(token)) {
      for (var c = 0; c < f.choWords.length; c++) {
        if (f.choWords[c].indexOf(token) === 0) return f.w * 0.9;
      }
    }
    var alts = SYN[token] || [];
    for (var i = 0; i < alts.length; i++) {
      var alt = String(alts[i]).toLowerCase();
      if (alt !== token && f.text.indexOf(alt) >= 0) return f.w * 0.8;
    }
    if (allowTypo && token.length >= 2 && !isChosung(token)) {
      for (var j = 0; j < f.words.length; j++) {
        var wd = f.words[j];
        if (Math.abs(wd.length - token.length) <= 1 && lev(token, wd) <= 1) return f.w * 0.6;
      }
    }
    return s;
  }

  function tokensOf(q) {
    return String(q || "").toLowerCase().replace(/[?!.,]/g, " ").split(/\s+/).filter(Boolean);
  }

  function searchScore(meal, tokens, allowTypo) {
    var total = 0;
    for (var t = 0; t < tokens.length; t++) {
      var token = tokens[t];
      var best = 0;
      for (var i = 0; i < meal._search.length; i++) {
        var s = fieldScore(token, meal._search[i], allowTypo);
        if (s > best) best = s;
      }
      if (!best) return 0;
      total += best;
    }
    return total;
  }

  /* ── 재료 구매 칩 (쇼핑커넥트 연결) ──── */
  function roleClass(role) {
    if (role === "주재료") return "main";
    if (role === "양념") return "sauce";
    return "sub";
  }

  function visualHtml(v) {
    var s = String(v || "");
    if (/\.(svg|png|jpe?g|webp)$/i.test(s)) {
      return '<img src="' + esc(s) + '" alt="" loading="lazy">';
    }
    return '<span class="buy__emoji">' + esc(s) + "</span>";
  }

  function isAffiliateCoupang(href) {
    // lptag 파라미터 또는 단일 상품 단축 링크(link.coupang.com/a/)는 제휴 링크
    return href.indexOf("lptag=") >= 0 || href.indexOf("https://link.coupang.com/a/") === 0;
  }

  function brandHref(kind, it) {
    var direct = kind === "coupang" ? it.coupangUrl : it.connectUrl;
    if (direct) return { href: direct, pending: kind === "coupang" ? !isAffiliateCoupang(direct) : false };
    var cfg = DATA.buy || {};
    var tpl = (kind === "coupang" ? cfg.coupangUrl : cfg.connectUrl) || "";
    var href = tpl.replace("{query}", encodeURIComponent(it.name));
    // 쿠팡 검색 링크도 파트너스 태그(lptag)가 붙어 있으면 제휴 링크로 본다
    return { href: href, pending: kind === "coupang" ? !isAffiliateCoupang(href) : true };
  }

  function amountText(it, s) {
    if (it.baseAmount === null || it.baseAmount === undefined || it.unit === "약간") return "약간";
    var v = it.baseAmount * s;
    return num(v % 1 ? Math.round(v * 10) / 10 : v) + it.unit;
  }

  function packNote(it, s) {
    var p = it.pack;
    if (!p || !p.qty || it.baseAmount === null || it.baseAmount === undefined) return "";
    if (p.unit !== it.unit) return "";
    var need = it.baseAmount * (s || 1);
    var packs = Math.max(1, Math.ceil(need / p.qty - 1e-9));
    return "약 " + packs + (p.countUnit || "팩") + "(" + (p.qtyText || "") + ")";
  }

  function brandBtn(kind, it, amount) {
    var b = brandHref(kind, it);
    var name = kind === "coupang" ? "쿠팡" : "커넥트";
    var where = kind === "coupang" ? "쿠팡에서 보기" : "네이버 쇼핑커넥트에서 보기";
    var cfg = DATA.buy || {};
    return '<a class="brandbtn brandbtn--' + kind + (b.pending ? " is-pending" : "") + '"' +
      ' href="' + esc(b.href) + '" target="_blank" rel="' + (b.pending ? "" : "sponsored ") + 'nofollow noopener"' +
      ' data-aff="' + kind + '" data-item="' + esc(it.name) + '"' +
      ' aria-label="' + esc(it.name + " " + amount + " " + where) + '"' +
      ' title="' + esc(b.pending ? (cfg.pending || "제휴 링크 연결 대기") + " · " + where : where) + '">' +
      name + "</a>";
  }

  function miniBtn(kind, it, amount) {
    var b = brandHref(kind, it);
    var name = kind === "coupang" ? "쿠팡" : "커넥트";
    var where = kind === "coupang" ? "쿠팡에서 보기" : "네이버 쇼핑커넥트에서 보기";
    return '<a class="mini mini--' + kind + '" href="' + esc(b.href) + '" target="_blank" rel="' +
      (b.pending ? "" : "sponsored ") + 'nofollow noopener" data-aff="' + kind + '" data-item="' + esc(it.name) +
      '" title="' + esc(it.name + " " + where) + '">' + name + "</a>";
  }

  function buyRow(it, s) {
    var amount = amountText(it, s);
    var pack = packNote(it, s);
    var measure = "";
    if (it.baseAmount !== null && it.baseAmount !== undefined && it.unit !== "약간") {
      var txt = s === 1 && it.measure ? it.measure : measureOf(it.baseAmount * s, it.unit, it.name);
      if (txt) measure = ' <small class="buy-row__measure">(' + esc(txt) + ")</small>";
    }
    return '<div class="buy-row">' +
      '<span class="buy-row__tile buy__tile--' + roleClass(it.role) + '" aria-hidden="true">' + visualHtml(it.visual) + "</span>" +
      '<span class="buy-row__body">' +
        '<span class="buy-row__role">' + esc(it.role) + "</span>" +
        '<span class="buy-row__name">' + esc(it.name) + "</span>" +
      "</span>" +
      '<span class="buy-row__amt">' + esc(amount) + measure +
        (pack ? '<small class="buy-row__pack">' + esc(pack) + "</small>" : "") +
      "</span>" +
      '<span class="buy-row__links">' + brandBtn("coupang", it, amount) + brandBtn("connect", it, amount) + "</span>" +
      "</div>";
  }

  function mealkitHtml(meal) {
    var mk = meal.mealkit;
    if (!mk) return "";
    var cfg = DATA.buy || {};
    var pending = !mk.url;
    var href = mk.url || (cfg.mealkitFallbackUrl || "https://search.shopping.naver.com/search/all?query={query}")
      .replace("{query}", encodeURIComponent(mk.name));
    return '<section class="mealkit">' +
      '<div class="mealkit__head">' +
        "<h3>완제품 · 밀키트 바로 구매</h3>" +
        "<span>귀찮을 때 한 번에</span>" +
      "</div>" +
      '<a class="mealkit__card' + (pending ? " is-pending" : "") + '" href="' + esc(href) + '" target="_blank" rel="' +
        (pending ? "" : "sponsored ") + 'nofollow noopener" data-aff="mealkit" data-item="' + esc(mk.name) + '">' +
        '<span class="mealkit__tile" aria-hidden="true">' + visualHtml(mk.visual) + "</span>" +
        '<span class="mealkit__body">' +
          '<span class="mealkit__label">' + (pending ? "추천 밀키트 · 링크 준비 중" : "추천 밀키트") + "</span>" +
          '<span class="mealkit__name">' + esc(mk.name) + "</span>" +
          '<span class="mealkit__desc">' + esc(mk.desc) + "</span>" +
        "</span>" +
        '<span class="mealkit__cta">바로 구매 ↗</span>' +
      "</a>" +
      '<p class="mealkit__note">' + esc(cfg.mealkitNote || "") + "</p>" +
    "</section>";
  }

  function youtubeHtml(meal) {
    var yt = meal.youtube || {};
    if (yt.id) {
      var stamps = "";
      if (yt.timestamps && yt.timestamps.length) {
        stamps = '<ul class="yt__stamps">' + yt.timestamps.map(function (st) {
          return '<li><a href="https://www.youtube.com/watch?v=' + esc(yt.id) + "&t=" + st.time +
            '" target="_blank" rel="noopener">' + esc(st.label) + " <span>" +
            Math.floor(st.time / 60) + ":" + String(st.time % 60).padStart(2, "0") + "</span></a></li>";
        }).join("") + "</ul>";
      }
      return '<section class="block"><h3>유튜브 참고 영상 <small>다른 채널의 조리 영상</small></h3>' +
        '<div class="yt"><a class="yt__card" href="https://www.youtube.com/watch?v=' + esc(yt.id) +
        '" target="_blank" rel="noopener"><span class="yt__play" aria-hidden="true">▶</span>' +
        '<span class="yt__body"><span class="yt__label">참고 영상 · 유튜브에서 열기</span>' +
        '<span class="yt__title">' + esc(yt.title || "") + "</span>" +
        '<span class="yt__ch">' + esc(yt.channel || "") + "</span></span></a>" + stamps +
        '<p class="yt__note">영상은 다른 채널의 레시피로, 이 페이지의 재료·수치는 우리 기준으로 다시 계산했습니다.</p></div></section>';
    }
    var q = meal.name + " 레시피";
    return '<section class="block"><h3>유튜브 참고 영상 <small>슬롯 준비 중</small></h3>' +
      '<div class="yt yt--empty"><p>이 레시피의 참고 영상은 아직 비어 있어요. 영상이 준비되면 조리 순서와 타임스탬프가 여기에 붙습니다.</p>' +
      '<a class="yt__search" href="https://www.youtube.com/results?search_query=' + encodeURIComponent(q) +
      '" target="_blank" rel="noopener">유튜브에서 ‘' + esc(q) + "’ 검색 ↗</a></div></section>";
  }

  /* ── 필터 ─────────────────────────────── */
  function categoryNames(id) {
    var cat = ingredientById(id);
    return (cat && cat.matchNames) || [];
  }

  function hasCategory(meal, id) {
    var names = categoryNames(id);
    for (var i = 0; i < meal.ingredients.length; i++) {
      if (names.indexOf(meal.ingredients[i].name) >= 0) return true;
    }
    return false;
  }

  function matches(meal, allowTypo) {
    if (state.onlyFavs) {
      if (!(window.MealFav && window.MealFav.hasFav(meal.id))) return false;
    } else if (meal.goalId !== state.goal) {
      return false;
    }
    if (state.ingredients.length) {
      var hits = state.ingredients.map(function (id) { return hasCategory(meal, id); });
      var ok = state.ingMode === "and"
        ? hits.every(function (v) { return v; })
        : hits.some(function (v) { return v; });
      if (!ok) return false;
    }
    for (var i = 0; i < state.situations.length; i++) {
      if (meal.tags.indexOf(state.situations[i]) < 0) return false;
    }
    for (var j = 0; j < state.tools.length; j++) {
      if (meal.tools.indexOf(state.tools[j]) < 0) return false;
    }
    if (state.q) {
      var score = searchScore(meal, tokensOf(state.q), !!allowTypo);
      if (!score) return false;
      scores[meal.id] = score;
    }
    return true;
  }

  function filtered() {
    scores = {};
    var list = DATA.meals.filter(function (m) { return matches(m, false); });
    if (!list.length && state.q) {
      scores = {};
      list = DATA.meals.filter(function (m) { return matches(m, true); });
    }
    var sort = state.sort;
    if (sort === "kcal") list.sort(function (a, b) { return a.nutrition.kcal - b.nutrition.kcal; });
    else if (sort === "protein") list.sort(function (a, b) { return b.nutrition.protein - a.nutrition.protein; });
    else if (sort === "time") list.sort(function (a, b) { return minutes(a.time) - minutes(b.time); });
    else if (state.q) list.sort(function (a, b) { return (scores[b.id] || 0) - (scores[a.id] || 0); });
    return list;
  }

  /* ── 카드 ─────────────────────────────── */
  function cardHtml(meal, opts) {
    opts = opts || {};
    var g = goalById(meal.goalId);
    var n = meal.nutrition;
    var tool = toolById(meal.tools[0]);
    var tags = meal.tags.slice(0, 2).map(function (t) {
      var s = situationById(t);
      return s ? '<span class="tag tag--sit">' + s.emoji + " " + esc(s.label) + "</span>" : "";
    }).join("");
    return '<article class="card' + (opts.reco ? " card--reco" : "") + '" data-goal="' + esc(meal.goalId) + '" data-meal="' + esc(meal.id) + '">' +
      '<a class="card__link" href="' + esc(pageUrl("recipes/" + meal.id + ".html")) + '" data-dish="' + esc(meal.id) + '">' +
        '<figure class="card__media">' +
          '<img src="' + esc(asset(meal.image.src)) + '" alt="' + esc(meal.image.alt) + '" width="1000" height="667" loading="lazy" decoding="async">' +
          '<span class="card__goal">' + esc(g.emoji) + " " + esc(g.label) + "</span>" +
          (opts.rank ? '<span class="card__rank">' + opts.rank + "</span>" : "") +
        "</figure>" +
        '<div class="card__body">' +
          '<h3 class="card__name">' + esc(meal.name) + "</h3>" +
          '<p class="card__sub">' + esc(meal.subtitle) + "</p>" +
          '<p class="card__meta"><b>' + num(n.kcal) + " kcal</b><span>단백질 " + num(n.protein, 1) + "g</span>" +
          "<span>🕒 " + esc(meal.time) + '</span><span class="card__meta-tool">' + esc(tool ? tool.emoji + " " + tool.label : "") + "</span></p>" +
          '<p class="card__tags">' + tags + "</p>" +
        "</div>" +
      "</a>" +
      '<button type="button" class="card__fav" data-fav="' + esc(meal.id) + '" data-name="' + esc(meal.name) +
        '" aria-pressed="false" aria-label="찜하기: ' + esc(meal.name) + '"><span aria-hidden="true">⭐</span></button>' +
    "</article>";
  }

  function renderChips() {
    if (els.goalChips) {
      els.goalChips.innerHTML = DATA.goals.map(function (g) {
        return '<button type="button" class="fchip' + (g.id === state.goal ? " is-active" : "") +
          '" data-goal="' + esc(g.id) + '" aria-pressed="' + (g.id === state.goal) + '">' +
          esc(g.emoji) + " " + esc(g.label) + "</button>";
      }).join("");
    }
    if (els.ingChips) {
      var all = state.ingredients.length === 0;
      var chips = ['<button type="button" class="fchip' + (all ? " is-active" : "") +
        '" data-ing="all" aria-pressed="' + all + '">🍽 전체</button>'];
      DATA.ingredients.forEach(function (i) {
        var on = state.ingredients.indexOf(i.id) >= 0;
        chips.push('<button type="button" class="fchip' + (on ? " is-active" : "") + '" data-ing="' + esc(i.id) +
          '" aria-pressed="' + on + '">' + esc(i.emoji) + " " + esc(i.label) + "</button>");
      });
      els.ingChips.innerHTML = chips.join("");
    }
    if (els.ingMode) {
      var many = state.ingredients.length >= 2;
      els.ingMode.hidden = !many;
      els.ingMode.innerHTML = many
        ? '<span class="ingmode__label">선택한 재료를</span>' +
          '<button type="button" data-ingmode="or" class="' + (state.ingMode === "or" ? "is-active" : "") + '">하나라도</button>' +
          '<button type="button" data-ingmode="and" class="' + (state.ingMode === "and" ? "is-active" : "") + '">모두</button>' +
          '<span class="ingmode__label">포함</span>'
        : "";
    }
    if (els.sitChips) {
      els.sitChips.innerHTML = DATA.situations.map(function (s) {
        var on = state.situations.indexOf(s.id) >= 0;
        return '<button type="button" class="fchip' + (on ? " is-active" : "") + '" data-sit="' + esc(s.id) +
          '" aria-pressed="' + on + '" title="' + esc(s.hint) + '">' + esc(s.emoji) + " " + esc(s.label) + "</button>";
      }).join("");
    }
    if (els.toolChips) {
      els.toolChips.innerHTML = DATA.tools.map(function (t) {
        var on = state.tools.indexOf(t.id) >= 0;
        return '<button type="button" class="fchip' + (on ? " is-active" : "") + '" data-tool="' + esc(t.id) +
          '" aria-pressed="' + on + '" title="' + esc(t.hint) + '">' + esc(t.emoji) + " " + esc(t.label) + "</button>";
      }).join("");
    }
    document.body.dataset.goal = state.goal;
    syncQuickStart();
    if (els.goalBadge) {
      var g = goalById(state.goal);
      els.goalBadge.textContent = g.emoji + " " + g.label;
    }
    renderAdv();
  }

  function summary() {
    var bits = [];
    if (state.onlyFavs) bits.push("⭐ 찜한 요리");
    else bits.push(goalById(state.goal).label);
    if (state.ingredients.length) {
      bits.push(state.ingredients.map(function (id) { return ingredientById(id).label; }).join(" + ") +
        (state.ingMode === "and" ? " 모두" : ""));
    }
    state.situations.forEach(function (s) { var o = situationById(s); if (o) bits.push(o.label); });
    state.tools.forEach(function (s) { var o = toolById(s); if (o) bits.push(o.label); });
    if (state.q) bits.push("‘" + state.q + "’");
    return bits.join(" · ");
  }

  function renderList() {
    var list = filtered();
    var sig = filterSignature();
    if (sig !== lastFilterSig) { lastFilterSig = sig; state.page = 1; }

    var split = splitRecs(list);
    renderReco(split.recs);
    var rest = split.rest;
    var pages = Math.max(1, Math.ceil(rest.length / PAGE_SIZE));
    if (state.page > pages) state.page = pages;
    if (state.page < 1) state.page = 1;
    var start = (state.page - 1) * PAGE_SIZE;
    var pageItems = rest.slice(start, start + PAGE_SIZE);

    if (els.cards) els.cards.innerHTML = pageItems.map(function (m) { return cardHtml(m); }).join("");
    if (els.cards && window.MealFav) window.MealFav.sync(els.cards);
    if (els.resultsTitle) els.resultsTitle.textContent = summary();
    if (els.resultsSub) {
      var avg = list.length
        ? num(Math.round(list.reduce(function (a, m) { return a + m.nutrition.kcal; }, 0) / list.length))
        : 0;
      if (!list.length) els.resultsSub.textContent = "조건에 맞는 레시피가 없습니다";
      else if (pages > 1) {
        els.resultsSub.textContent = (start + 1) + "–" + (start + pageItems.length) + " / " +
          rest.length + "가지 · 평균 " + avg + " kcal";
      } else {
        els.resultsSub.textContent = list.length + "가지 · 1인분 평균 " + avg + " kcal";
      }
    }
    if (els.empty) els.empty.hidden = list.length > 0;
    if (els.cards) els.cards.hidden = pageItems.length === 0;
    renderPager(pages);
    renderQuick();
  }

  /* ── 오늘의 추천(날짜·필터 기준) + 페이지 넘김 ── */
  function filterSignature() {
    return [state.goal, state.ingredients.join(","), state.ingMode,
      state.situations.join(","), state.tools.join(","), state.q, state.sort,
      state.onlyFavs ? 1 : 0].join("|");
  }

  function dayStamp() {
    var d = new Date();
    return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate();
  }

  function dayStampKr() {
    var d = new Date();
    var wd = ["일", "월", "화", "수", "목", "금", "토"][d.getDay()];
    return (d.getMonth() + 1) + "월 " + d.getDate() + "일 " + wd + "요일";
  }

  function hash32(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i += 1) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  /* 목록에서 오늘 날짜 + 현재 필터로 고정되는 2종을 뽑고, 나머지를 돌려준다.
     날짜가 바뀌면 추천도 바뀐다. 한 끼 메뉴로 볼 만한 것(단백질 20g 이상)을
     우선하고, 두 장은 가능하면 서로 다른 재료 축에서 고른다. */
  function splitRecs(list) {
    if (list.length < 4) return { recs: [], rest: list };
    var seed = [dayStamp(), state.goal, state.ingredients.join(","),
      state.situations.join(","), state.tools.join(","), state.q, state.sort].join("|");
    var mains = list.filter(function (m) { return m.nutrition.protein >= 20 && m.nutrition.kcal >= 250; });
    var pool = mains.length >= 2 ? mains : list;
    var ranked = pool.map(function (m, i) {
      return { m: m, i: i, k: hash32(seed + "#" + m.id) };
    }).sort(function (a, b) { return a.k - b.k || a.i - b.i; });
    var first = ranked[0].m;
    var second = null;
    for (var i = 1; i < ranked.length; i += 1) {
      if (ranked[i].m.ingredientId !== first.ingredientId) { second = ranked[i].m; break; }
    }
    if (!second && ranked.length > 1) second = ranked[1].m;
    var recs = second ? [first, second] : [first];
    var rest = list.filter(function (m) { return recs.indexOf(m) < 0; });
    return { recs: recs, rest: rest };
  }

  function renderReco(recs) {
    if (!els.reco) return;
    els.reco.hidden = !recs.length;
    if (!recs.length) {
      if (els.recoCards) els.recoCards.innerHTML = "";
      return;
    }
    if (els.recoCards) {
      els.recoCards.innerHTML = recs.map(function (m, i) {
        return cardHtml(m, { reco: true, rank: i + 1 });
      }).join("");
      if (window.MealFav) window.MealFav.sync(els.recoCards);
    }
    if (els.recoHint) els.recoHint.textContent = dayStampKr() + " · " + summary();
  }

  function renderPager(pages) {
    if (!els.pager) return;
    var show = pages > 1;
    els.pager.hidden = !show;
    if (!show) return;
    if (els.pageNow) els.pageNow.textContent = state.page;
    if (els.pageTotal) els.pageTotal.textContent = pages;
    els.pager.setAttribute("aria-label", "레시피 페이지 이동 (" + state.page + " / " + pages + ")");
    var prev = $('[data-page="prev"]', els.pager);
    var next = $('[data-page="next"]', els.pager);
    if (prev) prev.disabled = state.page <= 1;
    if (next) next.disabled = state.page >= pages;
  }

  /* ── 맨 위로 버튼 ─────────────────────────────────
     하단 플로팅 바와 겹치지 않게 CSS에서 바 위에 띄워 둔다. */
  function setupToTop() {
    var btn = document.getElementById("toTop");
    if (!btn) return;
    var ticking = false;
    function sync() {
      var y = window.pageYOffset || document.documentElement.scrollTop || 0;
      btn.hidden = y < 520;
      ticking = false;
    }
    window.addEventListener("scroll", function () {
      if (ticking) return;
      ticking = true;
      if (window.requestAnimationFrame) window.requestAnimationFrame(sync); else sync();
    }, { passive: true });
    btn.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
      if (window.MealTrack) window.MealTrack.event("to_top", {});
    });
    sync();
  }

  /* ── 상세 ─────────────────────────────── */
  function stepsHtmlOf(meal) {
    return meal.steps.map(function (st, i) {
      var im = meal.stepImages && meal.stepImages[i];
      var timer = st.timer ? window.MealKit.timerHtml(st.timer) : "";
      return '<li class="step" id="step-' + (i + 1) + '" data-step="' + (i + 1) + '">' +
        '<div class="step__main"><p class="step__text">' + esc(st.text) + "</p>" + timer + "</div>" +
        (im ? '<figure class="step__figure"><img src="' + esc(asset(im.src)) + '" alt="' + esc(im.alt) +
          '" width="480" height="320" loading="lazy" decoding="async"></figure>' : "") +
        "</li>";
    }).join("");
  }

  function detailHtml(meal) {
    var goal = goalById(meal.goalId);
    var ing = ingredientById(meal.ingredientId);
    var n = meal.nutrition;
    var s = state.servings;
    var kcalAll = Math.round(n.kcal * s);
    var buyNote = (DATA.buy && DATA.buy.disclosure) || "";

    var buyHtml = meal.ingredients.map(function (it) { return buyRow(it, s); }).join("");
    var stepsHtml = stepsHtmlOf(meal);
    var hiHtml = meal.highlights.map(function (t) { return "<li>" + esc(t) + "</li>"; }).join("");
    var tipHtml = meal.tips.map(function (t) { return "<li>" + esc(t) + "</li>"; }).join("");
    var faqHtml = (meal.faq || []).map(function (f) {
      return '<details class="faq"><summary>' + esc(f.q) + "</summary><p>" + esc(f.a) + "</p></details>";
    }).join("");
    var swapHtml = (meal.swap && meal.swap.length)
      ? '<section class="block"><h3>대체 팁 <small>같은 목적, 다른 재료</small></h3><div class="swap">' +
        meal.swap.map(function (t) { return "<p>" + esc(t) + "</p>"; }).join("") + "</div></section>"
      : "";

    var pKcal = n.protein * 4, cKcal = n.carb * 4, fKcal = n.fat * 9;
    var total = pKcal + cKcal + fKcal || 1;
    var pPct = Math.round((pKcal / total) * 100);
    var cPct = Math.round((cKcal / total) * 100);
    var fPct = 100 - pPct - cPct;

    var vitd = n.vitaminD
      ? '<div class="vitd" title="농촌진흥청 국가표준식품성분표 가식부 기준">☀️ 비타민D <b>' +
        num(n.vitaminD, n.vitaminD % 1 ? 1 : 0) + "μg</b> · 하루 기준 " +
        num(Math.round((n.vitaminD / 10) * 100)) + "%</div>"
      : "";

    var slotBtns = SLOTS.map(function (sl) {
      return '<button type="button" data-slot="' + sl.id + '" aria-label="' + sl.label + '에 담기">' +
        sl.label + "에 담기</button>";
    }).join("");

    var heroHtml = meal.image
      ? '<figure class="dish__hero"><img src="' + esc(asset(meal.image.src)) + '" alt="' + esc(meal.image.alt) +
        ' 완성 사진" width="1000" height="667" fetchpriority="high" decoding="async"></figure>'
      : "";

    var tagLinks = meal.tags.map(function (t) {
      var o = situationById(t);
      return o ? '<a class="tag tag--sit" href="situations/' + esc(o.id) + '.html">' + esc(o.emoji) + " " + esc(o.label) + "</a>" : "";
    }).join("") + meal.tools.map(function (t) {
      var o = toolById(t);
      return o ? '<a class="tag tag--tool" href="equipment/' + esc(o.id) + '.html">' + esc(o.emoji) + " " + esc(o.label) + "</a>" : "";
    }).join("");

    var allergy = (meal.allergens && meal.allergens.length)
      ? '<p class="allergy"><span class="allergy__label">알레르기</span>' +
        meal.allergens.map(function (a) { return '<span class="allergy__chip">' + esc(a) + "</span>"; }).join("") +
        '<span class="allergy__note">재료명 자동 판정 · 제품 표시를 한 번 더 확인하세요</span></p>'
      : "";

    var kitHtml = '<section class="block kitblock"><h3>준비물 <small>체크하며 준비하세요</small></h3><ul class="kit" data-kit="' +
      esc(meal.id) + '">' + (meal.kit || []).map(function (k) {
        return '<li><label><input type="checkbox" data-kit-item="' + esc(k) + '"><span>' + esc(k) + "</span></label></li>";
      }).join("") + '</ul><p class="kit__note">체크 상태는 이 브라우저에만 저장됩니다.</p></section>';

    var rescueHtml = '<section class="block rescue"><h3>이럴 땐 이렇게 <small>실패 복구</small></h3><ul class="rescue">' +
      (meal.rescue || []).map(function (r) {
        return "<li><b>" + esc(r.situation) + "</b><span>" + esc(r.fix) + "</span></li>";
      }).join("") + "</ul></section>";

    var cautionHtml = '<section class="block caution"><h3>안전 주의 <small>시작 전 확인</small></h3><ul class="caution">' +
      (meal.caution || []).map(function (c) { return "<li>" + esc(c) + "</li>"; }).join("") + "</ul></section>";

    var scopeName = state.view === "today" ? "오늘" : dayLabel(state.day);

    var actsHtml = '<div class="dish__acts">' +
      '<button type="button" class="actbtn" data-fav="' + esc(meal.id) + '" data-name="' + esc(meal.name) +
        '" aria-pressed="false" aria-label="찜하기: ' + esc(meal.name) + '"><span aria-hidden="true">⭐</span><span data-fav-label>찜하기</span></button>' +
      '<button type="button" class="actbtn actbtn--cooked" data-cooked="' + esc(meal.id) + '" data-name="' + esc(meal.name) +
        '" aria-pressed="false" aria-label="해 먹었어요: ' + esc(meal.name) + '"><span aria-hidden="true">✅</span><span data-cooked-label>해 먹었어요</span></button>' +
      '<button type="button" class="actbtn actbtn--share" data-share="' + esc(meal.id) + '" data-share-title="' + esc(meal.name + " 레시피") +
        '" data-share-url="' + esc(recipeShareUrl(meal.id)) + '"><span aria-hidden="true">🔗</span>레시피 공유</button>' +
      "</div>";

    var related = DATA.meals.filter(function (x) {
      if (x.id === meal.id) return false;
      if (x.ingredientId === meal.ingredientId) return true;
      for (var i = 0; i < x.tags.length; i++) if (meal.tags.indexOf(x.tags[i]) >= 0) return true;
      return false;
    }).slice(0, 2);
    var relHtml = related.map(cardHtml).join("");

    return '<div class="detail__bar">' +
        '<button type="button" class="link-btn" id="detailBack">← 목록으로</button>' +
        '<a class="link-btn" href="' + esc(pageUrl("recipes/" + meal.id + ".html")) + '">이 레시피 페이지</a>' +
      "</div>" +
      '<div class="dish__tags">' +
        '<span class="tag tag--goal">' + esc(goal.emoji) + " " + esc(goal.label) + "</span>" +
        '<span class="tag">' + esc(ing.emoji) + " " + esc(ing.label) + "</span>" +
        '<span class="tag">🕒 ' + esc(meal.time) + "</span>" +
        '<span class="tag">난이도 ' + esc(meal.level) + "</span>" +
        '<span class="tag">1인분 ' + num(n.kcal) + " kcal</span>" +
      "</div>" +
      '<h2 class="dish__name">' + esc(meal.name) + "</h2>" +
      (meal.subtitle ? '<p class="dish__sub">' + esc(meal.subtitle) + "</p>" : "") +
      '<p class="dish__headline">' + esc(meal.headline) + "</p>" +
      heroHtml +
      '<p class="detail__tags">' + tagLinks + "</p>" +
      allergy +
      actsHtml +
      '<div class="cook__cta"><button type="button" class="btn btn--cook" data-cook-open data-recipe="' + esc(meal.id) + '">' +
        '<span aria-hidden="true">🍳</span> 조리 모드 열기<small>큰 글씨 · 단계별 타이머 · 화면 꺼짐 방지</small></button></div>' +

      '<div class="servings">' +
        '<span class="servings__label">인분</span>' +
        '<div class="stepper" role="group" aria-label="인분 수 조절">' +
          '<button type="button" data-step="-1" aria-label="1인분 줄이기"' + (s <= 1 ? " disabled" : "") + ">−</button>" +
          '<output aria-live="polite">' + s + "</output>" +
          '<button type="button" data-step="1" aria-label="1인분 늘리기"' + (s >= 4 ? " disabled" : "") + ">＋</button>" +
        "</div>" +
        '<span class="servings__total">' + s + "인분 총 <b>" + num(kcalAll) + " kcal</b></span>" +
      "</div>" +

      '<div class="nutri">' +
        '<div class="nutri__main">' +
          '<span class="nutri__kcal">' + num(n.kcal) + "</span>" +
          '<span class="nutri__unit">kcal</span>' +
          '<span class="nutri__note">' + (s > 1 ? "총 " + num(kcalAll) + " kcal" : "1인분 기준") + "</span>" +
        "</div>" +
        '<div class="nutri__grid">' +
          '<div class="nutri__item"><span>단백질</span><b>' + num(n.protein, 1) + "<i>g</i></b></div>" +
          '<div class="nutri__item"><span>지방</span><b>' + num(n.fat, 1) + "<i>g</i></b></div>" +
          '<div class="nutri__item"><span>탄수화물</span><b>' + num(n.carb, 1) + "<i>g</i></b></div>" +
          '<div class="nutri__item nutri__item--sugar"><span>당류</span><b>' + num(n.sugar, 1) + "<i>g</i></b></div>" +
        "</div>" +
      "</div>" +
      vitd +
      '<p class="nutri__src">' + esc((DATA.nutritionMeta && DATA.nutritionMeta.line) || "") + "</p>" +

      '<div class="macros">' +
        '<div class="macro macro--p"><span>단백질</span><div class="macro__track"><div class="macro__fill" style="width:' + pPct + '%"></div></div><span class="macro__pct">' + pPct + "%</span></div>" +
        '<div class="macro macro--c"><span>탄수</span><div class="macro__track"><div class="macro__fill" style="width:' + cPct + '%"></div></div><span class="macro__pct">' + cPct + "%</span></div>" +
        '<div class="macro macro--f"><span>지방</span><div class="macro__track"><div class="macro__fill" style="width:' + fPct + '%"></div></div><span class="macro__pct">' + fPct + "%</span></div>" +
      "</div>" +

      '<section class="block"><h3>필요한 재료 <small>' + s + "인분 기준 · 우측 배지로 바로 구매</small></h3>" +
        measureTip(meal.id) +
        '<div class="buy-list">' + buyHtml + "</div>" +
        '<p class="buy__note">' + esc(buyNote) + "</p>" +
      "</section>" +

      kitHtml +

      '<section class="block"><h3>조리법</h3>' +
        '<p class="steps__note">조리법과 양념은 1인분 기준이에요. 인분을 늘리면 같은 비율로 늘려 주세요.</p>' +
        '<ol class="steps">' + stepsHtml + "</ol></section>" +

      '<section class="block"><h3>왜 이렇게 먹을까</h3><ul class="checklist">' + hiHtml + "</ul></section>" +
      '<section class="block"><h3>한 끗 팁</h3><ul class="tips">' + tipHtml + "</ul></section>" +
      swapHtml + rescueHtml + cautionHtml +
      '<section class="block"><h3>자주 묻는 질문</h3><div class="faq-list">' + faqHtml + "</div></section>" +
      youtubeHtml(meal) +
      mealkitHtml(meal) +

      '<p class="steps__note" style="margin-top:14px">지금은 <b>' + esc(scopeName) + "</b> 식단에 담깁니다.</p>" +
      '<div class="actions">' + slotBtns + "</div>" +
      (relHtml ? '<section class="block"><h3>함께 보면 좋은 레시피</h3><div class="cards cards--2">' + relHtml + "</div></section>" : "");
  }

  function openDetail(slug, opts) {
    opts = opts || {};
    var meal = mealById(slug);
    if (!meal) return;
    state.servings = 1;
    detailState.slug = slug;
    els.detail.innerHTML = detailHtml(meal);
    els.detail.dataset.recipe = slug;
    if (window.MealKit) window.MealKit.hydrate(els.detail);
    if (window.MealFav) window.MealFav.sync(els.detail);
    els.detail.hidden = false;
    els.result.classList.add("is-detail");
    if (els.cards) els.cards.hidden = true;
    if (els.empty) els.empty.hidden = true;
    document.title = meal.name + " 레시피 — " + goalById(meal.goalId).label + " | 먹고 노는 식단연구소";
    if (opts.push !== false) {
      try {
        history.pushState({ dish: slug }, "", pageUrl("recipes/" + slug + ".html"));
        detailState.pushed = true;
      } catch (e) {
        detailState.pushed = false;
      }
    }
    if (opts.scroll) els.result.scrollIntoView({ block: "start", behavior: "smooth" });
    else window.scrollTo({ top: 0, behavior: "smooth" });
    if (window.MealTrack) {
      window.MealTrack.page({ page_path: pageUrl("recipes/" + slug + ".html") });
      window.MealTrack.event("view_recipe", { recipe_id: slug, recipe_name: meal.name, goal: meal.goalId });
    }
  }

  function closeDetail() {
    detailState.slug = null;
    els.detail.hidden = true;
    els.detail.innerHTML = "";
    delete els.detail.dataset.recipe;
    els.result.classList.remove("is-detail");
    if (els.cards) els.cards.hidden = false;
    renderList();
    document.title = "먹고 노는 식단연구소 · 건강식·다이어트식 교차 식단 42종";
    if (detailState.pushed) {
      detailState.pushed = false;
      history.back();
    } else {
      try { history.replaceState({}, "", ROOT); } catch (e) { /* preview.html */ }
    }
  }

  function backToList(push) {
    if (push === false) {
      detailState.slug = null;
      els.detail.hidden = true;
      els.detail.innerHTML = "";
      delete els.detail.dataset.recipe;
      els.result.classList.remove("is-detail");
      if (els.cards) els.cards.hidden = false;
      renderList();
      document.title = "먹고 노는 식단연구소 · 건강식·다이어트식 교차 식단 42종";
      return;
    }
    closeDetail();
  }

  /* ── 플래너 (오늘 + 주간 7일) ─────────── */
  function currentPlan() {
    return state.view === "today" ? state.plan : state.week[state.day];
  }

  function planTotals(plan) {
    var kcal = 0, p = 0;
    SLOTS.forEach(function (sl) {
      var e = plan[sl.id];
      if (!e) return;
      var m = mealById(e.mealId);
      if (!m) return;
      kcal += m.nutrition.kcal * e.servings;
      p += m.nutrition.protein * e.servings;
    });
    return { kcal: Math.round(kcal), protein: Math.round(p * 10) / 10 };
  }

  function weekTotals() {
    var kcal = 0, p = 0;
    DAYS.forEach(function (d) {
      var t = planTotals(state.week[d.id]);
      kcal += t.kcal;
      p += t.protein;
    });
    return { kcal: kcal, protein: Math.round(p * 10) / 10 };
  }

  function hasAny(plan) { return SLOTS.some(function (sl) { return !!plan[sl.id]; }); }

  function renderPlanTabs() {
    if (!els.planTabs) return;
    var out = ['<button type="button" class="plantab' + (state.view === "today" ? " is-active" : "") +
      (hasAny(state.plan) ? " has-plan" : "") + '" data-view="today" aria-pressed="' + (state.view === "today") + '">오늘</button>'];
    DAYS.forEach(function (d) {
      var on = state.view === "week" && state.day === d.id;
      out.push('<button type="button" class="plantab' + (on ? " is-active" : "") +
        (hasAny(state.week[d.id]) ? " has-plan" : "") + '" data-day="' + d.id + '" aria-pressed="' + on +
        '" title="' + d.label + '요일 식단">' + d.label + "</button>");
    });
    els.planTabs.innerHTML = out.join("");
  }

  function renderPlanner() {
    if (!els.slots) return;
    renderPlanTabs();
    var plan = currentPlan();
    var scope = state.view === "today" ? "오늘 식단" : dayLabel(state.day) + " 식단";
    if (els.planScope) {
      var wt = weekTotals();
      els.planScope.textContent = scope + (state.view === "week" ? " · 이번 주 7일 합계 " + num(wt.kcal) + " kcal" : "");
    }
    els.slots.innerHTML = SLOTS.map(function (sl) {
      var e = plan[sl.id];
      var m = e ? mealById(e.mealId) : null;
      if (!m) {
        return '<div class="slot slot--empty">' +
          '<span class="slot__when">' + sl.label + "</span>" +
          '<span class="slot__name">아직 비어 있어요</span>' +
          "<span></span></div>";
      }
      return '<div class="slot">' +
        '<span class="slot__when">' + sl.label + "</span>" +
        '<span class="slot__name">' + esc(m.name) +
          '<span class="slot__meta">' + e.servings + "인분 · " + num(Math.round(m.nutrition.kcal * e.servings)) + " kcal</span>" +
        "</span>" +
        '<button type="button" class="slot__del" data-remove="' + sl.id + '" aria-label="' + sl.label + ' 식단 빼기">✕</button>' +
        "</div>";
    }).join("");

    var t = planTotals(plan);
    els.planKcal.textContent = num(t.kcal) + " kcal";
    els.planKcal.title = scope + " 합계 · 단백질 " + num(t.protein, 1) + "g";
    els.planKcal.setAttribute("aria-label", scope + " 합계 " + num(t.kcal) + "킬로칼로리");
  }

  /* ── 장보기 (팩 환산 + 줄별 제휴 링크) ── */
  function shopPlans() {
    if (state.view === "today") return [state.plan];
    return DAYS.map(function (d) { return state.week[d.id]; });
  }

  function shoppingItems() {
    var map = {};
    var order = [];
    shopPlans().forEach(function (plan) {
      SLOTS.forEach(function (sl) {
        var e = plan[sl.id];
        if (!e) return;
        var m = mealById(e.mealId);
        if (!m) return;
        m.ingredients.forEach(function (it) {
          if (it.role === "양념" || it.baseAmount === null || it.baseAmount === undefined) return;
          if (!map[it.name]) {
            map[it.name] = { name: it.name, amount: 0, unit: it.unit, market: it.market, pack: it.pack, row: it };
            order.push(it.name);
          }
          map[it.name].amount += it.baseAmount * e.servings;
        });
      });
    });
    return order.map(function (k) { return map[k]; });
  }

  function renderShopping() {
    if (!els.shop) return;
    var items = shoppingItems();
    if (els.shopScope) {
      els.shopScope.textContent = state.view === "today" ? "오늘 식단 기준 · 양념 제외" : "이번 주 7일 합산 · 양념 제외";
    }
    if (!items.length) {
      els.shop.innerHTML = '<li class="shop__empty">식단을 담으면 장볼 재료가 자동으로 모입니다.</li>';
      els.shopCount.textContent = "0";
      return;
    }
    els.shop.innerHTML = items.map(function (it) {
      var done = !!state.checks[it.name];
      var qty = num(Math.round(it.amount)) + it.unit;
      var pack = packNote(it.row, 1);
      if (pack && it.amount > it.row.baseAmount) {
        var p = it.row.pack;
        var packs = Math.max(1, Math.ceil(it.amount / p.qty - 1e-9));
        pack = "약 " + packs + (p.countUnit || "팩") + "(" + (p.qtyText || "") + ")";
      }
      var amount = Math.round(it.amount) + it.unit;
      return '<li><div class="shop__row">' +
        '<label' + (done ? ' class="is-done"' : "") + ' title="' + esc(it.market) + '">' +
          '<input type="checkbox" data-check="' + esc(it.name) + '"' + (done ? " checked" : "") + ">" +
          '<span class="item">' + esc(it.name) + "</span>" +
          '<span class="qty">' + qty + "</span>" +
        "</label>" +
        (pack ? '<span class="shop__pack">' + esc(pack) + "</span>" : "") +
        '<span class="shop__links">' + miniBtn("coupang", it.row, amount) + miniBtn("connect", it.row, amount) + "</span>" +
      "</div></li>";
    }).join("");
    var doneCount = items.filter(function (it) { return state.checks[it.name]; }).length;
    els.shopCount.textContent = doneCount + "/" + items.length;
    renderQuick();
  }

  /* ── 채널 수치 · 출처 · 허브 ──────────── */
  function renderFacts() {
    if (els.factList) {
      els.factList.innerHTML = DATA.facts.map(function (f) {
        return '<article class="fact">' +
          '<div class="fact__label">' + esc(f.label) + "</div>" +
          '<div class="fact__value">' + esc(f.value) + "<small>" + esc(f.unit) + "</small></div>" +
          '<p class="fact__body">' + esc(f.body) + "</p>" +
          '<div class="fact__src">' + esc(f.source) + "</div>" +
          "</article>";
      }).join("");
    }
    if (els.sources) {
      els.sources.innerHTML = "<b>수치 근거</b><ul>" +
        DATA.sources.map(function (s) { return "<li>" + esc(s) + "</li>"; }).join("") +
        (DATA.nutritionMeta ? "<li>" + esc(DATA.nutritionMeta.line) + "</li>" : "") + "</ul>";
    }
    if (els.notice) els.notice.textContent = DATA.notice;
  }

  function renderHubLinks() {
    if (!els.hubLinks) return;
    var out = [];
    DATA.goals.forEach(function (g) {
      out.push('<a href="' + esc(pageUrl("goals/" + g.id + ".html")) + '">' + esc(g.emoji) + " " + esc(g.label) + "</a>");
    });
    DATA.ingredients.forEach(function (i) {
      out.push('<a href="' + esc(pageUrl("ingredients/" + i.id + ".html")) + '">' + esc(i.emoji) + " " + esc(i.label) + "</a>");
    });
    DATA.situations.forEach(function (s) {
      out.push('<a href="' + esc(pageUrl("situations/" + s.id + ".html")) + '">' + esc(s.emoji) + " " + esc(s.label) + "</a>");
    });
    DATA.tools.forEach(function (t) {
      out.push('<a href="equipment/' + t.id + '.html">' + esc(t.emoji) + " " + esc(t.label) + "</a>");
    });
    els.hubLinks.innerHTML = out.join("");
  }

  /* ── 모바일 플로팅 퀵 바 · 찜 필터 · 랜덤 추천 ── */
  function plannedCount() {
    var n = SLOTS.filter(function (sl) { return !!state.plan[sl.id]; }).length;
    DAYS.forEach(function (d) {
      n += SLOTS.filter(function (sl) { return !!state.week[d.id][sl.id]; }).length;
    });
    return n;
  }

  function renderQuick() {
    if (els.qPlan) els.qPlan.textContent = plannedCount();
    if (els.qShop) els.qShop.textContent = els.shop ? shoppingItems().length : 0;
    if (window.MealFav && els.qFav) els.qFav.textContent = window.MealFav.favCount();
    if (els.favOnly) {
      var c = window.MealFav ? window.MealFav.favCount() : 0;
      els.favOnly.classList.toggle("is-active", state.onlyFavs);
      els.favOnly.setAttribute("aria-pressed", state.onlyFavs ? "true" : "false");
      els.favOnly.innerHTML = '<span aria-hidden="true">⭐</span> 찜한 요리만' + (c ? " <b>" + c + "</b>" : "");
    }
    if (els.randomHint) {
      var g = goalById(state.goal);
      var total = DATA.meals.filter(function (m) { return m.goalId === state.goal; }).length;
      els.randomHint.textContent = g.label + " " + total + "종 안에서 무작위";
    }
  }

  function jumpTo(el) {
    if (!el) return;
    el.scrollIntoView({ block: "start" });
    el.classList.add("is-flash");
    setTimeout(function () { el.classList.remove("is-flash"); }, 1300);
  }

  function setFavOnly(on) {
    state.onlyFavs = !!on;
    save();
    renderQuick();
    renderList();
  }

  function advIsOpen() {
    if (state.advOpen === true || state.advOpen === false) return state.advOpen;
    if (!window.matchMedia("(max-width: 699px)").matches) return true;
    return state.situations.length > 0 || state.tools.length > 0;
  }

  function renderAdv() {
    var mobile = window.matchMedia("(max-width: 699px)").matches;
    var open = advIsOpen();
    if (els.advToggle) {
      els.advToggle.hidden = !mobile;
      els.advToggle.setAttribute("aria-expanded", open ? "true" : "false");
      var lab = $("[data-advlabel]", els.advToggle);
      if (lab) lab.textContent = open ? "상세 필터 접기" : "상세 필터 펼치기";
    }
    if (els.advPanel) els.advPanel.hidden = !open;
  }

  var lastRandom = null;

  function randomPick() {
    var pool = DATA.meals.filter(function (m) { return m.goalId === state.goal; });
    if (pool.length > 1 && lastRandom) {
      pool = pool.filter(function (m) { return m.id !== lastRandom; });
    }
    if (!pool.length) return;
    var pick = pool[Math.floor(Math.random() * pool.length)];
    lastRandom = pick.id;
    openDetail(pick.id, { scroll: true });
    toast("🎲 " + goalById(state.goal).label + "에서 ‘" + pick.name + "’ 골랐어요");
  }

  /* ── 이벤트 ───────────────────────────── */
  function syncGoal(goal) {
    if (state.goal === goal) return;
    state.goal = goal;
    state.onlyFavs = false;
    save();
    renderChips();
    renderList();
    if (detailState.slug) backToList(false);
  }

  function syncIngredient(ing, opts) {
    opts = opts || {};
    if (ing === "all") state.ingredients = [];
    else if (state.ingredients.indexOf(ing) >= 0) state.ingredients.splice(state.ingredients.indexOf(ing), 1);
    else state.ingredients.push(ing);
    if (state.ingredients.length < 2) state.ingMode = "or";
    save();
    renderChips();
    renderList();
    if (detailState.slug) backToList(false);
    /* 퀵 바에서 고를 때는 결과로 내려가지 않는다 — 두 번째 재료까지 고른 뒤에 한 번에 이동한다 */
    if (!opts.noScroll && els.result && state.ingredients.length) {
      els.result.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  }

  /* ── 첫 화면 1탭 시작 바 (냉장고 재료 → 오늘 메뉴) ───────────
     index.html 의 .quickstart. 필터 칩과 같은 data-ing 을 쓰기 때문에
     선택 상태는 state.ingredients 하나로만 관리하고, 여기서는
     버튼의 켜짐 표시와 안내 문구만 맞춘다. */
  function quickLabel() {
    return state.ingredients.map(function (id) { return ingredientById(id).label; }).join(" + ");
  }

  function syncQuickStart() {
    if (els.quickChips) {
      $$(".qchip", els.quickChips).forEach(function (b) {
        var on = state.ingredients.indexOf(b.dataset.ing) >= 0;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on);
      });
    }
    var n = state.ingredients.length;
    if (els.quickGo) els.quickGo.classList.toggle("is-ready", n > 0);
    if (els.quickNote) {
      if (!n) els.quickNote.textContent = "재료를 1~2개 누르면 바로 메뉴가 나와요";
      else if (n === 1) els.quickNote.textContent = "고른 재료: " + quickLabel() + " · 하나 더 누르면 더 잘 맞아요";
      else els.quickNote.textContent = "고른 재료: " + quickLabel() + " (" + n + "개)";
    }
  }

  function quickGo() {
    if (!state.ingredients.length) {
      toast("먼저 아래 재료를 1~2개 눌러 주세요");
      if (els.quickChips) {
        var first = $(".qchip", els.quickChips);
        if (first) first.focus({ preventScroll: true });
      }
      return;
    }
    var count = filtered().length;
    if (els.result) els.result.scrollIntoView({ block: "start", behavior: "smooth" });
    toast(count
      ? summary() + " · " + count + "가지 골랐어요"
      : "그 조합은 아직 없어요 — 재료를 바꿔 보세요");
    if (window.MealTrack) {
      window.MealTrack.event("quick_start", {
        ingredients: state.ingredients.join(","),
        results: count,
        source: "button"
      });
    }
  }

  function toggle(list, id) {
    var i = list.indexOf(id);
    if (i >= 0) list.splice(i, 1); else list.push(id);
    return list;
  }

  function syncServings(next) {
    var v = Math.min(4, Math.max(1, next));
    if (v === state.servings) return;
    state.servings = v;
    if (detailState.slug) {
      var meal = mealById(detailState.slug);
      if (meal) {
        els.detail.innerHTML = detailHtml(meal);
        if (window.MealKit) window.MealKit.hydrate(els.detail);
        if (window.MealFav) window.MealFav.sync(els.detail);
        var back = $("#detailBack", els.detail);
        if (back) back.focus({ preventScroll: true });
      }
    }
  }

  function addToSlot(slot) {
    var meal = mealById(detailState.slug);
    if (!meal) return;
    var plan = currentPlan();
    var prev = plan[slot];
    plan[slot] = { mealId: meal.id, servings: state.servings };
    save();
    renderPlanner();
    renderShopping();
    var label = SLOTS.filter(function (s) { return s.id === slot; })[0].label;
    var where = state.view === "today" ? "오늘" : dayLabel(state.day);
    toast(where + " " + label + (prev ? " 식단을 바꿨어요" : "에 담았어요") + " · " + state.servings + "인분");
    if (window.MealTrack) {
      window.MealTrack.event("add_planner", {
        recipe_id: meal.id,
        slot: slot,
        servings: state.servings,
        scope: state.view === "today" ? "today" : dayLabel(state.day)
      });
    }
  }

  function removeSlot(slot) {
    currentPlan()[slot] = null;
    save();
    renderPlanner();
    renderShopping();
    var label = SLOTS.filter(function (s) { return s.id === slot; })[0].label;
    toast(label + " 식단을 뺐어요");
  }

  function clearPlan() {
    if (state.view === "today") {
      state.plan = emptyPlan();
      toast("오늘 식단을 모두 비웠어요");
    } else {
      state.week = emptyWeek();
      toast("이번 주 식단을 모두 비웠어요");
    }
    save();
    renderPlanner();
    renderShopping();
  }

  function resetFilters() {
    state.goal = "health";
    state.ingredients = [];
    state.ingMode = "or";
    state.situations = [];
    state.tools = [];
    state.q = "";
    state.sort = "default";
    state.onlyFavs = false;
    state.advOpen = null;
    save();
    if (els.q) els.q.value = "";
    if (els.qClear) els.qClear.hidden = true;
    if (els.sort) els.sort.value = "default";
    renderChips();
    renderList();
    if (detailState.slug) backToList(false);
  }

  function bind() {
    document.addEventListener("click", function (ev) {
      var t = ev.target;
      if (!t.closest) return;
      var goal = t.closest("[data-goal].fchip");
      if (goal) { syncGoal(goal.dataset.goal); return; }

      var ing = t.closest(".fchip[data-ing]");
      if (ing) {
        var fromQuick = !!ing.closest("#quickstart");
        var before = state.ingredients.length;
        syncIngredient(ing.dataset.ing, { noScroll: fromQuick });
        /* 퀵 바에서 두 번째 재료를 고르는 순간이 '1탭 시작' 의 약속 지점 → 결과로 이동 */
        if (fromQuick && before === 1 && state.ingredients.length === 2) {
          if (els.result) els.result.scrollIntoView({ block: "start", behavior: "smooth" });
          toast(summary() + " · " + filtered().length + "가지 골랐어요");
          if (window.MealTrack) {
            window.MealTrack.event("quick_start", {
              ingredients: state.ingredients.join(","),
              results: filtered().length,
              source: "chips"
            });
          }
        }
        return;
      }

      if (t.closest("#quickGo")) { quickGo(); return; }

      var mode = t.closest("[data-ingmode]");
      if (mode) {
        state.ingMode = mode.dataset.ingmode === "and" ? "and" : "or";
        save();
        renderChips();
        renderList();
        return;
      }

      var sit = t.closest(".fchip[data-sit]");
      if (sit) {
        toggle(state.situations, sit.dataset.sit);
        save();
        renderChips();
        renderList();
        return;
      }

      var tool = t.closest(".fchip[data-tool]");
      if (tool) {
        toggle(state.tools, tool.dataset.tool);
        save();
        renderChips();
        renderList();
        return;
      }

      var cardLink = t.closest("a[data-dish]");
      if (cardLink) {
        ev.preventDefault();
        openDetail(cardLink.dataset.dish, { scroll: true });
        return;
      }

      if (t.closest("#detailBack")) { closeDetail(); return; }
      if (t.closest("#reset") || t.closest("#emptyReset")) { resetFilters(); return; }
      if (t.closest("#randomPick")) { randomPick(); return; }
      if (t.closest("#favOnly")) { setFavOnly(!state.onlyFavs); return; }
      if (t.closest("#advToggle")) { state.advOpen = !advIsOpen(); renderAdv(); return; }

      var pageBtn = t.closest("[data-page]");
      if (pageBtn) {
        if (!pageBtn.disabled) {
          var dir = pageBtn.dataset.page === "prev" ? -1 : 1;
          state.page = Math.max(1, state.page + dir);
          renderList();
          var anchor = els.cards && !els.cards.hidden ? els.cards : els.result;
          if (anchor) anchor.scrollIntoView({ block: "start", behavior: "smooth" });
          if (window.MealTrack) {
            window.MealTrack.event("paginate", { page: state.page, direction: pageBtn.dataset.page });
          }
        }
        return;
      }

      var jump = t.closest("[data-jump]");
      if (jump) {
        var target = jump.dataset.jump;
        if (target === "planner") jumpTo($("#plannerPanel"));
        else if (target === "shopping") jumpTo($("#shoppingPanel"));
        else {
          if (!state.onlyFavs) setFavOnly(true);
          jumpTo(els.result);
        }
        return;
      }

      if (t.closest("#qClear")) {
        state.q = "";
        els.q.value = "";
        els.qClear.hidden = true;
        renderList();
        return;
      }

      var view = t.closest("[data-view]");
      if (view) {
        state.view = "today";
        save();
        renderPlanner();
        renderShopping();
        return;
      }

      var dayTab = t.closest("[data-day]");
      if (dayTab) {
        state.view = "week";
        state.day = dayTab.dataset.day;
        save();
        renderPlanner();
        renderShopping();
        return;
      }

      var step = t.closest(".stepper [data-step]");
      if (step && !step.disabled) { syncServings(state.servings + Number(step.dataset.step)); return; }

      var add = t.closest("[data-slot]");
      if (add) { addToSlot(add.dataset.slot); return; }

      var del = t.closest("[data-remove]");
      if (del) { removeSlot(del.dataset.remove); return; }

      if (t.closest("#clearPlan")) { clearPlan(); return; }
      if (t.closest("#copyShop")) { copyShopping(); return; }
      if (t.closest("#shareShop")) { shareShopping(); return; }
    });

    if (els.q) {
      els.q.addEventListener("input", function () {
        clearTimeout(searchTimer);
        var v = els.q.value.trim();
        if (els.qClear) els.qClear.hidden = !v;
        searchTimer = setTimeout(function () {
          state.q = v;
          renderList();
          if (v && window.MealTrack) {
            window.MealTrack.event("search", { search_term: v, results: filtered().length });
          }
        }, 140);
      });
      els.q.addEventListener("keydown", function (ev) {
        if (ev.key === "Escape") {
          els.q.value = "";
          state.q = "";
          if (els.qClear) els.qClear.hidden = true;
          renderList();
        }
      });
    }

    if (els.sort) {
      els.sort.addEventListener("change", function () {
        state.sort = els.sort.value;
        save();
        renderList();
      });
    }

    if (els.shop) {
      els.shop.addEventListener("change", function (ev) {
        var input = ev.target.closest("input[data-check]");
        if (!input) return;
        state.checks[input.dataset.check] = input.checked;
        save();
        renderShopping();
      });
    }

    document.addEventListener("keydown", function (ev) {
      if (ev.defaultPrevented) return;
      if (ev.key === "Escape" && detailState.slug && !document.activeElement.matches("input, select, textarea")) {
        if (document.body.classList.contains("is-cooking")) return;
        closeDetail();
      }
    });

    window.addEventListener("popstate", function (ev) {
      var slug = ev.state && ev.state.dish;
      if (slug) openDetail(slug, { push: false, scroll: true });
      else backToList(false);
    });
  }

  function copyShopping() {
    var text = shoppingText();
    if (!text) { toast("담은 식단이 없어요"); return; }
    var done = function () { toast("장보기 목록을 복사했어요 · 카톡에 붙여넣기"); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text, done); });
    } else {
      fallbackCopy(text, done);
    }
  }

  function shareShopping() {
    var text = shoppingText();
    if (!text) { toast("담은 식단이 없어요"); return; }
    if (navigator.share) {
      navigator.share({ title: "장보기 목록 · 먹고 노는 식단연구소", text: text }).then(function () {
        toast("장보기 목록을 공유했어요");
      }, function () { copyShopping(); });
      return;
    }
    copyShopping();
  }

  function shoppingText() {
    var items = shoppingItems();
    if (!items.length) return "";
    var scope = state.view === "today" ? "오늘" : "이번 주(7일)";
    var meals = [];
    shopPlans().forEach(function (plan) {
      SLOTS.forEach(function (sl) {
        var e = plan[sl.id];
        var m = e ? mealById(e.mealId) : null;
        if (m && meals.indexOf(m.name) < 0) meals.push(m.name);
      });
    });
    var lines = items.map(function (it) {
      var line = "· " + it.name + " " + Math.round(it.amount) + it.unit;
      var p = it.row.pack;
      if (p && p.qty && p.unit === it.unit) {
        var n = Math.max(1, Math.ceil(it.amount / p.qty - 1e-9));
        line += " (약 " + n + (p.countUnit || "팩") + ")";
      }
      return line;
    });
    return "🛒 " + scope + " 장보기 · " + items.length + "가지\n" +
      (meals.length ? "🍽 " + meals.join(" · ") + "\n" : "") +
      lines.join("\n") +
      "\n\n🥗 먹고 노는 식단연구소";
  }

  function fallbackCopy(text, done) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (e) { toast("복사가 막혀 있어요"); }
    document.body.removeChild(ta);
  }

  /* ── 시작 ─────────────────────────────── */
  function start(data) {
    DATA = data;
    buildSearch();

    els.goalChips = $("#goalChips");
    els.ingChips = $("#ingChips");
    els.ingMode = $("#ingMode");
    els.sitChips = $("#sitChips");
    els.toolChips = $("#toolChips");
    els.cards = $("#cards");
    els.result = $("#result");
    els.detail = $("#detail");
    els.empty = $("#empty");
    els.resultsTitle = $("#resultsTitle");
    els.resultsSub = $("#resultsSub");
    els.goalBadge = $("#goalBadge");
    els.q = $("#q");
    els.qClear = $("#qClear");
    els.sort = $("#sort");
    els.planTabs = $("#planTabs");
    els.planScope = $("#planScope");
    els.slots = $("#slots");
    els.planKcal = $("#planKcal");
    els.shop = $("#shop");
    els.shopCount = $("#shopCount");
    els.shopScope = $("#shopScope");
    els.hubLinks = $("#hubLinks");
    els.factList = $("#factList");
    els.sources = $("#sources");
    els.notice = $("#notice");
    els.toast = $("#toast");
    els.advPanel = $("#advPanel");
    els.advToggle = $("#advToggle");
    els.randomHint = $("#randomHint");
    els.favOnly = $("#favOnly");
    els.quickBar = $("#quickBar");
    els.qPlan = $("#qPlan");
    els.qShop = $("#qShop");
    els.qFav = $("#qFav");
    els.reco = $("#reco");
    els.recoCards = $("#recoCards");
    els.recoHint = $("#recoHint");
    els.quickChips = $("#quickChips");
    els.quickGo = $("#quickGo");
    els.quickNote = $("#quickNote");
    els.pager = $("#pager");
    els.pageNow = $("#pageNow");
    els.pageTotal = $("#pageTotal");

    if (window.MealTrack) window.MealTrack.configure(data.site && data.site.analytics);
    if (window.MealFav) {
      window.MealFav.onChange(function () {
        renderQuick();
        if (state.onlyFavs) renderList();
      });
    }

    load();

    if (!goalById(state.goal)) state.goal = "health";
    state.ingredients = state.ingredients.filter(function (id) {
      return DATA.ingredients.some(function (i) { return i.id === id; });
    });
    if (!state.week) state.week = emptyWeek();
    DAYS.forEach(function (d) { if (!state.week[d.id]) state.week[d.id] = emptyPlan(); });
    SLOTS.forEach(function (sl) {
      var e = state.plan[sl.id];
      if (e && !mealById(e.mealId)) state.plan[sl.id] = null;
    });

    var params = new URLSearchParams(location.search);
    if (params.get("q")) state.q = params.get("q");
    if (els.q) els.q.value = state.q;
    if (els.qClear) els.qClear.hidden = !state.q;
    if (els.sort) els.sort.value = state.sort;

    renderChips();
    renderList();
    renderPlanner();
    renderShopping();
    renderFacts();
    renderHubLinks();
    renderAdv();
    renderQuick();
    setupToTop();
    bind();

    window.addEventListener("resize", function () { renderAdv(); });

    var dish = params.get("dish");
    if (dish && mealById(dish)) {
      openDetail(dish, { push: false });
      setTimeout(function () { els.result.scrollIntoView({ block: "start" }); }, 60);
    }
  }

  function fail(err) {
    if (window.console) console.error("[meal-lab] data load failed", err);
    var sub = document.getElementById("resultsSub");
    if (sub) sub.textContent = "레시피 데이터를 불러오지 못했어요 · 다시 시도해 주세요";
    var cards = document.getElementById("cards");
    if (!cards || document.getElementById("loadError")) return;
    var box = document.createElement("div");
    box.id = "loadError";
    box.className = "loadfail";
    box.innerHTML =
      "<strong>레시피 데이터를 불러오지 못했어요</strong>" +
      "<p>8초 안에 data/meals.json 을 받지 못했습니다. 연결을 확인하고 다시 시도해 주세요. " +
      "지금 보이는 카드는 레시피 페이지로 바로 이어집니다.</p>" +
      '<button type="button" class="btn btn--primary" id="retryLoad">다시 시도</button>';
    cards.parentNode.insertBefore(box, cards);
    var btn = document.getElementById("retryLoad");
    if (btn) btn.addEventListener("click", function () {
      box.parentNode.removeChild(box);
      if (sub) sub.textContent = "다시 불러오는 중…";
      boot();
    });
  }

  /* ── 첫 화면 즉시 렌더 (경량 인덱스) ───────────
     data/meals.json(357KB)을 기다리지 않고, index.html에 인라인된
     window.__MEAL_INDEX__ 로 카드를 바로 그린다. 데이터가 오면 start()가
     필터·찜·플래너까지 붙은 정식 카드로 다시 그린다. */
  function indexCardHtml(x) {
    var tags = (x.tags || []).map(function (t) {
      return '<span class="tag tag--sit">' + esc(t) + "</span>";
    }).join("");
    return '<article class="card" data-goal="' + esc(x.goal) + '" data-meal="' + esc(x.id) + '">' +
      '<a class="card__link" href="recipes/' + esc(x.id) + '.html">' +
        '<figure class="card__media">' +
          '<img src="' + esc(x.img) + '" alt="' + esc(x.alt) +
          '" width="1000" height="667" loading="lazy" decoding="async">' +
          '<span class="card__goal">' + esc(x.gLabel) + "</span>" +
        "</figure>" +
        '<div class="card__body">' +
          '<h3 class="card__name">' + esc(x.name) + "</h3>" +
          '<p class="card__sub">' + esc(x.subtitle) + "</p>" +
          '<p class="card__meta"><b>' + esc(x.kcal) + " kcal</b><span>단백질 " + esc(x.protein) +
            'g</span><span>🕒 ' + esc(x.time) + '</span><span class="card__meta-tool">' + esc(x.tool) + "</span></p>" +
          '<p class="card__tags">' + tags + "</p>" +
        "</div>" +
      "</a></article>";
  }

  function savedGoal(fallback) {
    try {
      var raw = localStorage.getItem(STORE_KEY);
      var saved = raw ? JSON.parse(raw) : null;
      if (saved && typeof saved.goal === "string" && saved.goal) return saved.goal;
    } catch (e) { /* 저장값이 깨졌으면 기본 목적 */ }
    return fallback || "health";
  }

  function paintIndex() {
    var idx = window.__MEAL_INDEX__;
    if (!idx || !idx.meals || !idx.meals.length) return false;
    var box = document.getElementById("cards");
    if (!box) return false;
    var goal = savedGoal(idx.defaultGoal);
    var list = idx.meals.filter(function (x) { return x.goal === goal; });
    if (!list.length) list = idx.meals;
    box.innerHTML = list.slice(0, PAGE_SIZE).map(indexCardHtml).join("");
    var sub = document.getElementById("resultsSub");
    if (sub) sub.textContent = list.length + "가지 · 데이터 불러오는 중…";
    var title = document.getElementById("resultsTitle");
    if (title) title.textContent = "레시피";
    return true;
  }

  var LOAD_TIMEOUT = 8000;

  function fetchData() {
    var opts = { cache: "no-cache" };
    var timer = null;
    if (typeof AbortController !== "undefined") {
      var ctrl = new AbortController();
      opts.signal = ctrl.signal;
      timer = setTimeout(function () { ctrl.abort(); }, LOAD_TIMEOUT);
    }
    return fetch("data/meals.json", opts).then(function (r) {
      if (timer) clearTimeout(timer);
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  function boot() {
    if (window.__MEALS__) { start(window.__MEALS__); return; }
    fetchData().then(start).catch(fail);
  }

  if (!window.__MEALS__) {
    try { paintIndex(); } catch (e) { /* 인덱스가 없으면 정적 카드 유지 */ }
  }
  boot();
})();

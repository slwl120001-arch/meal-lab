/* 먹고 노는 식단연구소 — v5 비공개 실사용자·구매 클릭 집계
   ──────────────────────────────────────────────────────────────
   · 일반 사용자 화면에는 방문자 수·클릭 통계·관리자 버튼을 하나도 그리지 않는다.
   · data/meals.json 의 site.analytics.ga4Id / clarityId 가 비어 있으면 **완전 무동작**:
     외부 스크립트를 넣지 않고 네트워크 요청도, 콘솔 출력도 없다.
   · 값을 채우면 그 계정(사이트 주인)의 GA4·Clarity로만 아래 이벤트가 간다.
       page_view · view_recipe · search · affiliate_click · add_planner · start_cook_mode
   · 정적 페이지는 window.MEAL_ANALYTICS 설정값을 먼저 받고, 메인 앱은 app.js 가
     meals.json 의 site.analytics 를 configure() 로 넘긴다.
   ────────────────────────────────────────────────────────────── */
(function () {
  "use strict";

  var cfg = { ga4Id: "", clarityId: "" };
  var active = false;
  var started = false;
  var log = [];            // 검증용 메모리 기록 — 화면에 그리지 않는다
  var MAXLOG = 80;

  function record(name, params) {
    log.push({ name: name, params: params || {}, at: Date.now() });
    if (log.length > MAXLOG) log.shift();
    if (active) send(name, params);
  }

  function send(name, params) {
    try {
      if (window.gtag) window.gtag("event", name, params || {});
    } catch (e) { /* 전송 실패가 화면 동작을 막지 않게 */ }
  }

  function loadGA(id) {
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    if (!window.gtag) {
      window.gtag = function () { window.dataLayer.push(arguments); };
    }
    window.gtag("js", new Date());
    window.gtag("config", id, { send_page_view: false, anonymize_ip: true });
  }

  function loadClarity(id) {
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = "https://www.clarity.ms/tag/" + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, "clarity", "script", id);
  }

  function page(extra) {
    var p = { page_path: location.pathname + location.search, page_title: document.title };
    if (extra) { for (var k in extra) { if (extra.hasOwnProperty(k)) p[k] = extra[k]; } }
    record("page_view", p);
  }

  function start() {
    if (started || !cfg.ga4Id) return;
    started = true;
    loadGA(cfg.ga4Id);
    if (cfg.clarityId) loadClarity(cfg.clarityId);
    var pending = log.slice();
    log.length = 0;
    for (var i = 0; i < pending.length; i += 1) send(pending[i].name, pending[i].params);
    log = pending;
    active = true;
    page();
  }

  function configure(opts) {
    if (!opts || typeof opts !== "object") return;
    if (typeof opts.ga4Id === "string") cfg.ga4Id = opts.ga4Id.trim();
    if (typeof opts.clarityId === "string") cfg.clarityId = opts.clarityId.trim();
    start();
  }

  function recipeIdFrom(el) {
    var holder = el && el.closest ? el.closest("[data-recipe-id], [data-recipe]") : null;
    if (!holder) return "";
    return holder.getAttribute("data-recipe-id") || holder.getAttribute("data-recipe") || "";
  }

  /* 제휴 버튼(쿠팡·커넥트·밀키트) 클릭 — 화면 어디서든 같은 규칙으로 잡는다 */
  document.addEventListener("click", function (ev) {
    var t = ev.target;
    if (!t || !t.closest) return;
    var link = t.closest("[data-aff]");
    if (!link) return;
    record("affiliate_click", {
      platform: link.getAttribute("data-aff") || "",
      recipe_id: recipeIdFrom(link),
      item_name: link.getAttribute("data-item") || ""
    });
  }, true);

  window.MealTrack = {
    configure: configure,
    event: record,
    page: page,
    state: function () {
      return { ga4Id: cfg.ga4Id, clarityId: cfg.clarityId, active: active };
    },
    log: function () { return log.slice(); },
    reset: function () { log = []; }
  };

  configure(window.MEAL_ANALYTICS);
})();

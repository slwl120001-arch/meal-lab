/* 먹고 노는 식단연구소 — v4 조리 도우미
   단계별 원터치 타이머 · 조리 모드(큰 글씨·화면 꺼짐 방지) · 준비물 체크리스트.
   index.html(앱 상세)과 recipes/{slug}.html(개별 페이지)이 같이 쓴다.
   데이터는 DOM에 있는 그대로 읽으므로 빌드 도구·프레임워크가 필요 없다. */
(function () {
  "use strict";

  var KIT_PREFIX = "mealLab.kit.";
  var FAV_KEY = "mealLab.fav.v5";
  var COOKED_KEY = "mealLab.cooked.v5";
  var timers = new WeakMap();
  var audio = null;
  var live = null;
  var cook = null;
  var wake = null;
  var favWatchers = [];

  /* ── 찜 · 해 먹었어요 (localStorage 공유) ── */
  function readMap(key) {
    try {
      var v = JSON.parse(localStorage.getItem(key) || "{}");
      return v && typeof v === "object" ? v : {};
    } catch (e) { return {}; }
  }
  function writeMap(key, map) {
    try { localStorage.setItem(key, JSON.stringify(map)); } catch (e) { /* 저장이 막힌 경우 */ }
  }
  function idsOf(key) {
    var map = readMap(key);
    return Object.keys(map).filter(function (k) { return !!map[k]; });
  }
  function hasFav(id) { return !!readMap(FAV_KEY)[id]; }
  function hasCooked(id) { return !!readMap(COOKED_KEY)[id]; }
  function toggleFlag(key, id) {
    var map = readMap(key);
    if (map[id]) delete map[id]; else map[id] = true;
    writeMap(key, map);
    return !!map[id];
  }
  function setPressed(btn, on) {
    btn.classList.toggle("is-on", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
    var name = btn.getAttribute("data-name") || "";
    if (btn.hasAttribute("data-fav")) {
      btn.setAttribute("aria-label", (on ? "찜 해제" : "찜하기") + (name ? ": " + name : ""));
    } else {
      btn.setAttribute("aria-label", (on ? "해 먹었어요 해제" : "해 먹었어요") + (name ? ": " + name : ""));
    }
  }
  function syncFavButtons(root) {
    $$("[data-fav]", root || document).forEach(function (btn) {
      var id = btn.getAttribute("data-fav");
      var on = hasFav(id);
      setPressed(btn, on);
      var lab = $("[data-fav-label]", btn);
      if (lab) lab.textContent = on ? "찜함" : "찜하기";
      var card = btn.closest(".card");
      if (card) card.classList.toggle("is-faved", on);
    });
    $$("[data-cooked]", root || document).forEach(function (btn) {
      var id = btn.getAttribute("data-cooked");
      var on = hasCooked(id);
      setPressed(btn, on);
      var lab = $("[data-cooked-label]", btn);
      if (lab) lab.textContent = on ? "먹었어요" : "해 먹었어요";
      var card = btn.closest(".card");
      if (card) card.classList.toggle("is-cooked", on);
    });
  }
  function favNotify() {
    syncFavButtons();
    for (var i = 0; i < favWatchers.length; i += 1) {
      try { favWatchers[i](); } catch (e) { /* 감시자 오류는 무시 */ }
    }
  }
  function onChange(fn) {
    if (typeof fn === "function") favWatchers.push(fn);
  }
  function favCount() { return idsOf(FAV_KEY).length; }
  function cookedCount() { return idsOf(COOKED_KEY).length; }

  /* ── 공통 ─────────────────────────────── */
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function clock(sec) {
    var m = Math.floor(sec / 60), s = Math.round(sec % 60);
    if (m >= 60) return Math.floor(m / 60) + ":" + pad(m % 60) + ":" + pad(s);
    return m + ":" + pad(s);
  }
  function label(sec) {
    var m = Math.floor(sec / 60), s = Math.round(sec % 60);
    if (m && s) return m + "분 " + s + "초";
    if (m) return m + "분";
    return s + "초";
  }
  function announce(msg) {
    var t = $("#toast");
    if (t) {
      t.textContent = msg;
      t.classList.add("is-on");
      clearTimeout(announce.timer);
      announce.timer = setTimeout(function () { t.classList.remove("is-on"); }, 2600);
    }
    if (!live) {
      live = document.createElement("p");
      live.setAttribute("role", "status");
      live.setAttribute("aria-live", "polite");
      live.style.cssText = "position:fixed;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0";
      document.body.appendChild(live);
    }
    live.textContent = msg;
  }

  function copyText(text) {
    var done = function () { announce("복사했어요. 붙여넣기로 보내세요."); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { legacyCopy(text, done); });
    } else {
      legacyCopy(text, done);
    }
  }

  function legacyCopy(text, done) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.cssText = "position:fixed;opacity:0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (e) { announce("복사가 막혀 있어요. 길게 눌러 주소를 복사해 주세요."); }
    document.body.removeChild(ta);
  }

  function shareRecipe(btn) {
    var id = btn.getAttribute("data-share") || "";
    var link = document.querySelector('link[rel="canonical"]');
    var url = btn.getAttribute("data-share-url") || (link && link.href ? link.href : location.href);
    if (id && !btn.hasAttribute("data-share-url") && /recipes\//.test(url)) url = url.split("#")[0];
    var title = btn.getAttribute("data-share-title") || document.title;
    var text = title + "\n" + url;
    if (navigator.share) {
      navigator.share({ title: title, text: title, url: url }).then(function () {
        announce("레시피를 공유했어요");
      }, function () { copyText(text); });
      return;
    }
    copyText(text);
  }

  /* ── 타이머 ──────────────────────────── */
  function beep() {
    try {
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      audio = audio || new Ctx();
      if (audio.state === "suspended" && audio.resume) audio.resume();
      [0, 0.28, 0.56].forEach(function (offset) {
        var osc = audio.createOscillator();
        var gain = audio.createGain();
        osc.type = "sine";
        osc.frequency.value = 880;
        gain.gain.setValueAtTime(0.0001, audio.currentTime + offset);
        gain.gain.exponentialRampToValueAtTime(0.22, audio.currentTime + offset + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, audio.currentTime + offset + 0.22);
        osc.connect(gain);
        gain.connect(audio.destination);
        osc.start(audio.currentTime + offset);
        osc.stop(audio.currentTime + offset + 0.24);
      });
    } catch (e) { /* 소리가 막힌 브라우저는 시각 알림만 */ }
    if (navigator.vibrate) { try { navigator.vibrate([180, 90, 180]); } catch (e) { /* noop */ } }
  }

  function timerHtml(sec) {
    return '<span class="timer" data-seconds="' + sec + '" data-label="' + label(sec) + '">' +
      '<button type="button" class="timer__toggle" data-timer-toggle aria-label="' + label(sec) + ' 타이머 시작">' +
      '<span class="timer__icon" aria-hidden="true">\u23f1</span><span class="timer__label">' + label(sec) + "</span></button>" +
      '<span class="timer__clock" data-timer-clock>' + clock(sec) + "</span>" +
      '<button type="button" class="timer__reset" data-timer-reset aria-label="타이머 초기화" hidden>\u21ba</button>' +
      "</span>";
  }

  function timerState(el) {
    var st = timers.get(el);
    if (!st) {
      st = { total: parseInt(el.getAttribute("data-seconds"), 10) || 0, left: 0, end: 0, tick: null, running: false, done: false };
      st.left = st.total;
      timers.set(el, st);
    }
    return st;
  }

  function paint(el, st) {
    var clk = $("[data-timer-clock]", el);
    var tgl = $("[data-timer-toggle]", el);
    var rst = $("[data-timer-reset]", el);
    var lab = $(".timer__label", el);
    if (!clk || !tgl) return;
    clk.textContent = st.done ? "\uc644\ub8cc" : clock(Math.max(0, Math.ceil(st.left)));
    el.classList.toggle("is-running", st.running);
    el.classList.toggle("is-done", st.done);
    tgl.setAttribute("aria-label", (st.done ? "다시 시작" : st.running ? "일시정지" : "타이머 시작") + " · " + label(st.total));
    if (lab) lab.textContent = st.done ? "\ub2e4\uc2dc" : st.running ? "\uc77c\uc2dc\uc815\uc9c0" : label(st.total);
    if (rst) rst.hidden = !(st.running || st.done || st.left !== st.total);
  }

  function stopTick(st) {
    if (st.tick) { clearInterval(st.tick); st.tick = null; }
  }

  function start(el, st) {
    if (st.done) { st.done = false; st.left = st.total; }
    st.end = Date.now() + st.left * 1000;
    st.running = true;
    stopTick(st);
    st.tick = setInterval(function () {
      st.left = (st.end - Date.now()) / 1000;
      if (st.left <= 0) {
        st.left = 0;
        st.running = false;
        st.done = true;
        stopTick(st);
        paint(el, st);
        beep();
        var step = el.closest(".step");
        if (step) step.classList.add("is-done");
        announce(label(st.total) + " 타이머가 끝났어요. 다음 단계로 넘어가세요.");
        return;
      }
      paint(el, st);
    }, 250);
    paint(el, st);
  }

  function pause(el, st) {
    st.left = Math.max(0, (st.end - Date.now()) / 1000);
    st.running = false;
    stopTick(st);
    paint(el, st);
  }

  function reset(el, st) {
    stopTick(st);
    st.running = false;
    st.done = false;
    st.left = st.total;
    paint(el, st);
  }

  function onTimerClick(btn) {
    var el = btn.closest(".timer");
    if (!el) return;
    var st = timerState(el);
    if (btn.hasAttribute("data-timer-toggle")) {
      if (st.running) pause(el, st); else start(el, st);
    } else if (btn.hasAttribute("data-timer-reset")) {
      reset(el, st);
    }
  }

  /* ── 준비물 체크리스트 ────────────────── */
  function kitStore(id) {
    try { return JSON.parse(localStorage.getItem(KIT_PREFIX + id) || "{}") || {}; } catch (e) { return {}; }
  }
  function kitSave(id, map) {
    try { localStorage.setItem(KIT_PREFIX + id, JSON.stringify(map)); } catch (e) { /* 저장이 막힌 경우 */ }
  }
  function hydrate(root) {
    $$("[data-kit]", root || document).forEach(function (list) {
      var id = list.getAttribute("data-kit");
      var map = kitStore(id);
      $$("[data-kit-item]", list).forEach(function (box) {
        var key = box.getAttribute("data-kit-item");
        box.checked = !!map[key];
        var label = box.closest("label");
        if (label) label.classList.toggle("is-done", !!map[key]);
      });
    });
  }
  function onKitChange(box) {
    var list = box.closest("[data-kit]");
    if (!list) return;
    var id = list.getAttribute("data-kit");
    var map = kitStore(id);
    map[box.getAttribute("data-kit-item")] = box.checked;
    kitSave(id, map);
    var label = box.closest("label");
    if (label) label.classList.toggle("is-done", box.checked);
  }

  /* ── 조리 모드 ────────────────────────── */
  function wakeNote(text, locked) {
    var n = $(".cook__foot .cook__wake", cook);
    if (n) n.textContent = text;
    if (cook) cook.classList.toggle("is-locked", !!locked);
  }

  function requestWake() {
    if (!cook) return;
    if (!("wakeLock" in navigator)) {
      wakeNote("\ud654\uba74 \uaebc\uc9d0 \ubc29\uc9c0: \uc774 \ube0c\ub77c\uc6b0\uc800\ub294 \uc9c0\uc6d0\ud558\uc9c0 \uc54a\uc544\uc694. \ud654\uba74 \uc790\ub3d9 \uc7a0\uae08\uc744 \uae38\uac8c \uc124\uc815\ud574 \ub450\uc138\uc694.");
      return;
    }
    if (wake) return;
    navigator.wakeLock.request("screen").then(function (sentinel) {
      wake = sentinel;
      wakeNote("\ud654\uba74 \uaebc\uc9d0 \ubc29\uc9c0 \ucf1c\uc9d0 \u00b7 \ub2eb\uc73c\uba74 \ud574\uc81c\ub429\ub2c8\ub2e4", true);
      sentinel.addEventListener("release", function () { wake = null; });
    }).catch(function () {
      wakeNote("\ud654\uba74 \uaebc\uc9d0 \ubc29\uc9c0\ub97c \ucf1c\uc9c0 \ubabb\ud588\uc5b4\uc694. \uc808\uc804 \ubaa8\ub4dc\uc640 \ud654\uba74 \uc124\uc815\uc744 \ud655\uc778\ud574 \uc8fc\uc138\uc694.");
    });
  }

  function releaseWake() {
    if (wake && wake.release) { try { wake.release(); } catch (e) { /* noop */ } }
    wake = null;
  }

  function cookSteps() {
    return $$(".steps li").map(function (li) {
      var text = $(".step__text", li);
      var timerEl = $(".timer", li);
      var img = $("img", li);
      return {
        text: text ? text.textContent.trim() : "",
        timer: timerEl ? parseInt(timerEl.getAttribute("data-seconds"), 10) : 0,
        img: img ? img.getAttribute("src") : "",
        alt: img ? img.getAttribute("alt") : ""
      };
    });
  }

  function openCook(opts) {
    if (cook) return;
    var steps = (opts && opts.steps) || cookSteps();
    if (!steps.length) return;
    var recipeId = (opts && opts.recipeId) || "";
    cook = document.createElement("div");
    cook.className = "cook";
    cook.setAttribute("role", "dialog");
    cook.setAttribute("aria-modal", "true");
    cook.setAttribute("aria-label", "조리 모드");
    cook.innerHTML =
      '<div class="cook__head"><b class="cook__name"></b>' +
        '<span class="cook__count" data-cook-count></span>' +
        '<button type="button" class="cook__close" data-cook-close aria-label="조리 모드 닫기">\u2715</button></div>' +
      '<div class="cook__body"><p class="cook__text" data-cook-text></p>' +
        '<div class="cook__timer" data-cook-timer></div>' +
        '<figure class="cook__figure" data-cook-figure><img alt=""></figure></div>' +
      '<div class="cook__foot">' +
        '<button type="button" class="cook__nav" data-cook-prev>\u2190 \uc774\uc804</button>' +
        '<button type="button" class="cook__nav cook__nav--next" data-cook-next>\ub2e4\uc74c \u2192</button>' +
        '<p class="cook__wake"></p></div>';
    document.body.appendChild(cook);
    document.body.classList.add("is-cooking");
    $(".cook__name", cook).textContent = (opts && opts.name) || document.title.split("\u2014")[0].trim();
    cook._steps = steps;
    cook._i = 0;
    renderCook();
    requestWake();
    if (window.MealTrack) {
      window.MealTrack.event("start_cook_mode", { recipe_id: recipeId, steps: steps.length });
    }
    var close = $(".cook__close", cook);
    if (close) close.focus({ preventScroll: true });
  }

  function renderCook() {
    if (!cook) return;
    var steps = cook._steps, i = cook._i, st = steps[i];
    var counter = $("[data-cook-count]", cook);
    if (counter) counter.textContent = (i + 1) + " / " + steps.length;
    var text = $("[data-cook-text]", cook);
    if (text) text.textContent = st.text;
    var fig = $("[data-cook-figure]", cook);
    var img = fig ? $("img", fig) : null;
    if (fig && img) {
      if (st.img) { fig.hidden = false; img.src = st.img; img.alt = st.alt || ""; }
      else { fig.hidden = true; }
    }
    var prev = $("[data-cook-prev]", cook), next = $("[data-cook-next]", cook);
    if (prev) prev.disabled = i === 0;
    if (next) {
      next.disabled = i === steps.length - 1;
      next.textContent = i === steps.length - 1 ? "\ub9c8\uc9c0\ub9c9 \ub2e8\uacc4" : "\ub2e4\uc74c \u2192";
    }
    var slot = $("[data-cook-timer]", cook);
    if (slot) {
      var active = $(".timer.is-running, .timer.is-done", slot);
      if (!active) {
        slot.innerHTML = st.timer ? timerHtml(st.timer) : '<p class="cook__hint">\uc774 \ub2e8\uacc4\ub294 \uc2dc\uac04 \ud45c\uc2dc\uac00 \uc5c6\uc5b4\uc694.</p>';
      }
    }
    var body = $(".cook__body", cook);
    if (body) body.scrollTop = 0;
  }

  function closeCook() {
    if (!cook) return;
    $$(".timer", cook).forEach(function (el) { stopTick(timerState(el)); });
    releaseWake();
    cook.remove();
    cook = null;
    document.body.classList.remove("is-cooking");
  }

  function step(delta) {
    if (!cook) return;
    var next = cook._i + delta;
    if (next < 0 || next >= cook._steps.length) return;
    cook._i = next;
    renderCook();
  }

  /* ── 이벤트 ───────────────────────────── */
  document.addEventListener("click", function (ev) {
    var t = ev.target;
    if (!t || !t.closest) return;
    var timerBtn = t.closest("[data-timer-toggle], [data-timer-reset]");
    if (timerBtn) { ev.preventDefault(); onTimerClick(timerBtn); return; }
    var favBtn = t.closest("[data-fav]");
    if (favBtn) {
      ev.preventDefault();
      ev.stopPropagation();
      var on = toggleFlag(FAV_KEY, favBtn.getAttribute("data-fav"));
      announce(on ? "찜했어요. 상단 ‘찜한 요리만’에서 모아 봐요." : "찜을 해제했어요");
      favNotify();
      return;
    }
    var cookBtn = t.closest("[data-cooked]");
    if (cookBtn) {
      ev.preventDefault();
      var done = toggleFlag(COOKED_KEY, cookBtn.getAttribute("data-cooked"));
      announce(done ? "해 먹었어요로 표시했어요" : "‘해 먹었어요’를 해제했어요");
      favNotify();
      return;
    }
    var shareBtn = t.closest("[data-share]");
    if (shareBtn) { ev.preventDefault(); shareRecipe(shareBtn); return; }
    if (t.closest("[data-cook-open]")) {
      ev.preventDefault();
      var trigger = t.closest("[data-cook-open]");
      var holder = document.querySelector("[data-recipe-id]") || document.querySelector("#detail[data-recipe]");
      var rid = (trigger && trigger.getAttribute("data-recipe")) ||
        (holder && (holder.getAttribute("data-recipe-id") || holder.getAttribute("data-recipe"))) || "";
      openCook({ recipeId: rid });
      return;
    }
    if (t.closest("[data-cook-close]")) { ev.preventDefault(); closeCook(); return; }
    if (t.closest("[data-cook-prev]")) { ev.preventDefault(); step(-1); return; }
    if (t.closest("[data-cook-next]")) { ev.preventDefault(); step(1); return; }
  });

  document.addEventListener("change", function (ev) {
    var box = ev.target;
    if (box && box.hasAttribute && box.hasAttribute("data-kit-item")) onKitChange(box);
  });

  document.addEventListener("keydown", function (ev) {
    if (!cook) return;
    if (ev.key === "Escape") { ev.preventDefault(); closeCook(); }
    else if (ev.key === "ArrowRight") { ev.preventDefault(); step(1); }
    else if (ev.key === "ArrowLeft") { ev.preventDefault(); step(-1); }
  });

  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "visible" && cook && !wake) requestWake();
  });

  window.MealKit = {
    timerHtml: timerHtml,
    hydrate: hydrate,
    openCook: openCook,
    closeCook: closeCook,
    clock: clock,
    label: label
  };

  window.MealFav = {
    hasFav: hasFav,
    hasCooked: hasCooked,
    favIds: function () { return idsOf(FAV_KEY); },
    cookedIds: function () { return idsOf(COOKED_KEY); },
    favCount: favCount,
    cookedCount: cookedCount,
    toggleFav: function (id) { var on = toggleFlag(FAV_KEY, id); favNotify(); return on; },
    toggleCooked: function (id) { var on = toggleFlag(COOKED_KEY, id); favNotify(); return on; },
    sync: syncFavButtons,
    onChange: onChange
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { hydrate(); syncFavButtons(); });
  } else {
    hydrate();
    syncFavButtons();
  }
})();

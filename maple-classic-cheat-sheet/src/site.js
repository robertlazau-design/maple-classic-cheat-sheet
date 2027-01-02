// Maple Classic Guide: "your run" picker, search, secret filters, tools.
(function () {
  // ---- Launch label flips to "live now" from Oct 21, 2026 (Pacific)
  var k = document.querySelector("[data-launch]");
  if (k && Date.now() >= Date.parse("2026-10-21T00:00:00-07:00")) k.textContent = "Classic World · live now";

  // ---- Custom events for Vercel Web Analytics (Pro): two properties at most, never anything the visitor typed.
  function ev(name, data) { try { if (window.va) window.va("event", { name: name, data: data }); } catch (e) {} }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href*="buymeacoffee.com"], a[href^="/go/coffee/"]');
    if (a) ev("Coffee Click", { page: location.pathname, spot: a.closest(".tipjar") ? "tipjar" : a.closest("footer") ? "footer" : a.closest("header, nav") ? "header" : "page" });
  }, true);

  // ---- Toasts: little game-style popups at the bottom of the screen
  var toastEl = null, toastT = 0;
  function toast(msg) {
    if (!toastEl) { toastEl = document.createElement("div"); toastEl.className = "toast"; toastEl.setAttribute("role", "status"); document.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add("on");
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove("on"); }, 2200);
  }
  function copy(text, msg) {
    var done = function () { toast(msg || "Link copied! +1 EXP"); };
    if (navigator.share && matchMedia("(pointer:coarse)").matches) {
      navigator.share({ title: document.title, url: text }).catch(function () {});
      return;
    }
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () { prompt("Copy this link:", text); });
    else prompt("Copy this link:", text);
  }

  // ---- Old /tools/ links: /tools/ now redirects to /leveling/ (EXP calculator), and the scroll simulator moved to Classic rules
  if (location.pathname === "/leveling/" && location.hash === "#scrolls") location.replace("/classic-rules/#scrolls");

  // ---- Pop out: open this page in a narrow window that sits beside the game (wide screens with a mouse only)
  var popped = /[?&]pop=1\b/.test(location.search) || window.name === "mcg-pop";
  if (popped) {
    document.documentElement.classList.add("pop");
    var popBar = document.createElement("div");
    popBar.className = "pop-bar";
    popBar.innerHTML = '<span>🍁 Maple Classic Guide</span><a href="' + location.pathname + '" target="_blank" rel="noopener">Open the full page ↗</a>';
    document.body.insertBefore(popBar, document.body.firstChild);
  }
  document.querySelectorAll("[data-pop-row]").forEach(function (row) {
    if (popped || !matchMedia("(min-width: 900px) and (pointer: fine)").matches) return;
    row.hidden = false;
    row.querySelector("[data-pop]").addEventListener("click", function () {
      var h = Math.min(980, (screen.availHeight || 900) - 40);
      var w = window.open(location.pathname + "?pop=1" + location.hash, "mcg-pop", "popup=yes,width=460,height=" + h);
      if (w) { try { w.focus(); } catch (e) {} toast("Popped out. Drag it next to the game."); }
      else toast("Your browser blocked the window. Allow pop-ups for this site, then try again.");
    });
  });

  // ---- Copy-link buttons on section headings and secret cards
  document.querySelectorAll("main h2[id], main article[id]").forEach(function (el) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "linkbtn"; b.setAttribute("aria-label", "Copy link to this section"); b.title = "Copy link";
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>';
    b.addEventListener("click", function () { copy(location.origin + location.pathname + "#" + el.id); });
    (el.tagName === "H2" ? el : (el.querySelector("h3, h2") || el)).appendChild(b);
  });

  // ---- Return Scroll: back to the top once you've scrolled a bit
  var rs = document.createElement("button");
  rs.type = "button"; rs.className = "return-scroll"; rs.setAttribute("aria-label", "Back to top");
  rs.innerHTML = '<span aria-hidden="true">📜</span><b>Return</b>';
  document.body.appendChild(rs);
  rs.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth" }); toast("Used a Return Scroll. Whoosh!"); });
  var lastY = window.scrollY;
  var onScroll = function () {
    var y = window.scrollY;
    rs.classList.toggle("on", y > 900);
    // tuck the phone tab bar away while scrolling down, bring it back on any scroll up
    if (Math.abs(y - lastY) > 6) { document.body.classList.toggle("tb-hidden", y > lastY && y > 240 && window.innerHeight + y < document.documentElement.scrollHeight - 40); lastY = y; }
  };
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  // ---- Poke the monsters on the home page: they hop
  document.querySelectorAll(".cast img").forEach(function (img) {
    img.style.pointerEvents = "auto"; img.style.cursor = "pointer";
    img.addEventListener("click", function () { img.classList.remove("hop"); void img.offsetWidth; img.classList.add("hop"); });
    img.addEventListener("animationend", function (ev) { if (ev.animationName === "hop") img.classList.remove("hop"); });
  });

  var esc = function (t) { return String(t == null ? "" : t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var store = {
    get: function (k) { try { return JSON.parse(localStorage.getItem(k) || "null"); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  // "Maple Island quests (all 10)" is now "(all 20)": carry old ticks over to the new key
  [["mccs-quests", 1], ["mccs-steps", 0]].forEach(function (p) {
    var d = store.get(p[0]), was = "maple-island-quests-all-10", now = "maple-island-quests-all-20";
    if (d && d[was] !== undefined) { if (d[now] === undefined) d[now] = d[was]; delete d[was]; store.set(p[0], d); }
  });

  // ---- What's new pop-up (home page only): the newest updates.json entries, shown once per visitor per update.
  // First visit: the latest entry. Returning visitor: every entry since the one they last closed (max 2).
  var wnData = document.getElementById("wn-data"), wnShown = false;
  if (wnData) {
    var wnList = [];
    try { wnList = JSON.parse(wnData.textContent) || []; } catch (e) {}
    var wnSeen = store.get("mccs-seen-update"), wnAt = -1;
    wnList.forEach(function (u, i) { if (wnAt < 0 && u.k === wnSeen) wnAt = i; });
    var wnNew = wnSeen == null ? wnList.slice(0, 1) : wnList.slice(0, wnAt < 0 ? 2 : Math.min(wnAt, 2));
    if (wnNew.length) {
      wnShown = true;
      var wn = document.createElement("div");  // a div, not an aside: role="dialog" isn't allowed on <aside> (Lighthouse, Dec 9)
      wn.className = "wn"; wn.setAttribute("role", "dialog"); wn.setAttribute("aria-labelledby", "wn-h");
      wn.innerHTML = '<div class="wn-top"><span class="wn-badge" aria-hidden="true">🍁</span><p id="wn-h"><b>What\'s new</b><span>' + esc(wnNew[0].d) + '</span></p>' +
        '<button type="button" class="wn-x" aria-label="Close what\'s new">✕</button></div><div class="wn-body">' +
        wnNew.map(function (u) {
          return '<p class="wn-t">' + esc(u.t) + (wnNew.length > 1 ? ' <span>' + esc(u.d) + '</span>' : '') + '</p><ul>' +
            u.items.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join("") + '</ul>';
        }).join("") +
        '</div><div class="wn-foot"><button type="button" class="btn btn-primary wn-ok">Got it</button><a href="' + esc(wnNew[0].u) + '">Every update →</a></div>';
      var wnDone = function () { store.set("mccs-seen-update", wnList[0].k); };
      var wnKey = function (ev) { if (ev.key === "Escape" && !document.querySelector(".search:not([hidden]), .more-sheet:not([hidden])")) wnClose(); };
      var wnClose = function () {
        wnDone(); wn.classList.remove("on"); document.removeEventListener("keydown", wnKey);
        setTimeout(function () { wn.remove(); }, 300);
      };
      wn.querySelector(".wn-x").addEventListener("click", wnClose);
      wn.querySelector(".wn-ok").addEventListener("click", function () { wnClose(); toast("All caught up! +1 EXP"); });
      wn.querySelector(".wn-foot a").addEventListener("click", wnDone);
      document.addEventListener("keydown", wnKey);
      document.body.appendChild(wn);
      setTimeout(function () { wn.classList.add("on"); }, 900);
    }
  }

  // ---- "We hear you" bubble: a question a player sent through the fix form, answered (PLAYER_ASK in build.py).
  // Every page, once per visitor, until its date. Waits a page if What's new is already up, and skips the page that holds the answer.
  var askData = document.getElementById("ask-data"), A = null;
  try { A = askData && JSON.parse(askData.textContent); } catch (e) {}
  var askTo = A && A.u.split("#");
  var askToday = new Date(), askIso = askToday.getFullYear() + "-" + String(askToday.getMonth() + 1).padStart(2, "0") + "-" + String(askToday.getDate()).padStart(2, "0");
  if (A && !wnShown && store.get("mccs-seen-ask") !== A.id && askIso <= A.until &&
      !(location.pathname === askTo[0] && location.hash === "#" + (askTo[1] || ""))) {
    var ask = document.createElement("div");
    ask.className = "ask"; ask.setAttribute("role", "dialog"); ask.setAttribute("aria-labelledby", "ask-h");
    ask.innerHTML = '<div class="ask-top"><span class="ask-badge" aria-hidden="true">👂</span><p id="ask-h"><b>We hear you!</b><span>A player wrote in:</span></p>' +
      '<button type="button" class="wn-x ask-x" aria-label="Close">✕</button></div>' +
      '<p class="ask-q">“' + esc(A.q) + '”</p><p class="ask-a">' + esc(A.a) + '</p>' +
      '<div class="ask-foot"><a class="btn btn-primary" href="' + esc(A.u) + '">' + esc(A.go || "Show me where") + ' →</a>' +
      '<span>Ask yours with 👎 at the bottom of any page.</span></div>';
    var askDone = function () { store.set("mccs-seen-ask", A.id); };
    var askKey = function (ev) { if (ev.key === "Escape" && !document.querySelector(".search:not([hidden]), .more-sheet:not([hidden])")) askClose(); };
    var askClose = function () {
      askDone(); ask.classList.remove("on"); document.removeEventListener("keydown", askKey);
      setTimeout(function () { ask.remove(); }, 350);
    };
    ask.querySelector(".ask-x").addEventListener("click", askClose);
    ask.querySelector(".ask-foot a").addEventListener("click", function () { askDone(); if (location.pathname === askTo[0]) askClose(); });
    document.addEventListener("keydown", askKey);
    document.body.appendChild(ask);
    setTimeout(function () { ask.classList.add("on"); }, 1200);
  }

  // ---- A link that points at a closed FAQ (/crafting/#amethyst) opens it, so the answer is right there
  function openHashFaq() {
    var t = null;
    try { t = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) {}
    if (t && t.tagName === "DETAILS") t.open = true;
  }
  openHashFaq(); addEventListener("hashchange", openHashFaq);

  // ---- Tap to explain: dotted words (AP, KPQ, mesos...) and the Confirmed/Likely tags open a little bubble.
  // Hover titles never show on phones, so every explanation also works with a tap or the keyboard.
  var tipEl = null, tipFor = null, tipY = 0;
  function hideTip() { if (tipEl) tipEl.classList.remove("on"); tipFor = null; }
  function showTip(el) {
    var text = el.getAttribute("data-tip") || el.getAttribute("title");
    if (!text) return;
    if (tipFor === el) { hideTip(); return; }
    if (!tipEl) { tipEl = document.createElement("div"); tipEl.className = "tipbub"; tipEl.setAttribute("role", "status"); document.body.appendChild(tipEl); }
    tipEl.style.left = "0px"; tipEl.style.top = "0px";
    tipEl.innerHTML = "<b>" + esc(el.textContent.trim()) + "</b> " + esc(text);
    tipEl.classList.add("on"); tipFor = el; tipY = window.scrollY;
    var r = el.getBoundingClientRect(), w = tipEl.offsetWidth, h = tipEl.offsetHeight;
    var left = Math.max(10, Math.min(window.innerWidth - w - 10, r.left + r.width / 2 - w / 2));
    var top = r.top - h - 8;
    if (top < 64) top = r.bottom + 8;
    tipEl.style.left = left + "px"; tipEl.style.top = top + "px";
  }
  var TIPS = "abbr[title], .chip[title], [data-tip]";
  document.querySelectorAll("main abbr[title], main .chip[title]").forEach(function (el) { if (!el.closest("a, button")) el.tabIndex = 0; });
  document.addEventListener("click", function (e) {
    var el = e.target.closest(TIPS);
    if (el && !el.closest("a, button, summary")) { showTip(el); return; }
    if (tipFor && !e.target.closest(".tipbub")) hideTip();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") hideTip();
    else if ((e.key === "Enter" || e.key === " ") && document.activeElement && document.activeElement.matches && document.activeElement.matches(TIPS)) { e.preventDefault(); showTip(document.activeElement); }
  });
  window.addEventListener("scroll", function () { if (tipFor && Math.abs(window.scrollY - tipY) > 40) hideTip(); }, { passive: true });

  // ---- Secrets filters
  var fb = document.querySelector("[data-filters]");
  if (fb) {
    fb.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      fb.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      var f = b.dataset.f;
      document.querySelectorAll("[data-type]").forEach(function (c) { c.hidden = !(f === "all" || c.dataset.type === f); });
    });
  }

  // ---- Search: quick answers from search.json (levels, items, slang), then full-text matches from Pagefind
  var box = document.getElementById("search"), q = document.getElementById("q"), hits = document.getElementById("hits");
  var idx = null, sel = 0, quickHits = [], pfHits = [], pfState = "idle", pf = null, pfTok = 0, pfTimer = 0, curText = "";
  var STOP = {}, LVW = {};
  ("a an the to of in on at for from and or is are am be do does did how what whats where wheres when which who why should can could would " +
   "i im me my you your it its get got go find vs versus with about there this that want need please much many some any").split(" ").forEach(function (w) { STOP[w] = 1; });
  "lv lvl level levels leveling train training grind grinding spot spots map maps exp xp".split(" ").forEach(function (w) { LVW[w] = 1; });
  // Words players type -> words the guide uses
  var SYN = { archer: ["bowman", "hunter", "crossbowman"], archers: ["bowman"], bow: ["bowman", "hunter"], mage: ["magician", "wizard", "cleric"], mages: ["magician"],
    wizard: ["magician"], sin: ["assassin"], dit: ["bandit"], xbow: ["crossbowman", "crossbow"], priest: ["cleric"], fp: ["f/p", "fire/poison"], il: ["i/l", "ice/lightning"],
    "1st": ["first"], first: ["1st"], "2nd": ["second"], second: ["2nd"], "3rd": ["third"], third: ["3rd"], "4th": ["fourth"],
    money: ["mesos", "meso"], meso: ["mesos"], cash: ["nx"], nx: ["cash shop"], train: ["grind", "leveling"], grind: ["train", "leveling"], leveling: ["grind", "train"], xp: ["exp"],
    boat: ["maple island"], pq: ["party quest"], jq: ["jump quest"], hpq: ["moon bunny"], home: ["housing", "house"], house: ["housing"], shop: ["store", "free market"],
    fm: ["free market"], jobup: ["advancement"], advance: ["advancement"], founders: ["founder"], noob: ["beginner", "new player"], newbie: ["beginner"],
    ranking: ["tier list", "rankings"], rankings: ["tier list"], rank: ["tier list", "rankings"], ranks: ["tier list"] };
  var TRY = ["lvl 35", "Halloween", "Iron Ore", "best class", "KPQ", "2nd job"];
  function norm(s) { return " " + String(s || "").toLowerCase().replace(/['’]/g, "").replace(/[^a-z0-9%/+]+/g, " ").trim() + " "; }
  // Words match at the start of a word ("mush" finds Mushmom); 1-2 letter words must match a whole word ("sp" isn't "Spearman")
  function has(hay, w) {
    var alts = [w].concat(SYN[w] || []);
    for (var i = 0; i < alts.length; i++) {
      var a = alts[i];
      if (a.length <= 2 ? new RegExp("[ /]" + a + "[ /]").test(hay) : hay.indexOf(" " + a) >= 0) return a;
    }
    return null;
  }
  function score(it, words, lvl, any, lvTalk) {
    var t = it._t || (it._t = norm(it.t)), hay = it._h || (it._h = norm(it.t + " " + (it.k || "") + " " + (it.x || "") + " " + (it.d || ""))), s = 0, got = 0;
    for (var i = 0; i < words.length; i++) {
      var m = has(hay, words[i]);
      if (!m) { if (any) continue; return 0; }
      if (any && words[i].length <= 2) continue;  // "hp wash": don't match on "hp" alone
      got++; s += t.indexOf(" " + m) >= 0 ? 3 : 1; if (t.indexOf(" " + m + " ") >= 0) s += 1;
    }
    if (any && !got) return 0;
    if (lvl != null) { if (it.lo == null || lvl < it.lo || lvl > it.hi) return 0; s += 5; }
    if (lvTalk && it.u.indexOf("/leveling/") === 0) s += 3;  // "where to level" -> the leveling page first
    return s + (it.k === "page" ? 0.5 : 0);
  }
  function parse(text) {
    var raw = norm(text).trim().split(" ").filter(Boolean), lvl = null, words = [];
    raw.forEach(function (w) {
      var m = w.match(/^(?:lv|lvl|level)?(\d{1,3})$/);
      if (m && +m[1] >= 1 && +m[1] <= 100 && lvl == null) lvl = +m[1]; else if (!STOP[w]) words.push(w);
    });
    if (lvl != null && !words.every(function (w) { return LVW[w]; })) { words.push(String(lvl)); lvl = null; }  // "cleric 35": a word, not a level search
    else if (lvl != null) words = [];  // "where to train 35", "lvl 35"
    if (!words.length && lvl == null) words = raw;
    return { words: words, lvl: lvl };
  }
  function quick(text) {
    if (!text.trim()) return idx.filter(function (i) { return i.k === "page"; });
    var p = parse(text), lvTalk = p.lvl == null && p.words.length > 0 && p.words.every(function (w) { return LVW[w]; });
    var run = function (any) {
      return idx.map(function (i) { return [score(i, p.words, p.lvl, any, lvTalk), i]; }).filter(function (x) { return x[0] > 0; })
        .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 8).map(function (x) { return x[1]; });
    };
    var r = run(false);
    return r.length || p.words.length < 2 ? r : run(true);  // nothing has every word: show what has the most
  }
  function loadPF() {
    if (!pf) pf = import("/pagefind/pagefind.js").then(function (m) {
      return Promise.resolve(m.options ? m.options({ excerptLength: 22 }) : null).then(function () { return m; });
    }).catch(function () { return null; });
    return pf;
  }
  function fullText(text, tok) {
    loadPF().then(function (m) {
      if (!m || tok !== pfTok) return null;
      return m.search(text).then(function (res) { return tok === pfTok ? Promise.all(res.results.slice(0, 5).map(function (r) { return r.data(); })) : null; });
    }).then(function (rows) {
      if (tok !== pfTok) return;
      var seen = {};
      pfHits = (rows || []).map(function (d) {
        var subs = d.sub_results || [], best = subs.slice().sort(function (a, b) { return ((b.locations || []).length) - ((a.locations || []).length); })[0] || d;
        var page = (d.meta && d.meta.title) || d.url;
        return { u: best.url || d.url, t: page, sub: best.title && best.title !== page ? best.title : "", ex: String(best.excerpt || d.excerpt || "").replace(/<(?!\/?mark>)[^>]*>/g, "") };
      }).filter(function (h) { if (seen[h.u]) return false; seen[h.u] = 1; return true; });
      pfState = "done"; draw();
    }).catch(function () { if (tok === pfTok) { pfHits = []; pfState = "done"; draw(); } });
  }
  function draw() {
    if (!hits) return;
    if (!idx) { hits.innerHTML = '<li class="muted">Loading…</li>'; return; }
    var html = quickHits.map(function (it) {
      return '<li role="option"><a href="' + esc(it.u) + '"><span class="h-t"><b>' + esc(it.t) + "</b>" + (it.d ? "<small>" + esc(it.d) + "</small>" : "") +
        '</span><span class="h-k">' + esc(it.k === "page" ? "Page" : it.k) + "</span></a></li>";
    }).join("");
    if (pfHits.length) {
      html += '<li class="h-sec" aria-hidden="true">On the pages</li>' + pfHits.map(function (h) {
        return '<li role="option" class="pf"><a href="' + esc(h.u) + '"><span class="h-t"><b>' + esc(h.t) + (h.sub ? ' <i>› ' + esc(h.sub) + "</i>" : "") + "</b><small>" + h.ex + "</small></span></a></li>";
      }).join("");
    } else if (curText.trim().length >= 3 && pfState === "busy") html += '<li class="muted h-sec">Searching every page…</li>';
    if (!quickHits.length && !pfHits.length && pfState !== "busy") {
      html = '<li class="muted empty"><span aria-hidden="true">🐌</span><div>Even the snail looked everywhere. Try one of these:<p class="h-try">' +
        TRY.map(function (t) { return '<button type="button" data-try="' + esc(t) + '">' + esc(t) + "</button>"; }).join("") + "</p></div></li>";
    }
    hits.innerHTML = html;
    var li = hits.querySelectorAll("[role=option]");
    sel = Math.min(sel, Math.max(0, li.length - 1));
    li.forEach(function (x, i) { x.setAttribute("aria-selected", String(i === sel)); });
  }
  function renderHits(text) {
    curText = text; sel = 0; pfTok++; clearTimeout(pfTimer);
    quickHits = idx ? quick(text) : []; pfHits = [];
    var tok = pfTok, t = text.trim();
    pfState = t.length >= 3 ? "busy" : "idle";
    if (pfState === "busy") pfTimer = setTimeout(function () { fullText(t, tok); }, 160);
    draw();
  }
  function openSearch() {
    if (!box) return;
    box.hidden = false; document.body.classList.add("noscroll"); q.value = ""; renderHits(""); q.focus();
    if (!idx) fetch("/search.json").then(function (r) { return r.json(); }).then(function (d) { idx = d; renderHits(q.value); }).catch(function () {});
    loadPF();
  }
  function closeSearch() { if (box) { box.hidden = true; document.body.classList.remove("noscroll"); } }
  document.addEventListener("click", function (e) {
    var tr = e.target.closest("[data-try]");
    if (tr) { q.value = tr.dataset.try; renderHits(q.value); q.focus(); return; }
    if (e.target.closest("[data-search]")) { e.preventDefault(); openSearch(); }
    else if (e.target.closest("[data-close]") || e.target === box) closeSearch();
    else if (e.target.closest("#hits a")) closeSearch();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && box && box.hidden && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); openSearch(); }
    else if (e.key === "Escape" && box && !box.hidden) closeSearch();
    else if (box && !box.hidden && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
      e.preventDefault(); var li = hits.querySelectorAll("[role=option]"); if (!li.length) return;
      sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + li.length) % li.length;
      li.forEach(function (x, i) { x.setAttribute("aria-selected", String(i === sel)); }); li[sel].scrollIntoView({ block: "nearest" });
    } else if (box && !box.hidden && e.key === "Enter") {
      var a = hits.querySelectorAll("[role=option] a")[sel];
      if (a) { e.preventDefault(); location.href = a.getAttribute("href"); closeSearch(); }
    }
  });
  if (q) q.addEventListener("input", function () { renderHits(q.value); });

  // ---- "Was this page right?" feedback (Web3Forms when a key is set, email otherwise)
  var fb = document.querySelector(".fb");
  if (fb) {
    var fbForm = fb.querySelector(".fb-form"), fbKey = fb.dataset.fbKey, page = location.pathname;
    fb.addEventListener("click", function (e) {
      var b = e.target.closest("[data-fb]"); if (!b) return;
      fb.querySelectorAll("[data-fb]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      ev("Page Vote", { page: page, vote: b.dataset.fb });
      if (b.dataset.fb === "up") { fbForm.hidden = true; store.set("mccs-fb" + page, "up"); toast("Thanks! +1 EXP for the guide"); }
      else { fbForm.hidden = false; fbForm.querySelector("textarea").focus(); }
    });
    fbForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var msg = fbForm.message.value.trim(); if (!msg || fbForm.botcheck.checked) return;
      var subject = "Maple Guide fix: " + page;
      // Optional reply email: Web3Forms uses an "email" field as the reply-to, so Reply in Gmail goes straight to the player. Never sent to analytics.
      var mail = fbForm.email ? fbForm.email.value.trim() : "";
      if (!fbKey) { location.href = "mailto:robertlazau@gmail.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(msg + (mail ? "\n\nReply to: " + mail : "") + "\n\nPage: " + location.href); return; }
      var btn = fbForm.querySelector("button[type=submit]"); btn.disabled = true; btn.textContent = "Sending…";
      var sendBody = { access_key: fbKey, subject: subject, from_name: "Maple Classic Guide", page: location.href, message: msg };
      if (mail) sendBody.email = mail;
      fetch("https://api.web3forms.com/submit", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(sendBody) })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (!d.success) throw new Error(d.message || "failed");
          ev("Fix Sent", { page: page });
          fb.innerHTML = '<p class="fb-q">Got it, thank you! 🍁</p><p class="muted">' + (mail ? "We'll email you back. " : "") + 'We check every report against the game and log fixes on <a href="/updates/">What\'s new</a>.</p>';
          toast("Fix sent! +5 EXP");
        })
        .catch(function () { btn.disabled = false; btn.textContent = "Send fix"; toast("Couldn't send. Try again in a sec?"); });
    });
  }

  // ---- EXP calculator (/leveling/#exp)
  var xc = document.getElementById("expcalc");
  if (xc) {
    var T = JSON.parse(document.getElementById("exp-data").textContent).toNext;
    var f = { lv: document.getElementById("xc-lv"), pct: document.getElementById("xc-pct"), goal: document.getElementById("xc-goal"), rate: document.getElementById("xc-rate") };
    var xo = document.getElementById("xc-out"), timerEl = document.getElementById("xc-timer"), startBtn = document.getElementById("xc-start");
    var fmt = function (n) { return Math.round(n).toLocaleString("en-US"); };
    var big = function (n) { return n >= 1e9 ? (n / 1e9).toFixed(n >= 1e10 ? 1 : 2) + "B" : n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1e4 ? Math.round(n / 1e3) + "k" : fmt(n); };
    var dur = function (h) {
      if (!isFinite(h)) return "";
      if (h < 1) return Math.max(1, Math.round(h * 60)) + " min";
      if (h < 48) return Math.floor(h) + " h " + Math.round((h % 1) * 60) + " min";
      if (h < 24 * 365) return Math.round(h / 24) + " days of non-stop grinding";
      return (h / 24 / 365).toFixed(1) + " years of non-stop grinding";
    };
    var saved = store.get("mccs-exp") || {};
    var qs2 = new URLSearchParams(location.search);
    if (qs2.get("lv") && Number(qs2.get("lv")) !== Number(saved.lv)) { saved.lv = Number(qs2.get("lv")); saved.pct = 0; }
    ["lv", "pct", "goal", "rate"].forEach(function (k) { if (saved[k] != null && saved[k] !== "") f[k].value = saved[k]; });
    if (qs2.get("lv") && !qs2.get("goal")) f.goal.value = Math.min(100, Number(qs2.get("lv")) + 1);
    var clamp = function (v, a, b) { v = Number(v); return isNaN(v) ? a : Math.max(a, Math.min(b, v)); };
    var expAt = function () { var lv = clamp(f.lv.value, 1, 99); return { lv: lv, pct: clamp(f.pct.value, 0, 99.99) }; };
    var calc = function () {
      var c = expAt(), goal = clamp(f.goal.value, c.lv + 1, 100), rate = Number(f.rate.value) || 0;
      store.set("mccs-exp", { lv: f.lv.value, pct: f.pct.value, goal: f.goal.value, rate: f.rate.value });
      var need = T[c.lv - 1] * (1 - c.pct / 100);
      for (var l = c.lv + 1; l < goal; l++) need += T[l - 1];
      var toNext = T[c.lv - 1] * (1 - c.pct / 100);
      var h = '<div class="xc-big"><span>EXP to level ' + goal + '</span><b>' + big(need) + '</b><small>' + fmt(need) + ' EXP</small></div>';
      if (rate > 0) {
        var hrs = need / rate, eta = new Date(Date.now() + hrs * 36e5);
        h += '<div class="xc-big"><span>At ' + big(rate) + ' EXP/hour</span><b>' + dur(hrs) + '</b>' + (hrs < 24 * 60 ? '<small>Done around ' + eta.toLocaleString(undefined, { weekday: "short", hour: "numeric", minute: "2-digit" }) + '</small>' : '') + '</div>';
        h += '<p class="xc-line">Next level (' + (c.lv + 1) + ') in <b>' + dur(toNext / rate) + '</b>.</p>';
      } else h += '<p class="xc-line">Add your EXP per hour (or measure it below) to see how long that takes.</p>';
      var quip = goal >= 100 && c.lv >= 90 ? "Level 99 to 100 alone is 9.5 billion EXP. Bring snacks. Lots of snacks."
        : goal > 90 ? "Heads up: from level 90 every level costs 2.1× the one before. The wall is real."
        : goal >= 30 && c.lv < 30 ? "Level 30 means your 2nd job test. Stock up on potions first."
        : goal >= 10 && c.lv < 10 ? "Level 10 means 1st job. Ride the taxi to your job town before you advance (Beginner discount)." : "";
      if (quip) h += '<p class="xc-quip">' + esc(quip) + '</p>';
      xo.innerHTML = h;
    };
    Object.keys(f).forEach(function (k) { f[k].addEventListener("input", calc); });
    // stopwatch: measure EXP/hour from two readings
    var run = store.get("mccs-exp-run");
    var tick = function () {
      if (!run) { timerEl.textContent = ""; startBtn.textContent = "⏱ Measure my EXP/hour"; return; }
      var m = Math.floor((Date.now() - run.t) / 60000);
      startBtn.textContent = "✅ Stop & calculate"; timerEl.textContent = "Measuring… " + m + " min. Update your level and EXP %, then tap stop.";
    };
    var totalAt = function (lv, pct) { var s = 0; for (var i = 1; i < lv; i++) s += T[i - 1]; return s + T[lv - 1] * pct / 100; };
    startBtn.addEventListener("click", function () {
      var c = expAt();
      if (!run) { run = { t: Date.now(), lv: c.lv, pct: c.pct }; store.set("mccs-exp-run", run); toast("Stopwatch started. Go grind!"); tick(); return; }
      var hrs = (Date.now() - run.t) / 36e5, gained = totalAt(c.lv, c.pct) - totalAt(run.lv, run.pct);
      if (hrs < 1 / 60 || gained <= 0) { toast("Grind a bit longer, then update your EXP %."); return; }
      f.rate.value = Math.round(gained / hrs); run = null; store.set("mccs-exp-run", null); tick(); calc();
      toast("Measured: " + big(Number(f.rate.value)) + " EXP/hour");
    });
    setInterval(tick, 30000); tick(); calc();
  }

  // ---- Scroll simulator (/classic-rules/#scrolls)
  var ss = document.getElementById("scrollsim");
  if (ss) {
    var G = { lesser: { p: 1, n: "Lesser" }, inter: { p: 0.6, n: "Intermediate" }, greater: { p: 0.1, n: "Greater" }, chaos: { p: 0.1, n: "Chaos", boom: 0.5 } };
    // Classic launch values per scroll type: weapon attack 1/2/4/5, magic attack 2/4/8/10, stats 1/2/3/4
    var T = { watk: { lesser: 1, inter: 2, greater: 4, chaos: 5, u: "ATK", w: "Weapon" }, matk: { lesser: 2, inter: 4, greater: 8, chaos: 10, u: "M.ATK", w: "Staff" }, stat: { lesser: 1, inter: 2, greater: 3, chaos: 4, u: "stat", w: "Item" } };
    var typeEl = document.getElementById("ss-type");
    var ty = function () { return T[(typeEl && typeEl.value) || "watk"]; };
    var grade = document.getElementById("ss-grade"), slotsIn = document.getElementById("ss-slots"), itemEl = document.getElementById("ss-item"), log = document.getElementById("ss-log");
    var it;
    var fresh = function () { it = { slots: Math.max(1, Math.min(10, Number(slotsIn.value) || 7)), plus: 0, used: 0, pass: 0, boom: false }; log.innerHTML = ""; draw(); };
    var draw = function () {
      var left = it.slots - it.used;
      itemEl.className = "item" + (it.boom ? " boom" : "");
      itemEl.innerHTML = it.boom ? '<b>💥 BOOM</b><span>Your item is gone. That\'s Chaos for you.</span>'
        : '<b>' + ty().w + ' +' + it.plus + ' ' + ty().u + '</b><span>' + left + ' slot' + (left === 1 ? "" : "s") + ' left · ' + it.pass + ' of ' + it.used + ' passed</span>';
      document.getElementById("ss-one").disabled = document.getElementById("ss-all").disabled = it.boom || left <= 0;
    };
    var one = function () {
      if (it.boom || it.used >= it.slots) return;
      var g = G[grade.value], ok = Math.random() < g.p, li = document.createElement("li");
      it.used++;
      var gain = ty()[grade.value];
      if (ok) { it.plus += gain; it.pass++; li.className = "ok"; li.textContent = "✨ " + g.n + " passed: +" + gain; }
      else if (g.boom && Math.random() < g.boom) { it.boom = true; li.className = "boom"; li.textContent = "💥 " + g.n + " failed and destroyed the item"; }
      else { li.className = "fail"; li.textContent = "💨 " + g.n + " failed (slot used)"; }
      log.prepend(li); draw();
    };
    document.getElementById("ss-one").addEventListener("click", one);
    document.getElementById("ss-all").addEventListener("click", function () { while (!it.boom && it.used < it.slots) one(); if (!it.boom && it.used) toast(it.plus >= it.slots * ty().inter ? "Perfect item! Screenshot it." : "Done: +" + it.plus + " " + ty().u); });
    if (typeEl) typeEl.addEventListener("change", fresh);
    document.getElementById("ss-reset").addEventListener("click", fresh);
    slotsIn.addEventListener("change", fresh);
    fresh();
  }

  // ---- "More" menu on the phone tab bar
  var moreBtn = document.querySelector("[data-more]"), sheet = document.getElementById("more-sheet");
  if (moreBtn && sheet) {
    var setMore = function (open) {
      sheet.hidden = !open; moreBtn.setAttribute("aria-expanded", String(open));
      document.documentElement.style.overflow = open ? "hidden" : "";
      if (open) sheet.querySelector(".more-box").focus({ preventScroll: true }); else moreBtn.focus({ preventScroll: true });
    };
    moreBtn.addEventListener("click", function () { setMore(sheet.hidden); });
    sheet.addEventListener("click", function (e) { if (e.target === sheet || e.target.closest("[data-more-close]")) setMore(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !sheet.hidden) setMore(false); });
  }

  // ---- Event countdowns (/events/) and the home launch banner
  var nowT = Date.now();
  document.querySelectorAll("[data-at]").forEach(function (el) {
    var at = Date.parse(el.dataset.at), card = el.closest(".evt"), badge = card && card.querySelector(".evt-live");
    if (!badge || isNaN(at)) return;
    var days = Math.ceil((at - nowT) / 86400000);
    var endT = el.dataset.end ? Date.parse(el.dataset.end) : NaN;
    if (!isNaN(endT) && nowT >= endT) { badge.textContent = "Ended"; badge.className = "evt-live off"; }
    else if (nowT >= at) { badge.textContent = "Live now"; badge.className = "evt-live on"; }
    else { badge.textContent = days <= 1 ? "Tomorrow" : "In " + days + " days"; badge.className = "evt-live soon"; }
  });
  var lb = document.querySelector("[data-launch-news]");
  if (lb && nowT >= Date.parse("2026-10-21T18:00:00Z")) lb.textContent = "Classic World is live: events and patch notes";

  // ---- Top bar dropdowns: one open at a time, close on outside click or Escape
  var dds = document.querySelectorAll(".nav .dd");
  dds.forEach(function (d) { d.addEventListener("toggle", function () { if (d.open) dds.forEach(function (o) { if (o !== d) o.open = false; }); }); });
  document.addEventListener("click", function (e) { if (!e.target.closest(".nav .dd")) dds.forEach(function (d) { d.open = false; }); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") dds.forEach(function (d) { if (d.open) { d.open = false; d.querySelector("summary").focus(); } }); });

  // ---- Deadline countdowns (home): hide anything past its date
  document.querySelectorAll("[data-left]").forEach(function (el) {
    var end = Date.parse(el.dataset.left), host = el.closest("[data-dl]");
    if (isNaN(end)) return;
    var ms = end - nowT;
    if (ms <= 0) { if (host) host.hidden = true; return; }
    var d = Math.floor(ms / 86400000);
    el.textContent = d < 1 ? "Last day!" : d === 1 ? "1 day left" : d + " days left";
    if (d < 3) el.classList.add("urgent");
  });
  var dlb = document.querySelector(".dlbar");
  if (dlb && !dlb.querySelector("[data-dl]:not([hidden])")) dlb.hidden = true;

  // ---- Citizenship grade planner (/citizenship/): saved on this device only
  var gsel = document.getElementById("gsel"), gdEl = document.getElementById("gdata");
  if (gsel && gdEl) {
    var gd = JSON.parse(gdEl.textContent), gout = document.getElementById("gout");
    var drawG = function () {
      var g = Number(gsel.value), n = gd[g];
      document.querySelectorAll("tr[data-g]").forEach(function (tr) { var x = Number(tr.dataset.g); tr.classList.toggle("have", x <= g); tr.classList.toggle("next", x === g + 1); });
      if (g === 0) gout.innerHTML = "<b>Next:</b> sign up at level 12 with Arthur (Henesys) or Roxy (Kerning).";
      else if (!n) gout.innerHTML = "<b>Citizen of Honor!</b> You maxed it. Enjoy those earrings.";
      else gout.innerHTML = "<b>Next: grade " + n[0] + ", " + esc(n[1]) + ".</b> Level " + n[2] + " and " + n[3].toLocaleString("en-US") + " points, about " + n[7] + " days. Unlocks: " + esc(n[6]) + ".";
    };
    var sg = store.get("mccs-cit");
    if (sg != null) gsel.value = String(sg);
    gsel.addEventListener("change", function () { store.set("mccs-cit", Number(gsel.value)); drawG(); if (Number(gsel.value) === 2) toast("Grade 2! Go buy that house 🏠"); });
    drawG();
  }

  // ---- Daily gift tracker (/events/). data-jb names the storage key, so each run of the event starts empty.
  var jbEl = document.querySelector("[data-jb]");
  if (jbEl) {
    var jbKey = jbEl.dataset.jb || "mccs-jb";
    var got = store.get(jbKey) || [], jbBtns = jbEl.querySelectorAll(".jb-g button"), jbOut = document.getElementById("jb-out");
    var drawJb = function () {
      jbBtns.forEach(function (b, i) { b.setAttribute("aria-pressed", String(got.indexOf(i) > -1)); });
      jbOut.textContent = got.length + " of 14 claimed" + (got.length === 14 ? " 🎉" : "");
    };
    jbBtns.forEach(function (b, i) {
      b.addEventListener("click", function () {
        var k = got.indexOf(i);
        if (k > -1) got.splice(k, 1); else { got.push(i); toast(got.length === 14 ? "All 14 gifts! Nice." : "Gift claimed! +1 EXP"); }
        store.set(jbKey, got); drawJb();
      });
    });
    drawJb();
  }

  // ---- Hit chance checker (/leveling/#hit), NiaMeowDB's hit formula
  var hc = document.getElementById("hitchk");
  if (hc) {
    var hl = document.getElementById("hc-lv"), ha = document.getElementById("hc-acc"), sv = store.get("mccs-acc");
    if (sv) { hl.value = sv.lv; ha.value = sv.acc; }
    var phit = function (acc, plv, mlv, eva) {
      var L = Math.max(0, mlv - plv), A = acc * 100 / (10 * L + 255);
      if (A <= 0) return 0;
      var f = 0.15 + 0.20 / (1 + Math.exp((A - eva) / 12)), q = eva / A;
      if (q <= 1 - f) return 1; if (q >= 1 + f) return 0;
      return (1 + f - q) / (2 * f);
    };
    var drawH = function () {
      var lv = Math.max(1, Math.min(100, Number(hl.value) || 1)), acc = Math.max(0, Number(ha.value) || 0);
      store.set("mccs-acc", { lv: lv, acc: acc });
      hc.querySelectorAll("tr[data-lv]").forEach(function (tr) {
        var mlv = Number(tr.dataset.lv), av = Number(tr.dataset.av), pct = Math.floor(phit(acc, lv, mlv, av) * 100), need = 0;
        for (var a = 1; a < 800; a++) { if (phit(a, lv, mlv, av) >= 1) { need = a; break; } }
        var c = tr.querySelector(".hc-out");
        c.className = "hc-out " + (pct >= 100 ? "ok" : pct >= 70 ? "meh" : "bad");
        c.innerHTML = "<b>" + pct + "%</b><small>" + (pct >= 100 ? "never miss" : "need " + need + " ACC") + "</small>";
      });
    };
    [hl, ha].forEach(function (x) { x.addEventListener("input", drawH); });
    drawH();
  }

  // ---- Boss respawn timers (/bosses/): saved on this device only
  var timers = store.get("mccs-boss") || {};
  var tEls = document.querySelectorAll(".timer[data-boss]");
  function fmt(ms) { var m = Math.max(0, Math.round(ms / 60000)); return m >= 60 ? Math.floor(m / 60) + "h " + (m % 60) + "m" : m + "m"; }
  function drawTimers() {
    var now = Date.now();
    tEls.forEach(function (el) {
      var t = timers[el.dataset.boss], out = el.querySelector(".timer-out"), b = el.querySelector("[data-kill]");
      if (!t) { out.textContent = ""; out.classList.remove("ready"); b.textContent = "⏱ I just killed it"; return; }
      var lo = t + Number(el.dataset.min) * 60000, hi = t + Number(el.dataset.max) * 60000;
      b.textContent = "⏱ Killed it again";
      if (now < lo) { out.classList.remove("ready"); out.textContent = "Back in " + fmt(lo - now) + (hi > lo ? " to " + fmt(hi - now) : ""); }
      else if (now < hi) { out.classList.add("ready"); out.textContent = "Spawn window open now! Up to " + fmt(hi - now) + " left."; }
      else { out.classList.add("ready"); out.textContent = "Should be up. Go check!"; }
    });
  }
  if (tEls.length) {
    tEls.forEach(function (el) {
      el.querySelector("[data-kill]").addEventListener("click", function () {
        timers[el.dataset.boss] = Date.now(); store.set("mccs-boss", timers); drawTimers();
        toast("Timer started. GG!");
      });
    });
    drawTimers(); setInterval(drawTimers, 30000);
  }

  // ---- KPQ combo tracker: tap combos as you try them, long-press or double-tap the winner
  document.querySelectorAll("[data-combo]").forEach(function (box) {
    box.addEventListener("click", function (e) {
      if (e.target.closest(".combo-reset")) { box.querySelectorAll(".combo-g button").forEach(function (b) { b.setAttribute("aria-pressed", "false"); b.classList.remove("win"); }); return; }
      var b = e.target.closest(".combo-g button"); if (!b) return;
      var on = b.getAttribute("aria-pressed") !== "true";
      b.setAttribute("aria-pressed", String(on)); b.classList.remove("win");
      var left = box.querySelectorAll('.combo-g button[aria-pressed="false"]').length;
      if (on && left === 1) toast("Only one left. That's gotta be it!");
    });
    box.addEventListener("dblclick", function (e) {
      var b = e.target.closest(".combo-g button"); if (!b) return;
      b.setAttribute("aria-pressed", "false"); b.classList.add("win"); toast("Cleared! On to the next stage.");
    });
  });

  // ---- Quest checklist (/quests/)
  var qs = document.querySelectorAll(".quest[data-q]");
  if (qs.length) {
    var done = store.get("mccs-quests") || {};
    var drawBands = function () {
      document.querySelectorAll("[data-bandgrid]").forEach(function (g) {
        var all = g.querySelectorAll(".quest").length, d = g.querySelectorAll(".quest.done").length;
        var p = document.querySelector('[data-band="' + g.dataset.bandgrid + '"]');
        if (p) p.textContent = d ? "✓ " + d + "/" + all : "";
      });
    };
    qs.forEach(function (q) {
      var b = q.querySelector(".q-done");
      var set = function (v) { q.classList.toggle("done", v); b.setAttribute("aria-pressed", String(v)); b.textContent = v ? "✓ Done" : "Mark done"; };
      set(!!done[q.dataset.q]);
      b.addEventListener("click", function () {
        var v = !done[q.dataset.q]; if (v) done[q.dataset.q] = 1; else delete done[q.dataset.q];
        store.set("mccs-quests", done); set(v); drawBands();
        if (v) { toast("Quest complete! +EXP"); sfxPlay("quest"); celebrate(); }
      });
    });
    drawBands();
    var hideDone = document.getElementById("q-hide");
    if (hideDone) {
      var applyHide = function () { document.body.classList.toggle("hide-done", hideDone.checked); store.set("mccs-hide-done", hideDone.checked); };
      hideDone.checked = !!store.get("mccs-hide-done");
      hideDone.addEventListener("change", applyHide); applyHide();
    }
  }

  // ---- Quest walkthrough (/quests/<slug>/): tick steps as you go; ticking the last one marks the quest done on /quests/ too
  var qp = document.querySelector("[data-qpage]");
  if (qp) {
    var qkey = qp.dataset.qpage, allSteps = store.get("mccs-steps") || {}, mine = allSteps[qkey] || [];
    var qdone = store.get("mccs-quests") || {};
    var boxes = [].slice.call(qp.querySelectorAll(".qstep input"));
    var qbtn = qp.querySelector(".qp-done"), qprog = qp.querySelector(".qp-prog");
    var setQ = function (v) {
      if (v) qdone[qkey] = 1; else delete qdone[qkey];
      store.set("mccs-quests", qdone);
      qbtn.setAttribute("aria-pressed", String(v)); qbtn.textContent = v ? "✓ Quest done" : "Mark quest done";
    };
    var drawQ = function () {
      var n = boxes.filter(function (b) { return b.checked; }).length;
      qprog.textContent = n ? "✓ " + n + "/" + boxes.length : "";
    };
    boxes.forEach(function (b, i) {
      b.checked = mine.indexOf(i) > -1;
      b.closest("li").classList.toggle("ok", b.checked);
      b.addEventListener("change", function () {
        mine = mine.filter(function (x) { return x !== i; }); if (b.checked) mine.push(i);
        allSteps[qkey] = mine; store.set("mccs-steps", allSteps);
        b.closest("li").classList.toggle("ok", b.checked); drawQ();
        if (b.checked && mine.length === boxes.length) { setQ(true); toast("Quest complete! +EXP"); sfxPlay("quest"); celebrate(); }
        else if (b.checked) sfxPlay("tick");
      });
    });
    setQ(!!qdone[qkey]); drawQ();
    qbtn.addEventListener("click", function () { var v = !qdone[qkey]; setQ(v); if (v) { toast("Quest complete! +EXP"); sfxPlay("quest"); celebrate(); } });
  }

  // ---- Leveling (/leveling/): "I'm level __" picks the best spot, highlights it and scrolls there
  var pickIn = document.getElementById("pick-lv");
  if (pickIn) {
    var pickOut = document.getElementById("pick-out");
    var routeLis = [].slice.call(document.querySelectorAll(".route li[data-from]"));
    var calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
    // Minimaps and sprites above the spot load as we scroll past them and push it down the page.
    // Re-align each time one lands, for a few seconds or until the player scrolls on their own.
    var holdSpot = function (li) {
      var until = Date.now() + 4000;
      var fix = function () {
        if (Date.now() > until) return;
        var off = li.getBoundingClientRect().top - (parseFloat(getComputedStyle(li).scrollMarginTop) || 0);
        if (Math.abs(off) > 24) li.scrollIntoView({ block: "start" });
      };
      setTimeout(function () {
        ["wheel", "touchmove", "keydown", "mousedown"].forEach(function (ev) { addEventListener(ev, function () { until = 0; }, { once: true, passive: true }); });
      }, 0);
      routeLis.forEach(function (x) { x.querySelectorAll("img").forEach(function (im) { if (!im.complete) { im.addEventListener("load", fix); im.addEventListener("error", fix); } }); });
      setTimeout(fix, calm ? 50 : 1200);
    };
    var pickSpot = function () {
      var lv = Math.round(Number(pickIn.value));
      if (!lv || lv < 1 || lv > 100) { pickOut.textContent = "Type a level from 1 to 100."; return; }
      var inBand = function (li) { return +li.dataset.from <= lv && lv <= +li.dataset.to; };
      var fits = routeLis.filter(function (li) { return inBand(li) && !li.classList.contains("future"); });
      if (!fits.length) fits = routeLis.filter(inBand);
      // Picked a class in "Your run" on the home page? Spots tagged for it come first, then spots for everyone
      var run = store.get("mccs-run") || {}, mine = run.job ? [run.cls, run.job].concat(run.job === "il-wizard" ? ["magician (ice)"] : []) : [];
      var score = function (li) { var b = (li.dataset.best || "").split("|"); return b.some(function (t) { return mine.indexOf(t) > -1; }) ? 2 : b.indexOf("all") > -1 ? 1 : 0; };
      fits.sort(function (a, b) { return (score(b) - score(a)) || (b.dataset.from - a.dataset.from) || (a.dataset.to - b.dataset.to); });
      routeLis.forEach(function (x) { x.classList.remove("hit"); });
      var li = fits[0];
      if (!li) { pickOut.textContent = "No set spot at that level. Grind wherever you kill fastest."; return; }
      li.classList.add("hit");
      var spotName = function (x) { return (x.querySelector(".map").firstChild.textContent || "").trim(); };
      var also = fits.slice(1).map(function (x) { return '<a href="#' + x.id + '">' + esc(spotName(x).split(" / ")[0]) + "</a>"; });
      pickOut.innerHTML = "Level " + lv + "? Head to <b>" + esc(spotName(li)) + "</b>." + (also.length ? " Also good: " + also.join(", ") + "." : "");
      li.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" });
      holdSpot(li);
      store.set("mccs-pick-lv", lv);
      if (history.replaceState) history.replaceState(null, "", "#" + li.id);
    };
    var homeRun = store.get("mccs-run") || {};
    var savedLv = store.get("mccs-pick-lv") || (homeRun.job && homeRun.lv);
    if (savedLv) pickIn.value = savedLv;
    // Picked a job in "Your run"? Open its list under "Training by class"
    var myJob = homeRun.job && document.getElementById("class-" + homeRun.job);
    if (myJob) myJob.open = true;
    // Arriving from "How to get there" (/leveling/#lv-41-46): mark that spot and hold it in view too
    var arrived = location.hash && document.getElementById(location.hash.slice(1));
    if (arrived && routeLis.indexOf(arrived) > -1) { arrived.classList.add("hit"); holdSpot(arrived); }
    addEventListener("hashchange", function () {
      var t = document.getElementById(location.hash.slice(1));
      if (t && routeLis.indexOf(t) > -1) { routeLis.forEach(function (x) { x.classList.remove("hit"); }); t.classList.add("hit"); holdSpot(t); }
    });
    document.getElementById("pick-go").addEventListener("click", pickSpot);
    pickIn.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); pickSpot(); } });
  }

  // ---- Price check (/prices/): search an item, then one tap opens a price site and copies the item name
  var pcData = document.getElementById("pc-data");
  if (pcData) {
    var PC = JSON.parse(pcData.textContent);
    var pcQ = document.getElementById("pc-q"), pcOut = document.getElementById("pc-out");
    var norm = function (t) { return String(t || "").toLowerCase().replace(/[^a-z0-9%]+/g, " ").trim(); };
    var pcCard = function (it) {
      var ic = it.ic ? '<img class="pc-ic" src="' + PC.api + "/item/" + it.ic + '/icon" alt="" referrerpolicy="no-referrer" onerror="this.remove()">' : '<span class="pc-ic emo" aria-hidden="true">📦</span>';
      var price = it.p ? '<p class="pc-p"><b>~' + Number(it.p[0]).toLocaleString("en-US") + " mesos</b> <span>" + esc(it.p[1]) + "</span></p>"
        : '<p class="pc-p muted">No price on this page yet. Check it live:</p>';
      var meta = (it.from && it.from.length ? "<span>Dropped by " + esc(it.from.join(", ")) + "</span>" : "") + (it.use && it.use.length ? "<span>Crafters use it for " + esc(it.use.join(", ")) + "</span>" : "");
      var btns = PC.sites.map(function (s) { return '<a class="btn btn-ghost sm" href="' + s[1] + '" target="_blank" rel="noopener" data-copy="' + esc(it.n) + '">' + esc(s[0]) + " ↗</a>"; }).join("");
      return '<div class="pc-card">' + ic + '<div class="pc-b"><h3>' + esc(it.n) + "</h3>" + price + (meta ? '<p class="pc-m">' + meta + "</p>" : "") + '<div class="pc-btns">' + btns + "</div></div></div>";
    };
    var pcShow = function (text) {
      var q = norm(text);
      if (q.length < 2) { pcOut.innerHTML = ""; return; }
      var hits = PC.items.filter(function (it) { return norm(it.n).indexOf(q) > -1; })
        .sort(function (a, b) { return (norm(b.n).indexOf(q) === 0) - (norm(a.n).indexOf(q) === 0) || (!!b.p - !!a.p) || a.n.length - b.n.length; }).slice(0, 6);
      pcOut.innerHTML = hits.length ? hits.map(pcCard).join("") : pcCard({ n: String(text).trim(), ic: null, from: [], use: [], p: null });
    };
    pcQ.addEventListener("input", function () { pcShow(pcQ.value); });
    document.querySelector(".pc-chips").addEventListener("click", function (e) {
      var b = e.target.closest("[data-item]"); if (!b) return;
      pcQ.value = b.dataset.item; pcShow(pcQ.value); toast("Nice pick. Tap a site to see its live price.");
    });
    pcOut.addEventListener("click", function (e) {
      var a = e.target.closest("[data-copy]"); if (!a) return;
      var n = a.dataset.copy;
      if (navigator.clipboard) navigator.clipboard.writeText(n).then(function () { toast('Copied "' + n + '". Paste it into their search.'); }, function () {});
    });
    var asked = new URLSearchParams(location.search).get("item");
    if (asked) { pcQ.value = asked; pcShow(asked); }
  }

  // ==== Game feel: sounds, walking sprites, card light, magnetic buttons, scroll reveals =========================
  // Ported from the cinema-pass kit (Kyree Films effects.tsx / sfx.ts), retinted to maple orange. Only transform and
  // opacity move; everything settles into its finished state for "reduce motion"; mouse effects need a real mouse.
  var mq = function (q) { return !!(window.matchMedia && window.matchMedia(q).matches); };
  var calm = mq("(prefers-reduced-motion: reduce)"), mouse = mq("(hover: hover) and (pointer: fine)");

  // ---- Game sounds: made on the fly with Web Audio (no files). OFF until the visitor turns them on (mccs-sfx).
  var actx = null;
  function sfxOn() { return store.get("mccs-sfx") === true; }
  function audio() {
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
    actx = actx || new AC(); if (actx.state === "suspended") actx.resume();
    return actx;
  }
  function tone(a, type, f, start, len, vol, endF) {
    var o = a.createOscillator(), g = a.createGain();
    o.type = type; o.frequency.setValueAtTime(f, start);
    if (endF) o.frequency.exponentialRampToValueAtTime(endF, start + len);
    g.gain.setValueAtTime(0.0001, start); g.gain.exponentialRampToValueAtTime(vol, start + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, start + len);
    o.connect(g).connect(a.destination); o.start(start); o.stop(start + len + 0.02);
  }
  // kind: "tick" (a step ticked), "quest" (quest done), "level" (level-up milestone), "hop" (poked a monster), "blip" (sound turned on)
  function sfxPlay(kind, force) {
    if (!force && !sfxOn()) return;
    var a; try { a = audio(); } catch (e) { return; } if (!a) return;
    var t = a.currentTime;
    if (kind === "tick") tone(a, "square", 1320, t, 0.05, 0.035);
    else if (kind === "hop") tone(a, "square", 330, t, 0.16, 0.05, 990);
    else if (kind === "blip") tone(a, "square", 880, t, 0.09, 0.06, 1320);
    else if (kind === "quest" && party) { [[523.25, 0, 0.14], [698.46, 0.16, 0.2], [698.46, 0.38, 0.09], [698.46, 0.48, 0.14], [880, 0.64, 0.34]].forEach(function (n) { tone(a, "square", n[0], t + n[1], n[2], 0.06); }); } // the first five notes of "Auld Lang Syne"
    else if (kind === "quest") { [659.25, 783.99, 1046.5].forEach(function (f, i) { tone(a, "square", f, t + i * 0.08, 0.13, 0.06); }); }
    else if (kind === "level") { [523.25, 659.25, 783.99, 1046.5].forEach(function (f, i) { tone(a, "square", f, t + i * 0.07, 0.12, 0.07); }); tone(a, "square", 1567.98, t + 0.3, 0.28, 0.05); }
  }
  document.querySelectorAll("[data-sfx]").forEach(function (b) {
    var draw = function () { var on = sfxOn(); b.setAttribute("aria-pressed", String(on)); b.title = on ? "Game sounds (on)" : "Game sounds (off)"; };
    draw();
    b.addEventListener("click", function () { var on = !sfxOn(); store.set("mccs-sfx", on); draw(); if (on) sfxPlay("blip", true); toast(on ? "Sounds on 🔊" : "Sounds off"); });
  });
  document.querySelectorAll(".cast img").forEach(function (img) { img.addEventListener("click", function () { sfxPlay("hop"); }); });

  // ---- Monsters walk when you hover their card (maplestory.io serves a "move" animation next to "stand").
  // A swap only happens once the walking GIF has loaded, so a monster with no walk never disappears.
  if (mouse && !calm) {
    var walkOK = {};
    var CARD = ".card, .quest, .route li, .spot, .stage, .tier li, .boss, .kp, .evt";
    var swap = function (card, walk) {
      card.querySelectorAll('img[src*="/mob/"]').forEach(function (img) {
        var src = img.getAttribute("src");
        if (walk && /\/render\/stand$/.test(src)) {
          var to = src.replace(/\/render\/stand$/, "/render/move");
          var go = function () { if (card.matches(":hover")) { img.dataset.stand = src; img.setAttribute("src", to); } };
          if (walkOK[to] === true) go();
          else if (walkOK[to] !== false) { var t = new Image(); t.referrerPolicy = "no-referrer"; t.onload = function () { walkOK[to] = true; go(); }; t.onerror = function () { walkOK[to] = false; }; t.src = to; }
        } else if (!walk && img.dataset.stand) { img.setAttribute("src", img.dataset.stand); delete img.dataset.stand; }
      });
    };
    document.addEventListener("pointerover", function (e) { var c = e.target.closest && e.target.closest(CARD); if (c && !c.contains(e.relatedTarget)) swap(c, true); });
    document.addEventListener("pointerout", function (e) { var c = e.target.closest && e.target.closest(CARD); if (c && !c.contains(e.relatedTarget)) swap(c, false); });
  }

  // ---- Card light (a soft maple light follows the mouse) and magnetic buttons (they lean toward the cursor)
  if (mouse) {
    var GLOW = ".tiles .card, .grid > .card, .qgrid .quest, .route li, .picks .pick";
    var MAG = [].slice.call(document.querySelectorAll(".hero .btn-primary, #pick-go, .tipjar .coffee, .coffee.big"));
    var leans = new Map(), leanFrame = 0;
    var stepLean = function () {
      leanFrame = 0;
      leans.forEach(function (s, el) {
        s.cx += (s.tx - s.cx) * 0.22; s.cy += (s.ty - s.cy) * 0.22;
        if (!s.tx && !s.ty && Math.abs(s.cx) < 0.1 && Math.abs(s.cy) < 0.1) { el.style.translate = ""; leans.delete(el); return; }
        el.style.translate = s.cx.toFixed(2) + "px " + s.cy.toFixed(2) + "px";
      });
      if (leans.size) leanFrame = requestAnimationFrame(stepLean);
    };
    var lean = function (el, tx, ty) { var s = leans.get(el) || { tx: 0, ty: 0, cx: 0, cy: 0 }; s.tx = tx; s.ty = ty; leans.set(el, s); if (!leanFrame) leanFrame = requestAnimationFrame(stepLean); };
    document.addEventListener("pointermove", function (e) {
      if (e.pointerType !== "mouse") return;
      var card = e.target.closest && e.target.closest(GLOW);
      if (card) { var r = card.getBoundingClientRect(); card.style.setProperty("--gx", (e.clientX - r.left) + "px"); card.style.setProperty("--gy", (e.clientY - r.top) + "px"); }
      if (calm) return;
      var m = MAG.filter(function (el) { return el.contains(e.target); })[0];
      leans.forEach(function (_, el) { if (el !== m) lean(el, 0, 0); });
      if (m) {
        var b = m.getBoundingClientRect(), clamp = function (v) { return Math.max(-8, Math.min(8, v)); };
        lean(m, clamp((e.clientX - (b.left + b.width / 2)) * 0.25), clamp((e.clientY - (b.top + b.height / 2)) * 0.25));
      }
    }, { passive: true });
    document.documentElement.addEventListener("pointerleave", function () { leans.forEach(function (_, el) { lean(el, 0, 0); }); });
  }

  // ---- Scroll reveals: cards that start below the fold ease in the first time they're scrolled to.
  // Anything on screen at load is never touched, and without JavaScript nothing is hidden at all.
  // (Skipped when the page opens at an #anchor: the browser jumps there after this runs, so "below the fold" isn't known yet.)
  // Also skipped on reload and back/forward, where the browser restores an old scroll position after this runs.
  var navType = ""; try { navType = (performance.getEntriesByType("navigation")[0] || {}).type || ""; } catch (e) {}
  // And skipped for search engines and test browsers, so every card is visible to them without scrolling.
  var robot = /bot|crawl|spider|slurp|bingpreview|lighthouse|headless|google/i.test(navigator.userAgent) || navigator.webdriver;
  if (!calm && !robot && !location.hash && navType !== "reload" && navType !== "back_forward" && "IntersectionObserver" in window) {
    var RV =".tiles > .card, .grid > .card, .qgrid > .quest, .route > li, .picks > .pick, .evt, ol.stages > li.stage";
    var io = new IntersectionObserver(function (list) {
      list.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        requestAnimationFrame(function () { requestAnimationFrame(function () { en.target.classList.add("rv-in"); }); });
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    var below = 0;
    document.querySelectorAll(RV).forEach(function (el) {
      if (el.getBoundingClientRect().top < window.innerHeight) return;
      el.style.setProperty("--i", String(below++ % 4)); el.classList.add("rv"); io.observe(el);
    });
    // the reveal transition must not slow down the card light or hover lifts later
    document.addEventListener("transitionend", function (e) { if (e.target.classList && e.target.classList.contains("rv-in")) e.target.classList.remove("rv", "rv-in"); });
  }

  // ==== New Year: <html class="newyear"> is set in <head> (SEASON in build.py: to Jan 10, or ?newyear=1) ==========
  // Pixel fireworks in the home page sky, and a confetti burst when you finish a quest or hit a level milestone. Both use
  // vendor/confetti.min.js (ISC), loaded only in season, only when needed, never in the pop-out window and never for reduced
  // motion. The fireworks button in the header turns them off and remembers it (mccs-fireworks).
  var party = document.documentElement.classList.contains("newyear");
  var FW = [["#f0c45e", "#f6f1ea"], ["#b3a4ff", "#f6f1ea"], ["#7fe0d0", "#f0c45e"], ["#ff9fb5", "#f6f1ea"]];
  function loadJs(src, cb) { var s = document.createElement("script"); s.src = src; s.async = true; s.onload = cb; document.head.appendChild(s); }
  function fwWanted() { return party && !calm && !popped && store.get("mccs-fireworks") !== false; }
  function withConfetti(fn) { if (window.confetti) fn(); else loadJs("/vendor/confetti.min.js", function () { if (window.confetti) fn(); }); }
  function burst(shoot, x, y, more) {
    shoot(Object.assign({ particleCount: 44, spread: 360, startVelocity: 15, decay: 0.92, gravity: 0.45, ticks: 85, scalar: 0.62, flat: true, shapes: ["square"],
                          colors: FW[Math.floor(Math.random() * FW.length)], origin: { x: x, y: y }, disableForReducedMotion: true }, more));
  }
  function celebrate() {
    if (!fwWanted()) return;
    withConfetti(function () {
      var base = { particleCount: 55, spread: 70, startVelocity: 42, ticks: 220, scalar: 0.9, zIndex: 58, flat: true, disableForReducedMotion: true,
                   colors: ["#f0c45e", "#8f7be8", "#62c7b8", "#f6f1ea"], shapes: ["square"] };
      window.confetti(Object.assign({}, base, { angle: 60, origin: { x: 0.08, y: 0.8 } }));
      window.confetti(Object.assign({}, base, { angle: 120, origin: { x: 0.92, y: 0.8 } }));
    });
  }
  // Home page: a burst every few seconds behind the hero, only while it's on screen, and it stops by itself after 16
  var heroEl = document.querySelector(".hero"), sky = null, skyOn = false, skyLeft = 16, skyT = 0;
  function skyBurst() {
    var small = mq("(max-width: 899px)");
    burst(sky, small ? 0.1 + Math.random() * 0.8 : 0.62 + Math.random() * 0.33, 0.1 + Math.random() * (small ? 0.35 : 0.28));
  }
  function skyNext() {
    clearTimeout(skyT);
    if (!sky || !skyOn || skyLeft <= 0 || !fwWanted()) return;
    if (!document.hidden) { skyBurst(); skyLeft--; }
    skyT = setTimeout(skyNext, skyLeft > 13 ? 420 : 2600 + Math.random() * 1800);
  }
  function skyStart() {
    if (!heroEl || !fwWanted()) return;
    withConfetti(function () {
      if (!sky) {
        var cv = document.createElement("canvas"); cv.className = "ny-sky"; cv.setAttribute("aria-hidden", "true"); heroEl.appendChild(cv);
        sky = window.confetti.create(cv, { resize: true });
        if (window.IntersectionObserver) new IntersectionObserver(function (es) { skyOn = es[es.length - 1].isIntersecting; skyNext(); }, { threshold: 0.25 }).observe(heroEl);
      } else skyNext();
    });
  }
  if (party) {
    // Two switches share one setting: the header button (computers) and the one in the More sheet (phones)
    var fwBtns = [].slice.call(document.querySelectorAll("[data-fw]"));
    var drawFw = function () { var on = store.get("mccs-fireworks") !== false; fwBtns.forEach(function (b) { b.setAttribute("aria-pressed", String(on)); b.title = on ? "Fireworks (on)" : "Fireworks (off)"; }); };
    drawFw();
    fwBtns.forEach(function (b) {
      b.addEventListener("click", function () {
        var on = store.get("mccs-fireworks") === false; store.set("mccs-fireworks", on); drawFw();
        if (on) {
          withConfetti(function () { [0.25, 0.75, 0.5].forEach(function (x, i) { setTimeout(function () { if (fwWanted()) burst(window.confetti, x, 0.22 + 0.08 * i, { zIndex: 58, scalar: 0.8, startVelocity: 20 }); }, i * 260); }); });
          skyLeft = 13; skyStart();
        } else { clearTimeout(skyT); if (sky) sky.reset(); if (window.confetti) window.confetti.reset(); }
        toast(on ? "Happy New Year! 🎆" : "Fireworks off");
      });
    });
    var later = function () { if (window.requestIdleCallback) window.requestIdleCallback(skyStart, { timeout: 2000 }); else setTimeout(skyStart, 400); };
    if (document.readyState === "complete") later(); else window.addEventListener("load", later);
  }

  // ---- Your run (home page)
  var dataEl = document.getElementById("finder-data");
  if (!dataEl) return;
  var D = JSON.parse(dataEl.textContent);
  var out = document.getElementById("finder-out"), chips = document.getElementById("jobchips");
  var lvIn = document.getElementById("lv"), lvOut = document.getElementById("lvout");
  var saved = store.get("mccs-run") || {};
  var qs = new URLSearchParams(location.search);
  if (qs.get("job") && D.jobs[qs.get("job")]) saved = { cls: D.jobs[qs.get("job")].cls, job: qs.get("job"), lv: Number(qs.get("lv")) || 1 };
  var state = { cls: saved.cls || null, job: saved.job || null, lv: Math.max(1, Math.min(100, Number(saved.lv) || 1)) };
  var MILESTONES = { 10: "Time for your 1st job!", 30: "2nd job time. Go take the test!", 70: "Level 70. You've seen it all (for now).", 100: "LEVEL 100. Absolute legend." };
  function levelUp(from, to) {
    var hit = null;
    Object.keys(MILESTONES).forEach(function (m) { m = Number(m); if (from < m && to >= m) hit = m; });
    if (!hit) return;
    var box = document.querySelector(".lvl"); if (!box) return;
    var el = document.createElement("div"); el.className = "levelup"; el.setAttribute("role", "status");
    el.innerHTML = "<b>LEVEL UP!</b><span>" + esc(MILESTONES[hit]) + "</span>";
    box.appendChild(el); setTimeout(function () { el.remove(); }, 2600);
    sfxPlay("level"); celebrate();
  }

  // Base stats at a level, read off the build's checkpoints (job.at = [[level, stat1, stat2], ...]; points go in evenly between them)
  function statsAt(job, lv) {
    var a = job.at || [];
    for (var i = 1; i < a.length; i++) {
      if (lv >= a[i - 1][0] && lv <= a[i][0]) {
        var p = a[i - 1], q = a[i], f = (lv - p[0]) / (q[0] - p[0]);
        return [Math.round(p[1] + f * (q[1] - p[1])), Math.round(p[2] + f * (q[2] - p[2]))];
      }
    }
    return null;
  }
  function ranges(text) { var m = String(text).match(/lv\s?(\d+)\s*(?:[-–]\s*(\d+))?/i); return m ? [Number(m[1]), Number(m[2] || m[1])] : null; }
  function pick(list, lv) { return (list || []).filter(function (t) { var r = ranges(t); return r && lv >= r[0] && lv <= r[1]; }); }
  // AP, STR, DEX... become tap-to-explain words in the result boxes
  function gl(s) {
    var done = {};
    return esc(s).replace(/\b(AP|SP|STR|DEX|INT|LUK|HP|MP)\b/g, function (k) {
      if (done[k] || !D.gloss || !D.gloss[k]) return k;
      done[k] = 1; return '<abbr title="' + esc(D.gloss[k]) + '">' + k + "</abbr>";
    });
  }
  function sprite(id) { return '<img src="' + D.api + "/mob/" + id + '/render/stand" alt="" referrerpolicy="no-referrer" onerror="this.remove()">'; }

  function drawChips() {
    document.querySelectorAll(".cls").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.cls === state.cls)); });
    var c = D.classes.filter(function (x) { return x.id === state.cls; })[0];
    chips.innerHTML = c ? c.jobs.map(function (id) {
      return '<button type="button" class="chipbtn" data-job="' + id + '" aria-pressed="' + (id === state.job) + '">' + esc(D.jobs[id].name) + "</button>";
    }).join("") : '<p class="muted">Pick a class first.</p>';
  }
  function render() {
    lvIn.value = state.lv; lvOut.textContent = state.lv;
    lvIn.style.setProperty("--p", ((state.lv - 1) / 99 * 100) + "%");
    store.set("mccs-run", state);
    var job = D.jobs[state.job];
    if (!job) { out.innerHTML = '<p class="muted">Pick your class and job, then slide to your level.</p>'; return; }
    var lv = state.lv, c = D.classes.filter(function (x) { return x.id === job.cls; })[0];
    var now = Date.now(), here = D.route.filter(function (r) { return lv >= r.from && lv <= r.to; });
    var spots = here.filter(function (r) { return !r.opens || now >= Date.parse(r.opens); });
    var soon = here.filter(function (r) { return r.opens && now < Date.parse(r.opens); });
    // A spot tagged for your class or job beats one that's good for everyone; spots for other classes go last
    var fits = D.fits[state.job] || [];
    var mine = function (r) { return r.best.filter(function (b) { return fits.indexOf(b) > -1; })[0]; };
    var score = function (r) { return mine(r) ? 2 : r.best.indexOf("all") > -1 ? 1 : 0; };
    spots = spots.map(function (r, i) { return [r, i]; }).sort(function (a, b) { return (score(b[0]) - score(a[0])) || (a[1] - b[1]); }).map(function (x) { return x[0]; });
    var fitTag = function (r) {
      var m = mine(r);
      if (m) return '<span class="fit">✓ Great pick for ' + esc(D.tagNames[m] || m) + "</span>";
      return score(r) ? "" : '<span class="fit meh">Better for ' + esc(r.who) + "</span>";
    };
    var next = lv < 10 ? "Hit level 10, then talk to " + c.npc + " in " + c.town + " for 1st job. No stat requirement."
      : lv < 30 ? "2nd job at level 30. " + job.adv.test
      : "You're set until 3rd job drops (planned for 2027). Cap is level 100.";
    var ap = pick(job.ap, lv);
    if (lv < 10 && c.start) ap.unshift("New character: " + c.start[0] + " STR / " + c.start[1] + " DEX / " + c.start[2] + " INT / " + c.start[3] + " LUK.");
    var sp = lv < 10 ? ["Beginner: 3 points each into Three Snails, Recovery and Nimble Feet."] : pick(lv < 30 ? job.sp1 : job.sp2, lv);
    var h = "";
    h += '<div class="box grind"><h3>🗺️ Grind here rn</h3>' + (spots.length ? spots.map(function (r) {
      var mm = r.mm ? '<img class="spot-mm" src="' + D.api + "/map/" + r.mm + '/minimap" alt="Minimap: ' + esc(r.map) + '" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' : "";
      return '<div class="spot"><div class="spr">' + r.sprites.map(sprite).join("") + '</div><div>' + fitTag(r) + '<b>' + esc(r.map) + '</b><span>' + (r.region ? esc(r.region) + " · " : "") + esc(r.monsters) +
        '</span><span>Monsters are lv ' + esc(String(r.monsterLevel).replace("-", "–")) + "</span>" + (r.alt ? "<span>Too crowded? Try " + esc(r.alt) + "</span>" : "") + mm + '<a href="/leveling/#lv-' + r.from + "-" + r.to + '">How to get there →</a></div></div>';
    }).join("") : "<p>No set spot at this level yet. Grind wherever you kill fastest.</p>") + soon.map(function (r) {
      return '<p class="soon">🔒 Opens ' + new Date(r.opens).toLocaleDateString("en-US", { month: "short", day: "numeric" }) + ': <a href="/leveling/#lv-' + r.from + "-" + r.to + '">' + esc(r.map.split(" (")[0]) + "</a> (lv " + r.from + "–" + r.to + ")</p>";
    }).join("") + "</div>";
    var st = lv > 1 ? statsAt(job, lv) : null;
    var statLine = st ? "<b>At Lv " + lv + ": about " + st[0] + " " + gl(job.atStats[0]) + " / " + st[1] + " " + gl(job.atStats[1]) + "</b> (base stats, before gear)<br>" : "";
    h += '<div class="box"><h3>💪 Your ' + gl("AP") + ' rn</h3><p>' + statLine + (ap.length ? ap.map(gl).join("<br>") : gl(job.apSummary)) + "</p></div>";
    h += '<div class="box"><h3>✨ Your ' + gl("SP") + ' rn</h3><p>' + (sp.length ? sp.map(gl).join("<br>") : "Follow the skill order on your build page.") + "</p></div>";
    h += '<div class="box"><h3>⏭️ Next up</h3><p>' + esc(next) + "</p></div>";
    h += '<a class="btn btn-primary full" href="/jobs/' + state.job + '/">Full ' + esc(job.name) + " build →</a>";
    h += '<button type="button" class="btn btn-ghost full share-run">🔗 Share my run</button>';
    if (lv < 100) h += '<a class="btn btn-ghost full" href="/leveling/?lv=' + lv + '#exp">⏱ How long until level ' + (lv + 1) + '?</a>';
    out.innerHTML = h;
  }
  document.querySelector(".classes").addEventListener("click", function (e) {
    var b = e.target.closest(".cls"); if (!b) return;
    state.cls = b.dataset.cls;
    var c = D.classes.filter(function (x) { return x.id === state.cls; })[0];
    if (!state.job || D.jobs[state.job].cls !== state.cls) state.job = c.jobs[0];
    drawChips(); render();
  });
  chips.addEventListener("click", function (e) { var b = e.target.closest("[data-job]"); if (!b) return; state.job = b.dataset.job; drawChips(); render(); });
  lvIn.addEventListener("input", function () { var was = state.lv; state.lv = Number(lvIn.value); render(); levelUp(was, state.lv); });
  out.addEventListener("click", function (e) {
    if (!e.target.closest(".share-run")) return;
    copy(location.origin + "/?job=" + state.job + "&lv=" + state.lv + "#run", "Run link copied! Send it to your party.");
  });
  document.querySelectorAll(".lv-btn").forEach(function (b) {
    b.addEventListener("click", function () { var was = state.lv; state.lv = Math.max(1, Math.min(100, state.lv + Number(b.dataset.step))); render(); levelUp(was, state.lv); });
  });
  drawChips(); render();
})();

(function () {
  "use strict";
  var $ = function (s, e) { return (e || document).querySelector(s); };
  var $$ = function (s, e) { return Array.prototype.slice.call((e || document).querySelectorAll(s)); };
  var T = null;
  function toast(m) {
    var t = $("#toast"); if (!t) return;
    t.textContent = m; t.classList.add("on"); clearTimeout(T);
    T = setTimeout(function () { t.classList.remove("on"); }, 2600);
  }
  function copyText(txt, msg) {
    var done = function () { toast(msg || "Copied"); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(txt).then(done, fallback);
    else fallback();
    function fallback() {
      var a = document.createElement("textarea"); a.value = txt; a.style.position = "fixed"; a.style.opacity = "0";
      document.body.appendChild(a); a.select(); try { document.execCommand("copy"); done(); } catch (e) { /* ignore */ } a.remove();
    }
  }

  /* ---------- theme ---------- */
  var tb = $("#theme");
  if (tb) tb.addEventListener("click", function () {
    var n = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = n;
    try { localStorage.setItem("theme", n); } catch (e) { /* ignore */ }
  });

  /* ---------- menu ---------- */
  var burger = $("#burger"), menu = $("#menu");
  if (burger) burger.addEventListener("click", function () {
    var o = menu.classList.toggle("open"); burger.setAttribute("aria-expanded", o ? "true" : "false");
  });
  $$(".has-mega > button").forEach(function (b) {
    b.addEventListener("click", function (e) {
      e.stopPropagation(); var li = b.parentElement, o = li.classList.toggle("open");
      b.setAttribute("aria-expanded", o ? "true" : "false");
    });
  });
  document.addEventListener("click", function (e) {
    $$(".has-mega.open").forEach(function (li) { if (!li.contains(e.target)) li.classList.remove("open"); });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { $$(".has-mega.open").forEach(function (li) { li.classList.remove("open"); }); closeShare(); }
  });

  /* ---------- language (Google Translate, English default) ---------- */
  var LANGS = [["en", "English"], ["id", "Bahasa Indonesia"], ["es", "Español"], ["fr", "Français"], ["de", "Deutsch"], ["pt", "Português"], ["ru", "Русский"], ["ar", "العربية"], ["hi", "हिन्दी"], ["ja", "日本語"], ["ko", "한국어"], ["zh-CN", "中文"], ["tr", "Türkçe"], ["vi", "Tiếng Việt"]];
  var TTS_LANG = { en: "en-US", id: "id-ID", es: "es-ES", fr: "fr-FR", de: "de-DE", pt: "pt-BR", ru: "ru-RU", ar: "ar-SA", hi: "hi-IN", ja: "ja-JP", ko: "ko-KR", "zh-CN": "zh-CN", tr: "tr-TR", vi: "vi-VN" };
  function curLang() {
    var m = document.cookie.match(/(?:^|;\s*)googtrans=\/[^/]+\/([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "en";
  }
  function setLang(code) {
    var host = location.hostname, past = "expires=Thu, 01 Jan 1970 00:00:00 GMT";
    document.cookie = "googtrans=;path=/;" + past;
    document.cookie = "googtrans=;path=/;domain=" + host + ";" + past;
    try { localStorage.setItem("lang", code); } catch (e) { /* ignore */ }
    if (code !== "en") {
      document.cookie = "googtrans=/en/" + code + ";path=/";
      document.cookie = "googtrans=/en/" + code + ";path=/;domain=" + host;
    }
    location.reload();
  }
  var cl = curLang();
  var sel = $("#lang");
  if (sel) {
    LANGS.forEach(function (l) { var o = document.createElement("option"); o.value = l[0]; o.textContent = l[1]; if (l[0] === cl) o.selected = true; sel.appendChild(o); });
    sel.addEventListener("change", function () { setLang(sel.value); });
  }
  if (cl !== "en") {
    if (cl === "ar") document.documentElement.dir = "rtl";
    window.gtInit = function () { new google.translate.TranslateElement({ pageLanguage: "en", autoDisplay: false }, "gt-el"); };
    var s = document.createElement("script"); s.src = "https://translate.google.com/translate_a/element.js?cb=gtInit"; s.async = true; document.head.appendChild(s);
  }

  /* ---------- audio (text-to-speech) ---------- */
  var ls = $("#tts-play");
  if (ls) {
    if (!("speechSynthesis" in window)) { $("#tts-bar").hidden = true; }
    else {
      var pause = $("#tts-pause"), stop = $("#tts-stop"), rate = $("#tts-rate"), playing = false, queue = [], idx = 0;
      var collect = function () {
        var root = $(".tts-root") || $("main"), out = [];
        $$("h1,h2,h3,p,li", root).forEach(function (el) {
          if (el.closest(".ad,pre,.bar,.aside,.consent,[data-notts]")) return;
          var t = (el.textContent || "").replace(/\s+/g, " ").trim(); if (t) out.push(t);
        });
        var chunks = [];
        out.join(" . ").split(/(?<=[.!?。！？])\s+/).forEach(function (sn) {
          while (sn.length > 220) { var c = sn.lastIndexOf(" ", 220); if (c < 80) c = 220; chunks.push(sn.slice(0, c)); sn = sn.slice(c); }
          if (sn.trim()) chunks.push(sn);
        });
        return chunks;
      };
      var voiceFor = function (lang) {
        var v = speechSynthesis.getVoices();
        return v.filter(function (x) { return x.lang === lang; })[0] || v.filter(function (x) { return x.lang.slice(0, 2) === lang.slice(0, 2); })[0] || null;
      };
      var speakNext = function () {
        if (!playing || idx >= queue.length) { reset(); return; }
        var u = new SpeechSynthesisUtterance(queue[idx++]), lang = TTS_LANG[curLang()] || "en-US";
        u.lang = lang; u.rate = parseFloat(rate.value) || 1; var v = voiceFor(lang); if (v) u.voice = v;
        u.onend = speakNext; u.onerror = function () { reset(); };
        speechSynthesis.speak(u);
      };
      var reset = function () { playing = false; speechSynthesis.cancel(); ls.disabled = false; pause.disabled = true; stop.disabled = true; pause.textContent = "Pause"; };
      ls.addEventListener("click", function () {
        speechSynthesis.cancel(); queue = collect(); idx = 0; playing = true;
        ls.disabled = true; pause.disabled = false; stop.disabled = false; speakNext();
        setTimeout(function () { if (playing && !speechSynthesis.speaking && !speechSynthesis.pending) { toast("No voice available for this language on your device"); reset(); } }, 1500);
      });
      pause.addEventListener("click", function () {
        if (speechSynthesis.paused) { speechSynthesis.resume(); pause.textContent = "Pause"; } else { speechSynthesis.pause(); pause.textContent = "Resume"; }
      });
      stop.addEventListener("click", reset);
      window.addEventListener("pagehide", function () { speechSynthesis.cancel(); });
    }
  }

  /* ---------- share ---------- */
  var modal = $("#share");
  function meta(p) { var m = $('meta[property="' + p + '"]'); return m ? m.content : ""; }
  function closeShare() { if (modal) modal.classList.remove("on"); }
  function openShare() {
    if (!modal) return;
    var url = ($('link[rel="canonical"]') || {}).href || location.href.split("#")[0];
    var title = meta("og:title") || document.title, desc = meta("og:description") || "", img = meta("og:image");
    try { var iu = new URL(img); if (iu.origin !== location.origin) img = location.origin + iu.pathname; } catch (e) { /* ignore */ }
    $("#sc-img").src = img; $("#sc-img").alt = title; $("#sc-title").textContent = title; $("#sc-desc").textContent = desc;
    $("#sc-host").textContent = location.hostname; $("#sc-url").value = url;
    var e = encodeURIComponent, text = title + " – " + desc;
    var L = {
      wa: "https://wa.me/?text=" + e(title + " " + url), tg: "https://t.me/share/url?url=" + e(url) + "&text=" + e(title),
      x: "https://twitter.com/intent/tweet?url=" + e(url) + "&text=" + e(title), fb: "https://www.facebook.com/sharer/sharer.php?u=" + e(url),
      li: "https://www.linkedin.com/sharing/share-offsite/?url=" + e(url), rd: "https://www.reddit.com/submit?url=" + e(url) + "&title=" + e(title),
      em: "mailto:?subject=" + e(title) + "&body=" + e(text + "\n" + url)
    };
    Object.keys(L).forEach(function (k) { var a = $('[data-s="' + k + '"]', modal); if (a) a.href = L[k]; });
    var nb = $("#sc-native"); nb.hidden = !navigator.share;
    nb.onclick = function () { navigator.share({ title: title, text: desc, url: url }).catch(function () { }); };
    modal.classList.add("on"); $("#sc-close").focus();
  }
  $$("[data-share]").forEach(function (b) { b.addEventListener("click", openShare); });
  if (modal) {
    modal.addEventListener("click", function (e) { if (e.target === modal) closeShare(); });
    $("#sc-close").addEventListener("click", closeShare);
    $("#sc-copy").addEventListener("click", function () { copyText($("#sc-url").value, "Link copied"); });
  }
  $$("[data-copylink]").forEach(function (b) {
    b.addEventListener("click", function () { copyText(($('link[rel="canonical"]') || {}).href || location.href, "Link copied"); });
  });

  /* ---------- copy protection with source attribution ---------- */
  var LIMIT = 350;
  document.addEventListener("copy", function (e) {
    var s = window.getSelection(); if (!s || s.isCollapsed || !e.clipboardData) return;
    var n = s.anchorNode, el = n && (n.nodeType === 1 ? n : n.parentElement);
    if (!el || el.closest("pre,input,textarea,[data-allowcopy]") || !el.closest("main")) return;
    var t = s.toString(), cut = t.length > LIMIT;
    if (cut) t = t.slice(0, LIMIT).replace(/\s+\S*$/, "") + "…";
    e.clipboardData.setData("text/plain", t + "\n\nSource: " + document.title + " – " + location.href.split("#")[0] + " (© Enjhine)");
    e.preventDefault();
    toast(cut ? "Copied an excerpt with source. Full copying is disabled." : "Copied with source link");
  });
  document.addEventListener("contextmenu", function (e) { if (e.target.tagName === "IMG") e.preventDefault(); });
  document.addEventListener("dragstart", function (e) { if (e.target.tagName === "IMG") e.preventDefault(); });

  /* ---------- code blocks: exact copy button ---------- */
  $$(".prose pre").forEach(function (pre) {
    var w = document.createElement("div"); w.className = "codewrap"; pre.parentNode.insertBefore(w, pre); w.appendChild(pre);
    var b = document.createElement("button"); b.type = "button"; b.className = "copybtn"; b.textContent = "Copy"; b.setAttribute("aria-label", "Copy code");
    b.addEventListener("click", function () { copyText(pre.innerText.replace(/\n$/, ""), "Code copied"); });
    w.appendChild(b);
  });

  /* ---------- search ---------- */
  var res = $("#results");
  if (res) {
    var q = new URLSearchParams(location.search).get("q") || "", qi = $("#q"); if (qi) qi.value = q;
    fetch("/assets/js/search-index.json").then(function (r) { return r.json(); }).then(function (ix) {
      var terms = q.toLowerCase().split(/\s+/).filter(Boolean), out = [];
      ix.forEach(function (it) {
        var hay = (it.t + " " + it.d + " " + it.k).toLowerCase(), sc = 0;
        terms.forEach(function (w) { if (it.t.toLowerCase().indexOf(w) > -1) sc += 5; if (hay.indexOf(w) > -1) sc += 1; else sc -= 100; });
        if (!terms.length || sc > 0) out.push([sc, it]);
      });
      out.sort(function (a, b) { return b[0] - a[0]; });
      $("#rcount").textContent = out.length + " result" + (out.length === 1 ? "" : "s") + (q ? ' for "' + q + '"' : "");
      res.innerHTML = out.slice(0, 60).map(function (x) {
        var i = x[1], ext = /^https?:/.test(i.u);
        return '<li><a href="' + i.u + '"' + (ext ? ' target="_blank" rel="noopener noreferrer"' : "") + "><span>" + i.t.replace(/</g, "&lt;") + "</span><small>" + i.y + "</small></a></li>";
      }).join("") || "<li class=\"muted\">No matches. Try a broader term such as docker, linux or git.</li>";
    }).catch(function () { $("#rcount").textContent = "Search is unavailable right now."; });
  }

  /* ---------- hero terminal ---------- */
  var term = $("#term-body");
  if (term) {
    var script = [
      ["c", "ssh student@lab-node-01"], ["o", "Welcome to Ubuntu 22.04 LTS"],
      ["c", "docker run -d --name web -p 8080:80 nginx"], ["o", "7c1e9f...a41d  <span class=\"ok\">started</span>"],
      ["c", "curl -I localhost:8080"], ["o", "HTTP/1.1 <span class=\"ok\">200 OK</span>"],
      ["c", "kubectl get pods"], ["o", "NAME        READY   STATUS    RESTARTS\nweb-6d4c…   1/1     <span class=\"ok\">Running</span>   0"],
      ["c", "nmap -sV scanme.nmap.org"], ["o", "22/tcp open  ssh\n80/tcp open  http"]
    ];
    var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var html = "", si = 0, ci = 0;
    var render = function (caret) { term.innerHTML = html + (caret ? '<span class="caret"></span>' : ""); };
    var step = function () {
      if (si >= script.length) { setTimeout(function () { html = ""; si = 0; ci = 0; step(); }, 3500); return; }
      var ln = script[si];
      if (ln[0] === "o") { html += ln[1] + "\n"; si++; render(true); setTimeout(step, 450); return; }
      if (ci === 0) html += '<span class="p">$</span> ';
      if (ci < ln[1].length) { html += ln[1][ci++].replace("<", "&lt;"); render(true); setTimeout(step, 28 + Math.random() * 40); }
      else { html += "\n"; ci = 0; si++; render(true); setTimeout(step, 350); }
    };
    if (still) { html = script.map(function (l) { return l[0] === "c" ? '<span class="p">$</span> ' + l[1] : l[1]; }).join("\n"); render(false); } else step();
  }

  /* ---------- consent + ads ---------- */
  var cb = $("#consent");
  var stored = null; try { stored = localStorage.getItem("consent"); } catch (e) { /* ignore */ }
  function gt() { window.dataLayer = window.dataLayer || []; window.dataLayer.push(arguments); }
  if (stored === "granted") gt("consent", "update", { ad_storage: "granted", ad_user_data: "granted", ad_personalization: "granted", analytics_storage: "granted" });
  else if (!stored && cb) cb.classList.add("on");
  $$("[data-consent]").forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-consent");
      try { localStorage.setItem("consent", v); } catch (e) { /* ignore */ }
      if (v === "granted") gt("consent", "update", { ad_storage: "granted", ad_user_data: "granted", ad_personalization: "granted", analytics_storage: "granted" });
      cb.classList.remove("on");
    });
  });
  $$(".ad ins.adsbygoogle").forEach(function (ins) {
    var id = ins.getAttribute("data-ad-slot"); if (!id || id === "AD_SLOT_ID") return;
    ins.parentElement.classList.add("filled");
    try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) { /* ignore */ }
  });
})();

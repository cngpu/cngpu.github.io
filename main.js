(function () {
  "use strict";

  var DATA_REPO = "https://github.com/cngpu/cngpu-data";
  var CLAIM_URL = DATA_REPO + "/issues/new/choose";
  var SUBMIT_URL = DATA_REPO + "/blob/main/README.md";
  var STATUS_TEXT = { ready: "已点亮", wip: "适配中", dark: "待点亮" };
  var order = { ready: 0, wip: 1, dark: 2 };

  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  };
  var safeUrl = function (u) { return /^https:\/\//.test(u || "") ? u : "#"; };
  var rand = function (seed) { var x = Math.sin(seed * 9301 + 49297) * 233280; return x - Math.floor(x); };

  // 卡的亮灭完全由已审核合入的 projects 决定
  var cardStatus = function (c) {
    var ps = c.projects || [];
    if (ps.some(function (p) { return p.status === "verified"; })) return "ready";
    if (ps.some(function (p) { return p.status === "wip"; })) return "wip";
    return "dark";
  };

  Promise.all([
    fetch("data/cards.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }),
    fetch("data/ecosystem_links.json").then(function (r) { return r.ok ? r.json() : { links: [] }; }).catch(function () { return { links: [] }; })
  ])
    .then(function (pair) { init(pair[0].cards || [], (pair[1] && pair[1].links) || []); })
    .catch(function (e) {
      var field = document.getElementById("field");
      if (!field.children.length) {
        field.innerHTML =
          '<p class="empty">星图数据加载失败（' + esc(e.message) + '），请刷新重试。</p>';
      }
    });

  function init(cards, ecoLinks) {
    cards.forEach(function (c) { c._status = cardStatus(c); });
    var byId = {};
    cards.forEach(function (c) { byId[c.id] = c; });

    // ---------- stats ----------
    // 同一个仓库可能挂在多张卡上，按仓库去重计数
    var vendors = {}, repos = {};
    cards.forEach(function (c) {
      vendors[c.vendor] = 1;
      (c.projects || []).forEach(function (p) { if (p.status === "verified") repos[String(p.repo).replace(/\/$/, "").toLowerCase()] = 1; });
    });
    var nProjects = Object.keys(repos).length;
    var count = function (s) { return cards.filter(function (c) { return c._status === s; }).length; };
    document.getElementById("stats").innerHTML =
      '<div class="s-ready"><b>' + count("ready") + "</b><span>张已点亮</span></div>" +
      "<div><b>" + nProjects + "</b><span>个已审核项目</span></div>" +
      "<div><b>" + count("dark") + "</b><span>张等待点亮</span></div>" +
      "<div><b>" + Object.keys(vendors).length + "</b><span>家国产厂商</span></div>";

    // ---------- 首屏星盘：每张卡一颗星，已点亮的均匀散开 ----------
    var starG = document.getElementById("em-stars");
    if (starG) {
      var NS = "http://www.w3.org/2000/svg";
      var lit = cards.filter(function (c) { return c._status === "ready"; });
      var rest = cards.filter(function (c) { return c._status !== "ready"; });
      var n = cards.length, slots = new Array(n);
      lit.forEach(function (c, k) { slots[Math.floor(k * n / lit.length)] = c; });
      for (var si = 0, ri = 0; si < n; si++) if (!slots[si]) slots[si] = rest[ri++];
      slots.forEach(function (c, i) {
        var a = (i / n) * Math.PI * 2 - Math.PI / 2;
        var x = 280 + 236 * Math.cos(a), y = 280 + 236 * Math.sin(a), el;
        if (c._status === "ready") {
          el = document.createElementNS(NS, "image");
          el.setAttribute("href", "/brand/spark.svg");
          el.setAttribute("x", (x - 17).toFixed(1)); el.setAttribute("y", (y - 17).toFixed(1));
          el.setAttribute("width", "34"); el.setAttribute("height", "34");
        } else {
          el = document.createElementNS(NS, "circle");
          el.setAttribute("cx", x.toFixed(1)); el.setAttribute("cy", y.toFixed(1));
          el.setAttribute("r", c._status === "wip" ? "3.4" : "2.6");
          el.setAttribute("fill", c._status === "wip" ? "#F6C75A" : "#665D53");
        }
        el.setAttribute("class", "em-star");
        el.style.setProperty("--d", (420 + i * 28) + "ms");
        starG.appendChild(el);
      });
    }

    // ---------- bubbles: 已点亮的居中，其余交错两侧 ----------
    var sorted = cards.slice().sort(function (a, b) { return order[a._status] - order[b._status]; });
    var arranged = [];
    sorted.forEach(function (c, i) { if (i % 2 === 0) arranged.push(c); else arranged.unshift(c); });

    var field = document.getElementById("field");
    var tip = document.getElementById("tooltip");
    field.innerHTML = "";

    arranged.forEach(function (c, i) {
      var st = c._status;
      var nVerified = (c.projects || []).filter(function (p) { return p.status === "verified"; }).length;
      var el = document.createElement("a");
      el.href = "/cards/" + encodeURIComponent(c.id) + "/";
      el.className = "bubble " + st;
      el.setAttribute("aria-label", c.vendor + " " + c.model + "：" + STATUS_TEXT[st] + "，查看详情");
      var r = rand(i + 1);
      if (st !== "ready") el.style.setProperty("--size", Math.round(112 + r * 46) + "px");
      el.dataset.status = st;
      el.dataset.search = [c.vendor, c.vendorEn, c.model, c.arch, STATUS_TEXT[st]]
        .concat((c.projects || []).map(function (p) {
          return [p.name, p.summary, (p.scope || []).join(" "), (p.frameworks || []).join(" "), (p.maintainers || []).join(" ")].join(" ");
        })).concat((c.upstream || []).map(function (u) {
          return [u.name, u.summary, (u.scope || []).join(" ")].join(" ");
        })).join(" ").toLowerCase();

      el.innerHTML =
        '<i class="spark" aria-hidden="true"></i>' +
        '<span class="v">' + esc(c.vendor) + "</span>" +
        '<span class="m">' + esc(c.model) + "</span>" +
        '<span class="tag">' + STATUS_TEXT[st] + (nVerified > 1 ? " · " + nVerified + " 个项目" : "") + "</span>" +
        (st === "ready" ? '<span class="go">点击查看 infra →</span>' : "");

      var tipHtml =
        "<b>" + esc(c.vendor) + " " + esc(c.model) + "</b><br>" +
        '<span class="t-dim">' + esc(c.vendorEn) + " · " + esc(c.arch) + "</span><br>" +
        '<span class="t-status">' +
        (st === "ready" ? "● 已点亮 · " + nVerified + " 个已审核项目，点击查看"
          : st === "wip" ? "◐ 适配中，点击查看"
          : "○ 还没人点亮，点击了解如何认领") + "</span>";

      el.addEventListener("mousemove", function (e) {
        tip.innerHTML = tipHtml; tip.hidden = false;
        var w = tip.offsetWidth, h = tip.offsetHeight;
        tip.style.left = Math.min(window.innerWidth - w - 12, e.clientX + 16) + "px";
        tip.style.top = Math.max(12, e.clientY - h - 14) + "px";
      });
      el.addEventListener("mouseleave", function () { tip.hidden = true; });
      el.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
        e.preventDefault();
        tip.hidden = true;
        location.hash = c.id;
      });
      field.appendChild(el);
    });

    // ---------- 详情面板 ----------
    var modal = document.getElementById("modal");
    var body = document.getElementById("modal-body");
    var lastFocus = null;

    var projectHtml = function (p) {
      var maint = (p.maintainers || []).map(function (m) {
        return '<a class="maint" href="https://github.com/' + encodeURIComponent(m) + '" target="_blank" rel="noopener">' +
          '<img src="https://github.com/' + encodeURIComponent(m) + '.png?size=48" alt="" width="22" height="22" loading="lazy" />@' + esc(m) + "</a>";
      }).join("");
      var badge = p.status === "verified"
        ? '<span class="badge ok">✓ 已审核' + (p.verifiedAt ? " · " + esc(p.verifiedAt) : "") + "</span>"
        : '<span class="badge wip">适配中</span>';
      return '<article class="proj">' +
        '<div class="proj-head"><h4>' + esc(p.name) + "</h4>" + badge + "</div>" +
        '<p class="proj-sum">' + esc(p.summary) + "</p>" +
        ((p.scope || []).length ? '<div class="tags"><span class="tl">负责</span>' + p.scope.map(function (s) { return '<span class="t scope">' + esc(s) + "</span>"; }).join("") + "</div>" : "") +
        ((p.frameworks || []).length ? '<div class="tags"><span class="tl">框架</span>' + p.frameworks.map(function (s) { return '<span class="t">' + esc(s) + "</span>"; }).join("") + "</div>" : "") +
        ((p.highlights || []).length ? '<ul class="hl-list">' + p.highlights.map(function (h) { return "<li>" + esc(h) + "</li>"; }).join("") + "</ul>" : "") +
        '<div class="proj-foot"><div class="maints">' + maint + '</div><div class="plinks">' +
        (p.links || []).map(function (l) { return '<a class="btn ghost sm" href="' + esc(safeUrl(l.url)) + '" target="_blank" rel="noopener">' + esc(l.label) + " ↗</a>"; }).join("") +
        '<a class="btn primary sm" href="' + esc(safeUrl(p.repo)) + '" target="_blank" rel="noopener">打开仓库 ↗</a>' +
        "</div></div></article>";
    };

    // 厂商官方 / 上游项目：只作参考，不参与点亮
    var upstreamHtml = function (ups) {
      if (!ups.length) return "";
      return '<div class="ups"><h5>官方 / 上游项目 <span class="ups-note">厂商维护 · 仅作参考，不参与点亮</span></h5><div class="ups-grid">' +
        ups.map(function (u) {
          var owner = (String(u.repo).match(/^https:\/\/[^/]+\/([^/]+)/) || [])[1] || "";
          return '<a class="up" href="' + esc(safeUrl(u.repo)) + '" target="_blank" rel="noopener">' +
            '<span class="up-top"><span class="up-name">' + esc(u.name) + '</span><span class="up-owner">' + esc(owner) + " ↗</span></span>" +
            '<span class="up-sum">' + esc(u.summary) + "</span>" +
            ((u.scope || []).length ? '<span class="up-tags">' + u.scope.map(function (t) { return '<span class="t">' + esc(t) + "</span>"; }).join("") + "</span>" : "") +
            "</a>";
        }).join("") + "</div></div>";
    };

    // 垂直生态图谱：按厂商关联的独立开源社区站点
    var ecoHtml = function (c) {
      var matched = (ecoLinks || []).filter(function (item) {
        var vs = item.vendors || [];
        var ids = item.cardIds || [];
        return vs.indexOf(c.vendor) !== -1 || ids.indexOf(c.id) !== -1;
      });
      if (!matched.length) return "";
      return '<div class="eco"><h5>垂直生态图谱 <span class="ups-note">独立开源社区 · 更细粒度模型配方与上游动态</span></h5><div class="eco-list">' +
        matched.map(function (item) {
          var extras = (item.links || []).map(function (l) {
            return '<a class="btn ghost sm" href="' + esc(safeUrl(l.url)) + '" target="_blank" rel="noopener">' + esc(l.label) + " ↗</a>";
          }).join("");
          return '<div class="eco-card">' +
            '<div class="eco-top"><span class="eco-name">' + esc(item.name) + '</span>' +
            (item.badge ? '<span class="eco-badge">' + esc(item.badge) + "</span>" : "") + "</div>" +
            '<p class="eco-sum">' + esc(item.summary) + "</p>" +
            '<div class="eco-actions">' +
            '<a class="btn primary sm" href="' + esc(safeUrl(item.url)) + '" target="_blank" rel="noopener">' + esc(item.ctaLabel || "打开站点") + " ↗</a>" +
            extras +
            (item.repo ? '<a class="btn ghost sm" href="' + esc(safeUrl(item.repo)) + '" target="_blank" rel="noopener">GitHub ↗</a>' : "") +
            "</div></div>";
        }).join("") + "</div></div>";
    };

    var open = function (c) {
      var st = c._status;
      var ps = (c.projects || []).slice().sort(function (a, b) { return (a.status === "verified" ? 0 : 1) - (b.status === "verified" ? 0 : 1); });
      body.innerHTML =
        '<div class="m-head ' + st + '">' +
        '<p class="eyebrow">' + esc(c.vendorEn) + " · " + esc(c.arch) + "</p>" +
        '<h3 id="modal-title">' + esc(c.vendor) + " " + esc(c.model) + ' <span class="m-st ' + st + '">' + STATUS_TEXT[st] + "</span></h3>" +
        "</div>" +
        (ps.length
          ? '<p class="m-sub">社区 infra 项目（' + ps.length + "）。每个项目解决的问题不同，可以组合着用。</p>" + ps.map(projectHtml).join("")
          : '<div class="m-empty"><p>○ 这张卡还没有被点亮。</p><p>手上有这张卡？认领它，做出第一个开源、在真卡上跑通的 infra 项目，审核通过后它就会在星图上亮起来。</p></div>') +
        upstreamHtml(c.upstream || []) +
        ecoHtml(c) +
        '<div class="m-foot">' +
        '<a class="btn ghost sm" href="/cards/' + encodeURIComponent(c.id) + '/">独立详情页 →</a>' +
        '<a class="btn ghost sm" href="' + SUBMIT_URL + '" target="_blank" rel="noopener">为这张卡提交 infra 项目 ↗</a>' +
        (ps.length ? "" : '<a class="btn primary sm" href="' + CLAIM_URL + '" target="_blank" rel="noopener">认领这张卡 ↗</a>') +
        "</div>";
      lastFocus = document.activeElement;
      modal.hidden = false;
      document.body.classList.add("no-scroll");
      requestAnimationFrame(function () { modal.classList.add("show"); modal.querySelector(".m-close").focus(); });
      document.title = c.vendor + " " + c.model + " 开源 Infra | CNGPU Infra";
    };
    var close = function () {
      modal.classList.remove("show");
      document.body.classList.remove("no-scroll");
      setTimeout(function () { modal.hidden = true; }, 200);
      document.title = "国产卡开源 Infra 社区 | CNGPU Infra — 国产 GPU 适配、算子与推理加速";
      if (lastFocus) lastFocus.focus();
    };
    var route = function () {
      var id = decodeURIComponent(location.hash.slice(1));
      if (byId[id]) open(byId[id]); else if (!modal.hidden) close();
    };
    var clearHash = function () {
      history.pushState("", document.title, location.pathname + location.search);
      close();
    };
    modal.addEventListener("click", function (e) { if (e.target === modal || e.target.closest(".m-close")) clearHash(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !modal.hidden) clearHash(); });
    window.addEventListener("hashchange", route);
    route();

    var bubbles = Array.prototype.slice.call(field.children);

    // ---------- 星图：刚体碰撞（动量交换）+ 星尘粒子 ----------
    // 每张卡是一个刚体圆（质量 ∝ 面积），卡与卡之间做冲量法碰撞（恢复系数 0.86），
    // 一根「临界阻尼」的锚点弹簧把它拉回星图位置，全部静止后休眠。
    // 指针速度做平滑跟踪：慢 → 指针是吸引子；快 → 沿划动方向给扫到的卡施加冲量，引发连锁碰撞。
    // 宽屏用有机排布并开启物理；手机保持 CSS 普通排布。「减弱动效」时什么都不动。
    var starfield = (function () {
      var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
      var finePointer = window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches;
      var GAP = 34, OVER = 0.12;
      var E = 0.86, E_WALL = 0.55, CONTACT = 6;          // 恢复系数；卡片之间允许贴近到 6px
      var K_HOME = 5, STEP = 1 / 120, VMAX = 1400;         // 锚点弹簧（1/s²）；固定步长；速度上限（px/s）
      var nodes = bubbles.map(function (el, i) {
        var r = el.offsetWidth / 2;
        return { el: el, r: r, m: r * r, ready: el.dataset.status === "ready", x: 0, y: 0, hx: 0, hy: 0, vx: 0, vy: 0, seed: i + 1, next: 0, kick: 0 };
      });
      var W = 0, H = 0, laid = false, awake = false;

      function top(n) { return n.r * (1 + OVER * 2); }
      function pack() {
        W = field.clientWidth;
        var area = 0;
        nodes.forEach(function (n) { area += Math.PI * Math.pow(n.r + GAP / 2, 2); });
        H = Math.max(480, Math.min(1100, area / (W * 0.56)));
        var cx = W / 2, cy = H / 2, ri = 0, oi = 0;
        var nr = nodes.filter(function (n) { return n.ready; }).length, no = nodes.length - nr;
        nodes.forEach(function (n) {
          var a, rad;
          if (n.ready) { a = (ri++ / Math.max(1, nr)) * Math.PI * 2 + 0.4; rad = 0.18; }
          else { a = (oi++ / Math.max(1, no)) * Math.PI * 2 + rand(n.seed) * 0.4; rad = 0.44; }
          n.x = cx + Math.cos(a) * W * rad * 0.9; n.y = cy + Math.sin(a) * H * rad;
        });
        for (var it = 0; it < 420; it++) {
          nodes.forEach(function (n) {
            var k = n.ready ? 0.014 : 0.005;
            n.x += (cx - n.x) * k * 0.35; n.y += (cy - n.y) * k * 1.7;
          });
          for (var i = 0; i < nodes.length; i++) for (var j = i + 1; j < nodes.length; j++) {
            var a = nodes[i], b = nodes[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.sqrt(dx * dx + dy * dy) || 0.01;
            var min = a.r + b.r + GAP;
            if (d < min) {
              var push = (min - d) / 2, nx = dx / d, ny = dy / d;
              a.x -= nx * push; a.y -= ny * push; b.x += nx * push; b.y += ny * push;
            }
          }
          nodes.forEach(function (n) {
            n.x = Math.max(n.r + 4, Math.min(W - n.r - 4, n.x));
            n.y = Math.max(top(n) + 4, Math.min(H - n.r - 4, n.y));
          });
        }
        var minY = Infinity, maxY = -Infinity;
        nodes.forEach(function (n) { minY = Math.min(minY, n.y - top(n)); maxY = Math.max(maxY, n.y + n.r); });
        var shift = 16 - minY;
        H = Math.ceil(maxY - minY + 32);
        nodes.forEach(function (n) { n.y += shift; n.hx = n.x; n.hy = n.y; n.vx = n.vy = 0; });
        field.style.height = H + "px";
        draw();
      }
      function draw() {
        nodes.forEach(function (n) {
          n.el.style.transform = "translate3d(" + (n.x - n.r).toFixed(1) + "px," + (n.y - n.r).toFixed(1) + "px,0)";
        });
      }
      function layout() {
        if (field.clientWidth >= 720) {
          field.classList.add("physics"); pack(); laid = true;
        } else {
          field.classList.remove("physics"); field.style.height = "";
          nodes.forEach(function (n) { n.el.style.transform = ""; });
          laid = false; awake = false; W = field.clientWidth; H = field.clientHeight;
          var fb = field.getBoundingClientRect();
          nodes.forEach(function (n) {
            var b = n.el.getBoundingClientRect();
            n.r = b.width / 2; n.x = b.left - fb.left + n.r; n.y = b.top - fb.top + n.r;
          });
        }
        sizeCanvas();
      }

      // ---- 指针：位置 + 平滑后的速度（px/ms） ----
      var ptr = null, pvx = 0, pvy = 0, lastT = 0, lastX = 0, lastY = 0;
      function smooth(e0, e1, x) { var t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); }

      // ---- 物理一步（固定步长） ----
      function stepPhysics(dt) {
        var speed = Math.sqrt(pvx * pvx + pvy * pvy);
        var attract = ptr ? 1 - smooth(0.25, 0.8, speed) : 0;
        for (var i = 0; i < nodes.length; i++) {
          var n = nodes[i];
          var ax = (n.hx - n.x) * K_HOME, ay = (n.hy - n.y) * K_HOME;
          if (attract > 0) {
            var dx = ptr.x - n.x, dy = ptr.y - n.y, d = Math.sqrt(dx * dx + dy * dy), R = 300;
            if (d < R && d > 1) { var f = 1600 * (1 - d / R) * attract; ax += dx / d * f; ay += dy / d * f; }
          }
          n.vx += ax * dt; n.vy += ay * dt;
          var v = Math.sqrt(n.vx * n.vx + n.vy * n.vy);
          var c = 0.8 + 7 * (1 - Math.min(1, v / 160));      // 快时几乎不衰减（动量传得开），慢时重阻尼（回位不晃）
          var keep = Math.exp(-c * dt);
          n.vx *= keep; n.vy *= keep;
          if (v > VMAX) { n.vx *= VMAX / v; n.vy *= VMAX / v; }
          n.x += n.vx * dt; n.y += n.vy * dt;
        }
        for (var pass = 0; pass < 3; pass++) {
          for (var a = 0; a < nodes.length; a++) {
            var A = nodes[a];
            for (var b = a + 1; b < nodes.length; b++) {
              var B = nodes[b];
              var dx2 = B.x - A.x, dy2 = B.y - A.y, d2 = Math.sqrt(dx2 * dx2 + dy2 * dy2) || 0.01;
              var min = A.r + B.r + CONTACT;
              if (d2 >= min) continue;
              var nx = dx2 / d2, ny = dy2 / d2, ia = 1 / A.m, ib = 1 / B.m;
              var vn = (B.vx - A.vx) * nx + (B.vy - A.vy) * ny;
              if (vn < 0) {
                var j = -(1 + E) * vn / (ia + ib);
                A.vx -= j * ia * nx; A.vy -= j * ia * ny;
                B.vx += j * ib * nx; B.vy += j * ib * ny;
                if (pass === 0 && -vn > 260) contactSparks(A.x + nx * A.r, A.y + ny * A.r, -vn);
              }
              var pen = min - d2, corr = Math.max(pen - 0.5, 0) / (ia + ib) * 0.8;
              A.x -= corr * ia * nx; A.y -= corr * ia * ny;
              B.x += corr * ib * nx; B.y += corr * ib * ny;
            }
          }
        }
        var energy = 0;
        for (var w = 0; w < nodes.length; w++) {
          var N = nodes[w], lo = N.r + 2, hi = W - N.r - 2, t = top(N) + 2, bt = H - N.r - 2;
          if (N.x < lo) { N.x = lo; N.vx = Math.abs(N.vx) * E_WALL; }
          if (N.x > hi) { N.x = hi; N.vx = -Math.abs(N.vx) * E_WALL; }
          if (N.y < t) { N.y = t; N.vy = Math.abs(N.vy) * E_WALL; }
          if (N.y > bt) { N.y = bt; N.vy = -Math.abs(N.vy) * E_WALL; }
          energy += Math.abs(N.vx) + Math.abs(N.vy) + Math.abs(N.hx - N.x) + Math.abs(N.hy - N.y);
        }
        return energy;
      }
      // 快速划过：沿指针这一段路径扫到的卡，按指针速度获得冲量（每张卡 120ms 内只踢一次）
      function sweep(x0, y0, x1, y1, now) {
        var speed = Math.sqrt(pvx * pvx + pvy * pvy), kickW = smooth(0.6, 1.4, speed);
        if (kickW <= 0) return;
        var sx = x1 - x0, sy = y1 - y0, L2 = sx * sx + sy * sy || 1;
        nodes.forEach(function (n) {
          if (now - n.kick < 120) return;
          var t = Math.max(0, Math.min(1, ((n.x - x0) * sx + (n.y - y0) * sy) / L2));
          var qx = x0 + sx * t, qy = y0 + sy * t, dx = n.x - qx, dy = n.y - qy, d = Math.sqrt(dx * dx + dy * dy) || 0.01;
          if (d > n.r + 24) return;
          n.kick = now;
          var push = 1000 * kickW;                         // px/ms → px/s
          n.vx += pvx * push * 0.9 + dx / d * 160 * kickW;
          n.vy += pvy * push * 0.9 + dy / d * 160 * kickW;
          wake();
        });
      }

      // ---- 星尘粒子 ----
      var cvs = document.createElement("canvas"), ctx = cvs.getContext && cvs.getContext("2d");
      cvs.className = "field-fx"; cvs.setAttribute("aria-hidden", "true");
      field.insertBefore(cvs, field.firstChild);
      var dpr = 1, dust = [], sparks = [], running = false, visible = true, last = 0, acc = 0;
      var sprite = document.createElement("canvas");
      (function () {
        sprite.width = sprite.height = 32;
        var g = sprite.getContext("2d"), grd = g.createRadialGradient(16, 16, 0, 16, 16, 16);
        grd.addColorStop(0, "rgba(255,246,220,1)"); grd.addColorStop(0.25, "rgba(246,199,90,0.85)");
        grd.addColorStop(1, "rgba(246,199,90,0)");
        g.fillStyle = grd; g.fillRect(0, 0, 32, 32);
      })();
      function sizeCanvas() {
        dpr = Math.min(2, window.devicePixelRatio || 1);
        var w = field.clientWidth, h = field.clientHeight;
        cvs.width = Math.round(w * dpr); cvs.height = Math.round(h * dpr);
        cvs.style.width = w + "px"; cvs.style.height = h + "px";
        var want = Math.round(Math.max(50, Math.min(180, w * h / 7000)));
        while (dust.length < want) dust.push(newDust(Math.random() * w, Math.random() * h));
        dust.length = want;
      }
      function newDust(x, y) {
        return { x: x, y: y, vx: (Math.random() - 0.5) * 0.12, vy: -0.05 - Math.random() * 0.12,
          s: 2 + Math.random() * 5, a: 0.15 + Math.random() * 0.45, ph: Math.random() * 6.28 };
      }
      function spark(x, y, vx, vy, life, s) { if (sparks.length < 400) sparks.push({ x: x, y: y, vx: vx, vy: vy, t: 0, life: life, s: s }); }
      function sparkPoint(n) { return { x: n.x, y: n.y - n.r * 0.95 }; }
      function burst(n) {
        var p = sparkPoint(n);
        for (var i = 0; i < 18; i++) {
          var a = Math.random() * Math.PI * 2, v = 0.8 + Math.random() * 2.2;
          spark(p.x, p.y, Math.cos(a) * v, Math.sin(a) * v - 0.6, 700 + Math.random() * 500, 5 + Math.random() * 5);
        }
      }
      function contactSparks(x, y, rel) {
        var cnt = Math.min(8, 2 + Math.round(rel / 180));
        for (var i = 0; i < cnt; i++) {
          var a = Math.random() * Math.PI * 2, v = 0.6 + Math.random() * 1.8;
          spark(x, y, Math.cos(a) * v, Math.sin(a) * v, 400 + Math.random() * 400, 3 + Math.random() * 4);
        }
      }

      function wake() { if (laid && !reduce) awake = true; start(); }
      function frame(now) {
        if (!running) return;
        var dtMs = Math.min(48, now - (last || now)); last = now;
        var k = dtMs / 16.7, w = field.clientWidth, h = field.clientHeight;
        if (awake) {
          acc += dtMs / 1000;
          var energy = 0, steps = 0;
          while (acc >= STEP && steps < 8) { energy = stepPhysics(STEP); acc -= STEP; steps++; }
          if (steps === 8) acc = 0;
          draw();
          if (!ptr && energy < nodes.length * 0.6) {
            nodes.forEach(function (n) { n.x = n.hx; n.y = n.hy; n.vx = n.vy = 0; });
            draw(); awake = false; acc = 0;
          }
        }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, w, h);
        ctx.globalCompositeOperation = "lighter";
        dust.forEach(function (d) {
          if (ptr) {
            var dx = d.x - ptr.x, dy = d.y - ptr.y, dist = Math.sqrt(dx * dx + dy * dy);
            if (dist < 110 && dist > 0.1) { var f = (1 - dist / 110) * 0.5; d.vx += dx / dist * f; d.vy += dy / dist * f; }
          }
          d.vx = d.vx * 0.96 + (Math.random() - 0.5) * 0.02; d.vy = d.vy * 0.96 - 0.004;
          d.x += d.vx * k; d.y += d.vy * k; d.ph += 0.02 * k;
          if (d.y < -10) { d.y = h + 10; d.x = Math.random() * w; }
          if (d.x < -10) d.x = w + 10; if (d.x > w + 10) d.x = -10; if (d.y > h + 10) d.y = -10;
          ctx.globalAlpha = d.a * (0.75 + 0.25 * Math.sin(d.ph));
          ctx.drawImage(sprite, d.x - d.s / 2, d.y - d.s / 2, d.s, d.s);
        });
        nodes.forEach(function (n) {
          if (!n.ready || n.el.classList.contains("hide")) return;
          if (now > n.next) {
            var p = sparkPoint(n);
            spark(p.x + (Math.random() - 0.5) * 8, p.y, (Math.random() - 0.5) * 0.25, -0.35 - Math.random() * 0.45, 1800 + Math.random() * 1200, 4 + Math.random() * 4);
            n.next = now + 450 + Math.random() * 1000;
          }
        });
        for (var i = sparks.length - 1; i >= 0; i--) {
          var s = sparks[i];
          s.t += dtMs;
          if (s.t > s.life) { sparks.splice(i, 1); continue; }
          s.vx *= Math.pow(0.97, k); s.vy = s.vy * Math.pow(0.97, k) - 0.004 * k;
          s.x += s.vx * k; s.y += s.vy * k;
          var life = 1 - s.t / s.life;
          ctx.globalAlpha = Math.min(1, life * 1.6) * 0.9;
          var sz = s.s * (0.5 + life * 0.5);
          ctx.drawImage(sprite, s.x - sz / 2, s.y - sz / 2, sz, sz);
        }
        ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over";
        requestAnimationFrame(frame);
      }
      function start() { if (!running && visible && !document.hidden && ctx && !reduce) { running = true; last = 0; requestAnimationFrame(frame); } }
      function stop() { running = false; }

      var lastTrail = 0;
      field.addEventListener("pointermove", function (e) {
        if (e.pointerType !== "mouse" || !finePointer) return;
        var b = field.getBoundingClientRect(), now = performance.now();
        var x = e.clientX - b.left, y = e.clientY - b.top;
        if (ptr && now > lastT) {
          var dtp = Math.max(4, now - lastT);
          pvx = pvx * 0.6 + ((x - lastX) / dtp) * 0.4;
          pvy = pvy * 0.6 + ((y - lastY) / dtp) * 0.4;
          if (laid) sweep(lastX, lastY, x, y, now);
        }
        ptr = { x: x, y: y }; lastT = now; lastX = x; lastY = y;
        if (laid) wake(); else start();
        if (now - lastTrail > 60) {
          lastTrail = now;
          spark(x, y, (Math.random() - 0.5) * 0.6, (Math.random() - 0.5) * 0.6 - 0.2, 600 + Math.random() * 300, 3 + Math.random() * 3);
        }
      });
      field.addEventListener("pointerleave", function () { ptr = null; pvx = pvy = 0; });
      nodes.forEach(function (n) {
        if (n.ready) n.el.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse" && running) burst(n); });
      });

      layout();
      if (!reduce && ctx) {
        if (typeof window.IntersectionObserver === "function") {
          new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) start(); else stop(); }).observe(field);
        } else start();
        document.addEventListener("visibilitychange", function () { if (document.hidden) stop(); else start(); });
      }
      var lastW = field.clientWidth, timer = null;
      window.addEventListener("resize", function () {
        clearTimeout(timer);
        timer = setTimeout(function () { if (field.clientWidth !== lastW) { lastW = field.clientWidth; layout(); } }, 180);
      });
      return { layout: layout };
    })();

    // ---------- 搜索 + 筛选 ----------
    var search = document.getElementById("search");
    var empty = document.getElementById("empty");
    var filter = "all";
    var apply = function () {
      var q = search.value.trim().toLowerCase(), shown = 0;
      bubbles.forEach(function (b) {
        var ok = (filter === "all" || b.dataset.status === filter) && (!q || b.dataset.search.indexOf(q) !== -1);
        b.classList.toggle("hide", !ok);
        if (ok) shown++;
      });
      empty.hidden = shown !== 0;
    };
    search.addEventListener("input", apply);
    document.querySelectorAll(".chip").forEach(function (chip) {
      chip.addEventListener("click", function () {
        document.querySelectorAll(".chip").forEach(function (x) { x.classList.remove("active"); });
        chip.classList.add("active");
        filter = chip.dataset.filter;
        apply();
      });
    });
  }
})();

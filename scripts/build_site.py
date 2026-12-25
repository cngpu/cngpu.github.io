#!/usr/bin/env python3
"""零依赖静态 SEO 与 AI Agent 产物构建脚本。

从 data/cards.json 与 data/contributors.json 生成：
  1. 预渲染 index.html（动态 meta 描述、JSON-LD、#stats、#field、#latest 最新动态）
  2. 预渲染 contributors.html（JSON-LD、组织者/组织/个人/共建伙伴网格）
     （以上页面与 404.html、卡片页里对 style.css / main.js / contributors.js / favicon.svg 的引用
       统一加 ?v=<内容哈希>，绕过 Cloudflare 对静态资源的长缓存）
  3. 26 张国产卡独立详情页 cards/<id>/index.html 与 Markdown 镜像 cards/<id>/index.md
  4. 自动更新 sitemap.xml
  5. AI Agent 发现文件 llms.txt 与全量知识库 llms-full.txt

用法：
  python3 scripts/build_site.py               # 生成并写入仓库
  python3 scripts/build_site.py --check       # 校验仓库产物是否与数据同步
  python3 scripts/build_site.py --check-build # 在临时目录试跑构建（适用于 PR CI）
"""
import argparse
import hashlib
import html
import json
import math
import pathlib
import re
import shutil
import sys
import tempfile
import urllib.parse

SITE_URL = "https://cngpu.org"
REPO_URL = "https://github.com/cngpu/cngpu.github.io"
DATA_REPO_URL = "https://github.com/cngpu/cngpu-data"
CLAIM_URL = f"{DATA_REPO_URL}/issues/new/choose"
SUBMIT_URL = f"{DATA_REPO_URL}/blob/main/README.md"
ADD_CARD_URL = f"{DATA_REPO_URL}/issues/new/choose"
OG_IMAGE = f"{SITE_URL}/og-cover.png"

# 站点前面有 Cloudflare，静态资源会被缓存数小时；HTML 里引用这些文件时带上内容哈希，
# 文件一改地址就变，避免「新 HTML + 旧 CSS/JS」混用。
VERSIONED_ASSETS = ("style.css", "main.js", "contributors.js", "favicon.svg")
ASSET_REF_RE = re.compile(
    r'(href|src)="/?(' + "|".join(re.escape(a) for a in VERSIONED_ASSETS) + r')(?:\?v=[0-9a-f]+)?"'
)

STATUS_TEXT = {"ready": "已点亮", "wip": "适配中", "dark": "待点亮"}
STATUS_EN = {"ready": "Lit (Verified)", "wip": "Work in Progress", "dark": "Unlit (Open to Claim)"}
STATUS_ORDER = {"ready": 0, "wip": 1, "dark": 2}


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def safe_url(url) -> str:
    s = str(url or "")
    return s if s.startswith("https://") else "#"


def js_rand(seed: int) -> float:
    x = math.sin(seed * 9301 + 49297) * 233280
    return x - math.floor(x)


def card_status(card: dict) -> str:
    projects = card.get("projects") or []
    if any(p.get("status") == "verified" for p in projects):
        return "ready"
    if any(p.get("status") == "wip" for p in projects):
        return "wip"
    return "dark"


def card_latest_date(card: dict, fallback: str) -> str:
    dates = [
        p["verifiedAt"]
        for p in (card.get("projects") or [])
        if isinstance(p.get("verifiedAt"), str) and p["verifiedAt"]
    ]
    return max(dates) if dates else fallback


def latest_site_date(cards: list[dict]) -> str:
    dates = [
        p["verifiedAt"]
        for c in cards
        for p in (c.get("projects") or [])
        if isinstance(p.get("verifiedAt"), str) and p["verifiedAt"]
    ]
    return max(dates) if dates else "2026-12-09"


def compute_stats(cards: list[dict]) -> dict:
    vendors = {c["vendor"] for c in cards}
    repos = set()
    for c in cards:
        for p in c.get("projects") or []:
            if p.get("status") == "verified":
                repos.add(str(p["repo"]).rstrip("/").lower())
    ready_cards = [c for c in cards if card_status(c) == "ready"]
    wip_cards = [c for c in cards if card_status(c) == "wip"]
    dark_cards = [c for c in cards if card_status(c) == "dark"]
    return {
        "total": len(cards),
        "ready": len(ready_cards),
        "wip": len(wip_cards),
        "dark": len(dark_cards),
        "projects": len(repos),
        "vendors": len(vendors),
        "ready_cards": ready_cards,
    }


def asset_versions(root: pathlib.Path) -> dict[str, str]:
    return {
        name: hashlib.sha256((root / name).read_bytes()).hexdigest()[:10]
        for name in VERSIONED_ASSETS
        if (root / name).exists()
    }


def stamp_assets(text: str, versions: dict[str, str]) -> str:
    """把 HTML 里对 style.css / main.js 等的引用统一改成 /<file>?v=<内容哈希>。"""
    def sub(m: re.Match) -> str:
        name = m.group(2)
        if name not in versions:
            return m.group(0)
        return f'{m.group(1)}="/{name}?v={versions[name]}"'
    return ASSET_REF_RE.sub(sub, text)


def replace_marker(text: str, name: str, replacement: str) -> str:
    pattern = re.compile(
        rf"(<!-- SEO:{re.escape(name)}:START -->).*?(<!-- SEO:{re.escape(name)}:END -->)",
        re.DOTALL,
    )
    if not pattern.search(text):
        raise ValueError(f"缺少标记 <!-- SEO:{name}:START --> / END")
    return pattern.sub(lambda m: f"{m.group(1)}{replacement}{m.group(2)}", text, count=1)


def json_ld_script(obj: dict) -> str:
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    raw = raw.replace("</", "<\\/")
    return f'\n  <script type="application/ld+json">\n{raw}\n  </script>\n  '


def render_stats_html(stats: dict) -> str:
    return (
        f'<div class="s-ready"><b>{stats["ready"]}</b><span>张已点亮</span></div>'
        f'<div><b>{stats["projects"]}</b><span>个已审核项目</span></div>'
        f'<div><b>{stats["dark"]}</b><span>张等待点亮</span></div>'
        f'<div><b>{stats["vendors"]}</b><span>家国产厂商</span></div>'
    )


def render_bubbles_html(cards: list[dict]) -> str:
    sorted_cards = sorted(cards, key=lambda c: STATUS_ORDER[card_status(c)])
    arranged: list[dict] = []
    for idx, c in enumerate(sorted_cards):
        if idx % 2 == 0:
            arranged.append(c)
        else:
            arranged.insert(0, c)

    parts = []
    for idx, c in enumerate(arranged):
        st = card_status(c)
        n_verified = sum(1 for p in (c.get("projects") or []) if p.get("status") == "verified")
        r = js_rand(idx + 1)
        styles = []
        if st != "ready":
            styles.append(f"--size:{round(112 + r * 46)}px")

        search_tokens = [c["vendor"], c["vendorEn"], c["model"], c["arch"], STATUS_TEXT[st]]
        for p in c.get("projects") or []:
            search_tokens.extend([
                p.get("name", ""),
                p.get("summary", ""),
                " ".join(p.get("scope") or []),
                " ".join(p.get("frameworks") or []),
                " ".join(p.get("maintainers") or []),
            ])
        for u in c.get("upstream") or []:
            search_tokens.extend([
                u.get("name", ""),
                u.get("summary", ""),
                " ".join(u.get("scope") or []),
            ])
        search_str = " ".join(search_tokens).lower()
        tag_text = STATUS_TEXT[st] + (f" · {n_verified} 个项目" if n_verified > 1 else "")
        go_html = '<span class="go">点击查看 infra →</span>' if st == "ready" else ""
        href = f"/cards/{urllib.parse.quote(c['id'])}/"

        parts.append(
            f'<a class="bubble {st}" href="{href}" '
            f'aria-label="{esc(c["vendor"] + " " + c["model"] + "：" + STATUS_TEXT[st] + "，查看详情")}" '
            f'style="{";".join(styles)}" data-status="{st}" data-search="{esc(search_str)}">'
            '<i class="spark" aria-hidden="true"></i>'
            f'<span class="v">{esc(c["vendor"])}</span>'
            f'<span class="m">{esc(c["model"])}</span>'
            f'<span class="tag">{esc(tag_text)}</span>'
            f'{go_html}</a>'
        )
    return "\n        " + "\n        ".join(parts) + "\n      "


LATEST_VISIBLE_MIN = 6    # 首屏至少展示这么多条（按整天取）
LATEST_VISIBLE_MAX = 10   # 单日项目特别多时，首屏最多展示这么多条
LATEST_TOTAL_MAX = 40     # 「查看更早」里最多再列这么多条


def short_summary(text: str, limit: int = 72) -> str:
    """把项目简介压成一句好读的话：取冒号前的主句，去掉括号里成串的规格参数，过长时按分句截断。"""
    s = str(text or "").strip()
    head, sep, _ = s.partition("：")
    if sep and 6 <= len(head) <= 120:
        s = head
    s = re.sub(r"（[^）]*）", lambda m: " " if ("，" in m.group(0) or len(m.group(0)) > 10) else m.group(0), s)
    s = re.sub(r"\s{2,}", " ", s)
    s = re.sub(r"\s+([，。、；：])", r"\1", s).strip()
    if len(s) > limit:
        cut = s[:limit]
        k = max(cut.rfind("，"), cut.rfind("；"), cut.rfind("。"))
        s = (cut[:k] if k >= limit // 2 else cut[: limit - 1]).rstrip("，、；,; ") + "…"
    return s


def collect_latest_entries(cards: list[dict]) -> list[dict]:
    """按收录日期倒序列出已审核项目；同一仓库同一天挂在多张卡上时合成一条。"""
    merged: dict[tuple[str, str], dict] = {}
    for ci, c in enumerate(cards):
        for pi, proj in enumerate(c.get("projects") or []):
            date = proj.get("verifiedAt")
            if proj.get("status") != "verified" or not isinstance(date, str) or not date:
                continue
            key = (date, str(proj.get("repo", "")).rstrip("/").lower() or proj.get("name", ""))
            entry = merged.get(key)
            if entry is None:
                entry = merged[key] = {"date": date, "project": proj, "cards": [], "order": (ci, pi)}
            entry["cards"].append(c)
    return sorted(merged.values(), key=lambda e: (-int(e["date"].replace("-", "")), e["order"]))


def render_feed_item(entry: dict) -> str:
    proj = entry["project"]
    chips = []
    last_vendor = None
    for c in entry["cards"]:
        if c["vendor"] != last_vendor:
            chips.append(f'<span class="feed-vendor">{esc(c["vendor"])}</span>')
            last_vendor = c["vendor"]
        chips.append(f'<a class="feed-card" href="/cards/{urllib.parse.quote(c["id"])}/">{esc(c["model"])}</a>')
    tags = "".join(f'<span class="t">{esc(t)}</span>' for t in (proj.get("scope") or [])[:3])
    maints = " ".join(f"@{m}" for m in (proj.get("maintainers") or [])[:2])
    return (
        '<li class="feed-item">'
        f'<div class="feed-head"><a class="feed-proj" href="{esc(safe_url(proj.get("repo")))}" target="_blank" rel="noopener">{esc(proj.get("name"))} ↗</a>'
        f'<span class="feed-cards">{"".join(chips)}</span></div>'
        f'<p>{esc(short_summary(proj.get("summary")))}</p>'
        f'<div class="feed-meta">{tags}<span class="feed-by">{esc(maints)}</span></div>'
        "</li>"
    )


def render_feed_days(entries: list[dict]) -> str:
    days: list[tuple[str, list[dict]]] = []
    for e in entries:
        if days and days[-1][0] == e["date"]:
            days[-1][1].append(e)
        else:
            days.append((e["date"], [e]))
    out = []
    for date, items in days:
        y, m, d = date.split("-")
        out.append(
            '<li class="feed-day">'
            f'<time datetime="{esc(date)}"><b>{esc(m)}·{esc(d)}</b><span>{esc(y)}</span></time>'
            f'<ul>{"".join(render_feed_item(e) for e in items)}</ul>'
            "</li>"
        )
    return "".join(out)


def render_latest_html(cards: list[dict]) -> str:
    entries = collect_latest_entries(cards)[:LATEST_TOTAL_MAX]
    if not entries:
        return '\n        <p class="sub">还没有收录记录。</p>\n      '
    visible: list[dict] = []
    for e in entries:
        if len(visible) >= LATEST_VISIBLE_MAX:
            break
        if len(visible) >= LATEST_VISIBLE_MIN and e["date"] != visible[-1]["date"]:
            break
        visible.append(e)
    rest = entries[len(visible):]
    html_parts = [f'<ol class="feed">{render_feed_days(visible)}</ol>']
    if rest:
        html_parts.append(
            '<details class="feed-more"><summary>查看更早的动态</summary>'
            f'<ol class="feed">{render_feed_days(rest)}</ol></details>'
        )
    return "\n        " + "\n        ".join(html_parts) + "\n      "


def render_index_ld(cards: list[dict], stats: dict, site_date: str) -> dict:
    lit_summary = "、".join(f"{c['vendor']} {c['model']}" for c in stats["ready_cards"])
    item_list = []
    for pos, c in enumerate(cards, start=1):
        st = card_status(c)
        projs = [p["name"] for p in (c.get("projects") or []) if p.get("status") == "verified"]
        desc = (
            f"{c['vendor']} {c['model']}（{c['arch']}）：已点亮，收录 {', '.join(projs)} 等开源 Infra 项目。"
            if projs
            else f"{c['vendor']} {c['model']}（{c['arch']}）：{STATUS_TEXT[st]}，欢迎社区认领开源 Infra 适配。"
        )
        item_list.append({
            "@type": "ListItem",
            "position": pos,
            "name": f"{c['vendor']} {c['model']}",
            "url": f"{SITE_URL}/cards/{c['id']}/",
            "description": desc,
        })

    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE_URL}/#organization",
                "name": "CNGPU Infra",
                "alternateName": ["CNGPU", "国产卡开源 Infra 社区", "Chinese GPU Open Infra Community"],
                "url": f"{SITE_URL}/",
                "logo": f"{SITE_URL}/apple-touch-icon.png",
                "sameAs": [
                    "https://github.com/cngpu",
                    REPO_URL,
                ],
                "description": "面向国产 GPU / AI 加速卡（摩尔线程、华为昇腾、平头哥真武、海光 DCU、寒武纪、沐曦、壁仞、天数智芯、燧原、昆仑芯等）的独立开源 Infra 社区，专注于大模型推理、训练、算子与通信适配（与 CryptoNight-GPU 挖矿算法无关）。",
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "name": "CNGPU Infra · 国产卡开源 Infra 社区",
                "alternateName": "Domestic GPU Open Infra Community",
                "url": f"{SITE_URL}/",
                "description": f"面向国产 GPU / AI 加速卡的开源 Infra 社区，已收录 {stats['total']} 张卡、点亮 {stats['ready']} 张、汇聚 {stats['projects']} 个真机实测开源项目。",
                "inLanguage": ["zh-CN", "en"],
                "dateModified": site_date,
                "publisher": {"@id": f"{SITE_URL}/#organization"},
            },
            {
                "@type": "ItemList",
                "@id": f"{SITE_URL}/#constellation",
                "name": "国产卡开源 Infra 星图",
                "description": f"共收录 {stats['total']} 张国产 GPU / AI 加速卡（{stats['ready']} 张已点亮），覆盖 {stats['vendors']} 家国产厂商。",
                "numberOfItems": stats["total"],
                "itemListElement": item_list,
            },
            {
                "@type": "FAQPage",
                "@id": f"{SITE_URL}/#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "什么是 CNGPU Infra（cngpu.org）？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "CNGPU Infra 是一个独立、中立的国产 GPU / AI 加速卡开源基础设施社区，致力于一张卡一张卡地补齐国产算力卡上的大模型推理（vLLM / SGLang / DeepInfer）、算子（GEMM / FlashAttention / Triton / TileLang）、KV Cache（LMCache / Mooncake）与多卡通信生态，所有数据与代码均基于真机实测开源（与 CryptoNight-GPU 挖矿算法无关）。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "目前有哪些国产卡已经点亮开源 Infra？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"当前已点亮 {stats['ready']} 张国产卡，共 {stats['projects']} 个经审核的开源项目，包括：{lit_summary}。每张卡均有独立详情页（/cards/<id>/）展示框架支持、实测基准与仓库链接。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "如何为国产卡提交开源 Infra 项目或认领待点亮卡片？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"在 GitHub（{DATA_REPO_URL}）提交「点亮一张卡」issue，完成开源代码与真机实测后，向 cngpu/cngpu-data 的 cards/<card-id>.json 提交 Pull Request；经维护者复核仓库开源协议、可复现步骤与实测数据后合入，自动同步点亮对应卡片。",
                        },
                    },
                ],
            },
        ],
    }


def render_avatar_html(item: dict, size_class: str) -> str:
    if item.get("avatar"):
        return (
            f'<img class="c-av {size_class}" src="{esc(item["avatar"])}" '
            f'alt="{esc(item.get("name", ""))}" loading="lazy" />'
        )
    txt = esc(item.get("initials") or str(item.get("name") or "?")[:2].upper())
    return f'<span class="c-av c-av-init {size_class}" aria-hidden="true">{txt}</span>'


def render_contributors_sections(contrib: dict) -> dict[str, str]:
    orgz_parts = []
    for o in contrib.get("organizers") or []:
        tags = "".join(f'<span class="t scope">{esc(t)}</span>' for t in (o.get("tags") or []))
        tags_html = f'<div class="c-tags">{tags}</div>' if tags else ""
        orgz_parts.append(
            f'<a class="orgz-card" href="{esc(safe_url(o.get("url")))}" target="_blank" rel="noopener">'
            f'<div class="orgz-top">{render_avatar_html(o, "lg")}'
            f'<div><div class="orgz-name">{esc(o.get("name"))} <span class="orgz-role">{esc(o.get("role"))}</span></div>'
            f'<div class="orgz-link">{esc(o.get("linkLabel") or "主页")} ↗</div></div></div>'
            f'<p class="orgz-bio">{esc(o.get("bio"))}</p>{tags_html}</a>'
        )

    orgs_parts = []
    for g in contrib.get("organizations") or []:
        tags = "".join(f'<span class="t">{esc(t)}</span>' for t in (g.get("tags") or []))
        tags_html = f'<div class="c-tags">{tags}</div>' if tags else ""
        orgs_parts.append(
            f'<a class="org-card" href="{esc(safe_url(g.get("url")))}" target="_blank" rel="noopener">'
            f'<div class="org-top">{render_avatar_html(g, "md")}'
            f'<div class="org-meta"><div class="org-name">{esc(g.get("name"))} <span>↗</span></div>'
            f'<div class="org-kind">{esc(g.get("kind"))}</div></div></div>'
            f'<p class="org-sum">{esc(g.get("summary"))}</p>{tags_html}</a>'
        )

    ind_parts = []
    for p in contrib.get("individuals") or []:
        ind_parts.append(
            f'<a class="ind-card" href="{esc(safe_url(p.get("url")))}" target="_blank" rel="noopener">'
            f'{render_avatar_html(p, "sm")}'
            f'<div class="ind-meta"><div class="ind-name">{esc(p.get("name"))}</div>'
            f'<div class="ind-role">{esc(p.get("role"))}</div></div>'
            f'<span class="ind-go">{esc(p.get("linkLabel") or "主页")} ↗</span></a>'
        )

    sp_parts = []
    for s in contrib.get("sponsors") or []:
        tag_html = f'<span class="sponsor-tag">{esc(s["tagline"])}</span>' if s.get("tagline") else ""
        sp_parts.append(
            f'<a class="sponsor-card" href="{esc(safe_url(s.get("url")))}" target="_blank" rel="noopener">'
            f'<div class="sponsor-logo-wrap">{render_avatar_html(s, "lg sponsor-logo")}</div>'
            f'<div class="sponsor-body"><div class="sponsor-top"><span class="sponsor-name">{esc(s.get("name"))}</span>{tag_html}</div>'
            f'<p class="sponsor-sum">{esc(s.get("summary"))}</p></div>'
            f'<span class="ind-go">{esc(s.get("linkLabel") or "官网")} ↗</span></a>'
        )

    return {
        "ORGZ": "\n        " + "\n        ".join(orgz_parts) + "\n      ",
        "ORGS": "\n        " + "\n        ".join(orgs_parts) + "\n      ",
        "IND": "\n        " + "\n        ".join(ind_parts) + "\n      ",
        "SPONSORS": "\n        " + "\n        ".join(sp_parts) + "\n      ",
    }


def render_contributors_ld(contrib: dict, site_date: str) -> dict:
    mentions = []
    for o in contrib.get("organizers") or []:
        mentions.append({"@type": "Person", "name": o["name"], "url": o["url"], "description": o["bio"]})
    for g in contrib.get("organizations") or []:
        mentions.append({"@type": "Organization", "name": g["name"], "url": g["url"], "description": g["summary"]})
    for p in contrib.get("individuals") or []:
        mentions.append({"@type": "Person", "name": p["name"], "url": p["url"], "jobTitle": p["role"]})
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "首页", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "组织者与贡献者", "item": f"{SITE_URL}/contributors.html"},
                ],
            },
            {
                "@type": "CollectionPage",
                "name": "组织者与贡献者 | CNGPU Infra",
                "url": f"{SITE_URL}/contributors.html",
                "description": "CNGPU Infra 社区组织者、个人贡献者、开源生态组织与共建伙伴名录。",
                "dateModified": site_date,
                "inLanguage": "zh-CN",
                "mentions": mentions,
            },
        ],
    }


def render_project_article(project: dict) -> str:
    maints = "".join(
        f'<a class="maint" href="https://github.com/{urllib.parse.quote(m)}" target="_blank" rel="noopener">'
        f'<img src="https://github.com/{urllib.parse.quote(m)}.png?size=48" alt="" width="22" height="22" loading="lazy" />@{esc(m)}</a>'
        for m in (project.get("maintainers") or [])
    )
    if project.get("status") == "verified":
        va = f" · {esc(project['verifiedAt'])}" if project.get("verifiedAt") else ""
        badge = f'<span class="badge ok">✓ 已审核{va}</span>'
    else:
        badge = '<span class="badge wip">适配中</span>'

    scope_html = ""
    if project.get("scope"):
        tags = "".join(f'<span class="t scope">{esc(s)}</span>' for s in project["scope"])
        scope_html = f'<div class="tags"><span class="tl">负责</span>{tags}</div>'

    fw_html = ""
    if project.get("frameworks"):
        tags = "".join(f'<span class="t">{esc(s)}</span>' for s in project["frameworks"])
        fw_html = f'<div class="tags"><span class="tl">框架</span>{tags}</div>'

    hl_html = ""
    if project.get("highlights"):
        items = "".join(f"<li>{esc(h)}</li>" for h in project["highlights"])
        hl_html = f'<ul class="hl-list">{items}</ul>'

    extra_links = "".join(
        f'<a class="btn ghost sm" href="{esc(safe_url(l.get("url")))}" target="_blank" rel="noopener">{esc(l.get("label"))} ↗</a>'
        for l in (project.get("links") or [])
    )

    return (
        f'<article class="proj">'
        f'<div class="proj-head"><h3>{esc(project.get("name"))}</h3>{badge}</div>'
        f'<p class="proj-sum">{esc(project.get("summary"))}</p>'
        f'{scope_html}{fw_html}{hl_html}'
        f'<div class="proj-foot"><div class="maints">{maints}</div><div class="plinks">'
        f'{extra_links}'
        f'<a class="btn primary sm" href="{esc(safe_url(project.get("repo")))}" target="_blank" rel="noopener">打开仓库 ↗</a>'
        f'</div></div></article>'
    )


def render_upstream_section(upstream: list[dict]) -> str:
    if not upstream:
        return ""
    cards = []
    for u in upstream:
        m = re.match(r"^https://[^/]+/([^/]+)", str(u.get("repo") or ""))
        owner = m.group(1) if m else ""
        tags = "".join(f'<span class="t">{esc(t)}</span>' for t in (u.get("scope") or []))
        tags_html = f'<span class="up-tags">{tags}</span>' if tags else ""
        cards.append(
            f'<a class="up" href="{esc(safe_url(u.get("repo")))}" target="_blank" rel="noopener">'
            f'<span class="up-top"><span class="up-name">{esc(u.get("name"))}</span>'
            f'<span class="up-owner">{esc(owner)} ↗</span></span>'
            f'<span class="up-sum">{esc(u.get("summary"))}</span>'
            f'{tags_html}</a>'
        )
    return (
        '<section class="card-sec">'
        '<div class="ups">'
        '<h2>官方 / 上游参考项目 <span class="ups-note">厂商或上游维护 · 仅作参考，不参与点亮</span></h2>'
        f'<div class="ups-grid">{"".join(cards)}</div>'
        '</div></section>'
    )


def card_meta_description(card: dict) -> str:
    st = card_status(card)
    projects = card.get("projects") or []
    upstream = card.get("upstream") or []
    if st == "ready":
        names = "、".join(p["name"] for p in projects[:5])
        if len(projects) > 5:
            names += f" 等 {len(projects)} 个项目"
        fws = []
        for p in projects:
            for fw in p.get("frameworks") or []:
                if fw not in fws:
                    fws.append(fw)
        fw_part = f"，覆盖 {' / '.join(fws[:6])}" if fws else ""
        return f"{card['vendor']} {card['model']}（{card['arch']}）开源 Infra 适配指南：已点亮 {len(projects)} 个真机验证社区项目（{names}）{fw_part}。"
    if st == "wip":
        names = "、".join(p["name"] for p in projects)
        return f"{card['vendor']} {card['model']}（{card['arch']}）开源 Infra 适配进展：进行中项目 {names}，欢迎参与共建与真机实测。"
    up_part = f"已整理 {len(upstream)} 个官方/上游参考仓库。" if upstream else ""
    return f"{card['vendor']} {card['model']}（{card['vendorEn']} · {card['arch']}）目前待点亮，欢迎开发者认领并开源 vLLM、SGLang、算子与通信适配项目。{up_part}"


def match_ecosystem_links(card: dict, eco_links: list[dict]) -> list[dict]:
    vendor = card.get("vendor")
    cid = card.get("id")
    return [
        item for item in eco_links
        if vendor in (item.get("vendors") or []) or cid in (item.get("cardIds") or [])
    ]


def render_ecosystem_section(eco_links: list[dict]) -> str:
    if not eco_links:
        return ""
    cards = []
    for item in eco_links:
        badge = f'<span class="eco-badge">{esc(item["badge"])}</span>' if item.get("badge") else ""
        extras = "".join(
            f'<a class="btn ghost sm" href="{esc(safe_url(l.get("url")))}" target="_blank" rel="noopener">{esc(l.get("label"))} ↗</a>'
            for l in (item.get("links") or [])
        )
        repo_btn = (
            f'<a class="btn ghost sm" href="{esc(safe_url(item["repo"]))}" target="_blank" rel="noopener">GitHub ↗</a>'
            if item.get("repo") else ""
        )
        cards.append(
            '<div class="eco-card">'
            f'<div class="eco-top"><span class="eco-name">{esc(item.get("name"))}</span>{badge}</div>'
            f'<p class="eco-sum">{esc(item.get("summary"))}</p>'
            '<div class="eco-actions">'
            f'<a class="btn primary sm" href="{esc(safe_url(item.get("url")))}" target="_blank" rel="noopener">{esc(item.get("ctaLabel") or "打开站点")} ↗</a>'
            f'{extras}{repo_btn}'
            '</div></div>'
        )
    return (
        '<section class="card-sec">'
        '<div class="eco">'
        '<h2>垂直生态图谱 <span class="ups-note">独立开源社区 · 更细粒度模型配方与上游动态</span></h2>'
        f'<div class="eco-list">{"".join(cards)}</div>'
        '</div></section>'
    )


def render_card_page_html(card: dict, all_cards: list[dict], site_date: str, eco_links: list[dict] | None = None) -> str:
    cid = card["id"]
    st = card_status(card)
    canonical = f"{SITE_URL}/cards/{cid}/"
    md_url = f"{SITE_URL}/cards/{cid}/index.md"
    projects = sorted(card.get("projects") or [], key=lambda p: 0 if p.get("status") == "verified" else 1)
    upstream = card.get("upstream") or []
    lastmod = card_latest_date(card, site_date)

    fws = []
    for p in projects:
        for fw in p.get("frameworks") or []:
            if fw not in fws:
                fws.append(fw)
    title_suffix = f"（{' / '.join(fws[:3])}）" if fws else f"（{card['arch']}）"
    page_title = f"{card['vendor']} {card['model']} 开源 Infra{title_suffix} | CNGPU Infra"
    meta_desc = card_meta_description(card)

    software_nodes = []
    for p in projects:
        node = {
            "@type": "SoftwareSourceCode",
            "name": p["name"],
            "codeRepository": p["repo"],
            "description": p["summary"],
            "keywords": ", ".join((p.get("scope") or []) + (p.get("frameworks") or [])),
            "author": [
                {"@type": "Person", "name": m, "url": f"https://github.com/{m}"}
                for m in (p.get("maintainers") or [])
            ],
        }
        if p.get("verifiedAt"):
            node["dateModified"] = p["verifiedAt"]
        software_nodes.append(node)

    ld_graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "首页", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "国产卡星图", "item": f"{SITE_URL}/#cards"},
                    {"@type": "ListItem", "position": 3, "name": f"{card['vendor']} {card['model']}", "item": canonical},
                ],
            },
            {
                "@type": "CollectionPage",
                "name": f"{card['vendor']} {card['model']} 开源 Infra",
                "url": canonical,
                "description": meta_desc,
                "inLanguage": "zh-CN",
                "dateModified": lastmod,
                "isPartOf": {"@id": f"{SITE_URL}/#website"},
                "about": {
                    "@type": "Product",
                    "name": f"{card['vendor']} {card['model']}",
                    "brand": {"@type": "Brand", "name": f"{card['vendor']} ({card['vendorEn']})"},
                    "category": "GPU / AI Accelerator",
                    "description": card["arch"],
                },
                "mainEntity": software_nodes if software_nodes else None,
            },
        ],
    }
    if not software_nodes:
        del ld_graph["@graph"][1]["mainEntity"]

    if projects:
        proj_body = (
            f'<p class="m-sub">共收录 {len(projects)} 个社区开源 Infra 项目，均支持按方向组合使用。</p>'
            + "".join(render_project_article(p) for p in projects)
        )
    else:
        proj_body = (
            '<div class="m-empty">'
            '<p>🌑 这张卡还没有被点亮。</p>'
            '<p>手上有这张卡？认领它，做出第一个开源、真机实测的 infra 项目，经审核后它就会在星图上亮起来。</p>'
            '</div>'
        )

    siblings = [c for c in all_cards if c["vendor"] == card["vendor"] and c["id"] != cid]
    related_html = ""
    if siblings:
        rel_cards = "".join(
            f'<a class="related-card" href="/cards/{urllib.parse.quote(s["id"])}/">'
            f'<strong>{esc(s["vendor"])} {esc(s["model"])}</strong>'
            f'<span>{esc(STATUS_TEXT[card_status(s)])} · {esc(s["arch"])}</span></a>'
            for s in siblings
        )
        related_html = (
            '<section class="card-sec">'
            f'<h2>{esc(card["vendor"])} 其它国产卡型号</h2>'
            f'<div class="related-grid">{rel_cards}</div>'
            '</section>'
        )

    claim_btn = (
        f'<a class="btn primary sm" href="{CLAIM_URL}" target="_blank" rel="noopener">认领这张卡 ↗</a>'
        if not projects
        else ""
    )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="author" content="CNGPU" />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{esc(canonical)}" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180" />
  <meta name="theme-color" content="#07080d" />
  <link rel="alternate" type="text/markdown" title="{esc(card['vendor'] + ' ' + card['model'])} Markdown" href="{esc(md_url)}" />
  <link rel="alternate" type="text/plain" title="LLMs.txt" href="{SITE_URL}/llms.txt" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="CNGPU Infra" />
  <meta property="og:title" content="{esc(card['vendor'] + ' ' + card['model'] + ' 开源 Infra | CNGPU Infra')}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:locale" content="zh_CN" />
  <meta property="og:image" content="{OG_IMAGE}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{esc(card['vendor'] + ' ' + card['model'] + ' — CNGPU Infra')}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(card['vendor'] + ' ' + card['model'] + ' 开源 Infra | CNGPU Infra')}" />
  <meta name="twitter:description" content="{esc(meta_desc)}" />
  <meta name="twitter:image" content="{OG_IMAGE}" />
{json_ld_script(ld_graph)}
  <link rel="stylesheet" href="/style.css" />
</head>
<body>
  <div class="bg-grid" aria-hidden="true"></div>
  <div class="bg-glow" aria-hidden="true"></div>

  <header class="nav">
    <a class="brand" href="/" aria-label="琥珀核 · CNGPU 首页">
      <img src="/brand/symbol.svg" alt="" width="24" height="26" />
      <span class="brand-name">琥珀核</span><span class="brand-sub">CNGPU</span>
    </a>
    <nav aria-label="主导航">
      <a href="/#cards">国产卡星图</a>
      <a href="/#vision">理念</a>
      <a href="/#join">参与共建</a>
      <a class="nav-keep" href="/contributors.html">贡献者</a>
      <a class="nav-gh" href="{REPO_URL}" target="_blank" rel="noopener">GitHub ↗</a>
    </nav>
  </header>

  <main class="card-page">
    <section class="card-hero">
      <nav class="breadcrumb" aria-label="面包屑导航">
        <a href="/">首页</a>
        <span aria-hidden="true">/</span>
        <a href="/#cards">国产卡星图</a>
        <span aria-hidden="true">/</span>
        <span aria-current="page">{esc(card["vendor"])} {esc(card["model"])}</span>
      </nav>
      <p class="eyebrow">{esc(card["vendorEn"])} · {esc(card["arch"])}</p>
      <h1>{esc(card["vendor"])} {esc(card["model"])} <span class="m-st {st}">{esc(STATUS_TEXT[st])}</span></h1>
      <p class="lead">{esc(meta_desc)}</p>
      <div class="card-meta-bar">
        <a class="btn ghost sm" href="/#{urllib.parse.quote(cid)}">在星图中查看</a>
        <a class="btn ghost sm" href="{SUBMIT_URL}" target="_blank" rel="noopener">为这张卡提交项目 ↗</a>
        {claim_btn}
        <a class="btn ghost sm" href="/cards/{urllib.parse.quote(cid)}/index.md">Markdown (AI Agent)</a>
      </div>
    </section>

    <section class="card-sec">
      <h2>社区开源 Infra 项目</h2>
      {proj_body}
    </section>

    {render_upstream_section(upstream)}
    {render_ecosystem_section(match_ecosystem_links(card, eco_links or []))}
    {related_html}
  </main>

  <footer>
    <p>CNGPU Infra · 国产卡开源 Infra 社区 · GitHub <a href="https://github.com/cngpu" target="_blank" rel="noopener">@cngpu</a> · <a href="/">国产卡星图</a> · <a href="/contributors.html">贡献者</a> · <a href="/llms.txt">llms.txt</a> · <a href="/cards/{urllib.parse.quote(cid)}/index.md">本页 Markdown</a></p>
    <p class="fine">各厂商名称与型号仅用于标识，商标归各自所有者所有。本社区为独立开源项目，与任何厂商无隶属关系。</p>
  </footer>
</body>
</html>
"""


def render_card_markdown(card: dict, all_cards: list[dict], site_date: str, eco_links: list[dict] | None = None) -> str:
    cid = card["id"]
    st = card_status(card)
    projects = sorted(card.get("projects") or [], key=lambda p: 0 if p.get("status") == "verified" else 1)
    upstream = card.get("upstream") or []
    lastmod = card_latest_date(card, site_date)

    lines = [
        f"# {card['vendor']} {card['model']} ({card['vendorEn']}) — Open-Source Infra",
        "",
        f"> Part of **CNGPU Infra** (Domestic / Chinese GPU Open-Source Infrastructure Community, {SITE_URL}/).",
        "",
        f"- **Card ID**: `{cid}`",
        f"- **Vendor**: {card['vendor']} ({card['vendorEn']})",
        f"- **Model**: {card['model']}",
        f"- **Architecture / Stack**: {card['arch']}",
        f"- **Community Status**: {STATUS_TEXT[st]} ({STATUS_EN[st]})",
        f"- **Canonical Page**: {SITE_URL}/cards/{cid}/",
        f"- **Last Updated**: {lastmod}",
        "",
    ]

    lines.append("## Verified / Community Infra Projects")
    lines.append("")
    if not projects:
        lines.append(f"No verified community infra projects yet. Claim this card at {CLAIM_URL} or submit a PR via {SUBMIT_URL}.")
        lines.append("")
    else:
        for p in projects:
            status_label = f"verified ({p['verifiedAt']})" if p.get("status") == "verified" else "wip"
            lines.append(f"### {p['name']} [{status_label}]")
            lines.append("")
            lines.append(f"- **Repository**: {p['repo']}")
            if p.get("maintainers"):
                maint = ", ".join(f"[@{m}](https://github.com/{m})" for m in p["maintainers"])
                lines.append(f"- **Maintainers**: {maint}")
            if p.get("scope"):
                lines.append(f"- **Scope**: {', '.join(p['scope'])}")
            if p.get("frameworks"):
                lines.append(f"- **Frameworks**: {', '.join(p['frameworks'])}")
            lines.append(f"- **Summary**: {p['summary']}")
            if p.get("highlights"):
                lines.append("- **Verified Benchmarks & Highlights**:")
                for h in p["highlights"]:
                    lines.append(f"  - {h}")
            if p.get("links"):
                extra = ", ".join(f"[{l['label']}]({l['url']})" for l in p["links"])
                lines.append(f"- **Further Reading**: {extra}")
            lines.append("")

    if upstream:
        lines.append("## Official / Upstream Reference Repositories (Informational)")
        lines.append("")
        for u in upstream:
            scope = f" (`{', '.join(u['scope'])}`)" if u.get("scope") else ""
            lines.append(f"- **[{u['name']}]({u['repo']})**{scope}: {u['summary']}")
        lines.append("")

    matched_eco = match_ecosystem_links(card, eco_links or [])
    if matched_eco:
        lines.append("## Related Vertical Ecosystem Atlases (Independent Open-Source Communities)")
        lines.append("")
        for item in matched_eco:
            extra = ", ".join(f"[{l['label']}]({l['url']})" for l in (item.get("links") or []))
            extra_part = f" ({extra})" if extra else ""
            lines.append(f"- **[{item['name']}]({item['url']})**: {item['summary']}{extra_part}")
        lines.append("")

    siblings = [c for c in all_cards if c["vendor"] == card["vendor"] and c["id"] != cid]
    if siblings:
        lines.append(f"## Other {card['vendor']} ({card['vendorEn']}) Cards")
        lines.append("")
        for s in siblings:
            lines.append(f"- [{s['vendor']} {s['model']} ({STATUS_TEXT[card_status(s)]})]({SITE_URL}/cards/{s['id']}/index.md)")
        lines.append("")

    lines.extend([
        "## Related Machine-Readable Endpoints",
        "",
        f"- Site index for LLMs: {SITE_URL}/llms.txt",
        f"- Full knowledge base for LLMs: {SITE_URL}/llms-full.txt",
        f"- Structured JSON dataset: {SITE_URL}/data/cards.json",
        "",
    ])
    return "\n".join(lines)


def render_llms_txt(cards: list[dict], contrib: dict, stats: dict, site_date: str) -> str:
    ready_cards = [c for c in cards if card_status(c) == "ready"]
    wip_cards = [c for c in cards if card_status(c) == "wip"]
    dark_cards = [c for c in cards if card_status(c) == "dark"]

    lines = [
        "# CNGPU Infra (国产卡开源 Infra 社区)",
        "",
        f"> Independent open-source AI infrastructure community for Chinese / domestic GPUs and AI accelerators ({SITE_URL}/). We verify, benchmark, and catalog open-source LLM inference, training, kernel, KV-cache, and collective-communication stacks on real hardware — one card at a time.",
        "",
        "Disambiguation: **CNGPU Infra** (`cngpu.org`, GitHub `@cngpu`) is an open-source domestic GPU / AI accelerator software infrastructure community in China. It is **unrelated** to the CryptoNight-GPU (`cngpu`) cryptocurrency mining algorithm.",
        "",
        f"Snapshot ({site_date}): **{stats['ready']} lit cards** out of **{stats['total']} tracked cards** across **{stats['vendors']} Chinese hardware vendors**, featuring **{stats['projects']} deduplicated verified open-source projects**.",
        "",
        "## Machine-Readable Endpoints",
        "",
        f"- [Full Markdown Knowledge Base]({SITE_URL}/llms-full.txt): Single-file export of all {stats['total']} cards, verified benchmarks, upstream repos, and contributors",
        f"- [Cards JSON Mirror]({SITE_URL}/data/cards.json): Generated JSON mirror synced from canonical {DATA_REPO_URL}",
        f"- [Contributors JSON Dataset]({SITE_URL}/data/contributors.json): Organizers, ecosystem organizations, individual contributors, and co-building partners",
        f"- [XML Sitemap]({SITE_URL}/sitemap.xml): Canonical HTML URLs for all pages and cards",
        "",
        "## Lit Cards (Verified Open-Source Infra)",
        "",
    ]

    for c in ready_cards:
        projs = [p for p in (c.get("projects") or []) if p.get("status") == "verified"]
        p_names = ", ".join(p["name"] for p in projs)
        fws = []
        for p in projs:
            for fw in p.get("frameworks") or []:
                if fw not in fws:
                    fws.append(fw)
        fw_note = f"; frameworks: {', '.join(fws[:6])}" if fws else ""
        lines.append(
            f"- [{c['vendor']} {c['model']} ({c['vendorEn']} · {c['arch']})]({SITE_URL}/cards/{c['id']}/index.md): "
            f"{len(projs)} verified project(s) ({p_names}){fw_note}. HTML: {SITE_URL}/cards/{c['id']}/"
        )

    if wip_cards:
        lines.extend(["", "## Work-in-Progress Cards", ""])
        for c in wip_cards:
            lines.append(f"- [{c['vendor']} {c['model']} ({c['arch']})]({SITE_URL}/cards/{c['id']}/index.md)")

    lines.extend(["", "## Unlit Cards (Open for Community Claims)", ""])
    for c in dark_cards:
        up_count = len(c.get("upstream") or [])
        up_note = f" ({up_count} upstream reference repo(s))" if up_count else ""
        lines.append(f"- [{c['vendor']} {c['model']} ({c['vendorEn']} · {c['arch']})]({SITE_URL}/cards/{c['id']}/index.md){up_note}")

    orgz = ", ".join(o["name"] for o in (contrib.get("organizers") or []))
    orgs = ", ".join(g["name"] for g in (contrib.get("organizations") or []))
    lines.extend([
        "",
        "## Community & Governance",
        "",
        f"- [Homepage & Constellation]({SITE_URL}/): Interactive domestic GPU constellation with search and status filters",
        f"- [Organizers & Contributors]({SITE_URL}/contributors.html): Organizers ({orgz}), ecosystem organizations ({orgs}), individual contributors, and co-building partners",
        f"- [Contributing & Lighting Criteria]({SUBMIT_URL}): All 5 entry types (cards, projects, upstream, contributors, site), lighting bar, and PR submission workflow",
        f"- [Agent Guide (AGENTS.md)]({REPO_URL}/blob/main/AGENTS.md): Source-of-truth boundaries, conventions, and verification commands for AI coding agents",
        f"- [Agent Contribution Skill]({REPO_URL}/blob/main/.agents/skills/cngpu-contribute/SKILL.md): Step-by-step skill and JSON schemas (`ENTRY-SCHEMAS.md`) for adding cards, projects, upstream repos, or contributors via PR",
        f"- [Agent PR Review & Lighting Audit Skill]({REPO_URL}/blob/main/.agents/skills/cngpu-review/SKILL.md): Maintainer review workflow and `verified` lighting rubric (`LIGHTING-RUBRIC.md`) for auditing PRs",
        f"- [Claim a Card]({CLAIM_URL}): Open an issue to claim an unlit GPU/NPU",
        f"- [Propose a New Card]({ADD_CARD_URL}): Request adding a domestic accelerator model to the constellation",
        "",
        "## Optional",
        "",
        f"- [GitHub Organization](https://github.com/cngpu): Community repositories including `s5000-infra`, `s5000-sim-lab`, and `zw810e-infra`",
        f"- [Website Source Repository]({REPO_URL}): Static site, validation script, and card registry",
        "",
    ])
    return "\n".join(lines)


def render_llms_full_txt(cards: list[dict], contrib: dict, stats: dict, site_date: str) -> str:
    lines = [
        "# CNGPU Infra — Complete Domestic GPU Open-Source Infrastructure Knowledge Base",
        "",
        f"> Canonical website: {SITE_URL}/ | Updated: {site_date} | Canonical data repo: {DATA_REPO_URL} | JSON mirror: {SITE_URL}/data/cards.json",
        "",
        "CNGPU Infra (国产卡开源 Infra 社区) is an independent open-source infrastructure community dedicated to Chinese / domestic GPUs and AI accelerators. It is unrelated to the CryptoNight-GPU mining algorithm.",
        "",
        "## Summary Metrics",
        "",
        f"- Tracked domestic GPU / AI accelerator models: **{stats['total']}**",
        f"- Lit cards (with at least 1 verified real-hardware open-source project): **{stats['ready']}**",
        f"- Deduplicated verified community repositories: **{stats['projects']}**",
        f"- Unlit cards open to claim: **{stats['dark']}**",
        f"- Hardware vendors represented: **{stats['vendors']}**",
        "",
        "## Quick Support Matrix (Lit Cards)",
        "",
        "| Vendor | Model | Arch / Stack | Verified Community Projects | Key Frameworks | Detail URL |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for c in cards:
        if card_status(c) != "ready":
            continue
        projs = [p for p in (c.get("projects") or []) if p.get("status") == "verified"]
        p_str = ", ".join(f"[{p['name']}]({p['repo']})" for p in projs)
        fws = []
        for p in projs:
            for fw in p.get("frameworks") or []:
                if fw not in fws:
                    fws.append(fw)
        fw_str = ", ".join(fws) if fws else "—"
        lines.append(
            f"| {c['vendor']} ({c['vendorEn']}) | {c['model']} | {c['arch']} | {p_str} | {fw_str} | {SITE_URL}/cards/{c['id']}/ |"
        )

    lines.extend(["", "## Detailed Card Registry", ""])
    for c in cards:
        st = card_status(c)
        lines.append(f"### {c['vendor']} {c['model']} (`{c['id']}`)")
        lines.append("")
        lines.append(f"- Vendor: {c['vendor']} ({c['vendorEn']})")
        lines.append(f"- Architecture: {c['arch']}")
        lines.append(f"- Status: {STATUS_TEXT[st]} ({STATUS_EN[st]})")
        lines.append(f"- URL: {SITE_URL}/cards/{c['id']}/ (Markdown: {SITE_URL}/cards/{c['id']}/index.md)")
        projects = c.get("projects") or []
        if projects:
            lines.append("- Community Projects:")
            for p in projects:
                va = f", verified {p['verifiedAt']}" if p.get("verifiedAt") else ""
                lines.append(f"  - **{p['name']}** ({p['status']}{va}) — {p['repo']}")
                lines.append(f"    - Summary: {p['summary']}")
                if p.get("scope"):
                    lines.append(f"    - Scope: {', '.join(p['scope'])}")
                if p.get("frameworks"):
                    lines.append(f"    - Frameworks: {', '.join(p['frameworks'])}")
                if p.get("maintainers"):
                    lines.append(f"    - Maintainers: {', '.join('@' + m for m in p['maintainers'])}")
                for h in p.get("highlights") or []:
                    lines.append(f"    - Benchmark / Highlight: {h}")
                for l in p.get("links") or []:
                    lines.append(f"    - Link ({l['label']}): {l['url']}")
        else:
            lines.append(f"- Community Projects: None yet (open to claim: {CLAIM_URL})")

        upstream = c.get("upstream") or []
        if upstream:
            lines.append("- Official / Upstream Reference Repositories:")
            for u in upstream:
                scope = f" [{', '.join(u['scope'])}]" if u.get("scope") else ""
                lines.append(f"  - **{u['name']}**{scope}: {u['summary']} ({u['repo']})")
        lines.append("")

    lines.extend(["## Organizers, Contributors, Ecosystem & Partners", ""])
    lines.append("### Organizers")
    for o in contrib.get("organizers") or []:
        lines.append(f"- **{o['name']}** ({o['role']}): {o['bio']} — {o['url']}")
    lines.append("")
    lines.append("### Ecosystem Organizations")
    for g in contrib.get("organizations") or []:
        lines.append(f"- **{g['name']}** ({g['kind']}): {g['summary']} — {g['url']}")
    lines.append("")
    lines.append("### Individual Contributors")
    for p in contrib.get("individuals") or []:
        lines.append(f"- **{p['name']}** ({p['role']}) — {p['url']}")
    lines.append("")
    lines.append("### Co-building Partners (共建伙伴)")
    for s in contrib.get("sponsors") or []:
        lines.append(f"- **{s['name']}** ({s.get('tagline', '')}): {s['summary']} — {s['url']}")
    lines.append("")
    return "\n".join(lines)


def render_sitemap_xml(cards: list[dict], site_date: str) -> str:
    entries = [
        (f"{SITE_URL}/", site_date, "weekly", "1.0"),
        (f"{SITE_URL}/contributors.html", site_date, "weekly", "0.8"),
    ]
    for c in cards:
        st = card_status(c)
        prio = "0.9" if st == "ready" else ("0.8" if st == "wip" else "0.6")
        freq = "weekly" if st in ("ready", "wip") else "monthly"
        entries.append((f"{SITE_URL}/cards/{c['id']}/", card_latest_date(c, site_date), freq, prio))

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod, freq, prio in entries:
        lines.append(
            f"  <url><loc>{esc(loc)}</loc><lastmod>{lastmod}</lastmod>"
            f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>"
        )
    lines.append("</urlset>\n")
    return "\n".join(lines)


def build_into(root: pathlib.Path, check_only: bool = False) -> list[str]:
    cards_data = json.loads((root / "data/cards.json").read_text(encoding="utf-8"))
    contrib_data = json.loads((root / "data/contributors.json").read_text(encoding="utf-8"))
    eco_path = root / "data/ecosystem_links.json"
    eco_links = json.loads(eco_path.read_text(encoding="utf-8")).get("links", []) if eco_path.exists() else []
    cards = cards_data["cards"]
    stats = compute_stats(cards)
    site_date = latest_site_date(cards)
    versions = asset_versions(root)

    expected_files: dict[pathlib.Path, str] = {}

    # 1. index.html
    index_path = root / "index.html"
    index_text = index_path.read_text(encoding="utf-8")
    lit_names = "、".join(f"{c['vendor']} {c['model']}" for c in stats["ready_cards"][:6])
    if len(stats["ready_cards"]) > 6:
        lit_names += f" 等 {stats['ready']} 张卡"
    meta_desc = (
        f"CNGPU Infra（国产卡开源 Infra 社区）持续补齐国产 GPU / AI 加速卡的推理、训练、算子与通信开源生态。"
        f"已收录 {stats['total']} 张卡、点亮 {lit_names}，涵盖 vLLM、SGLang、DeepInfer、Triton、TileLang、LMCache 等 {stats['projects']} 个真机实测项目。"
    )
    og_desc = f"让每一张国产卡，都有好用的开源 Infra。已点亮 {stats['ready']} 张国产卡、汇聚 {stats['projects']} 个经真机实测的开源项目。"
    tw_desc = f"国产卡开源 Infra 社区：已点亮 {stats['ready']} 张国产卡（{stats['projects']} 个开源项目），覆盖摩尔线程、昇腾、平头哥、海光等。"

    index_text = replace_marker(index_text, "META_DESC", f'\n  <meta name="description" content="{esc(meta_desc)}" />\n  ')
    index_text = replace_marker(index_text, "OG_DESC", f'\n  <meta property="og:description" content="{esc(og_desc)}" />\n  ')
    index_text = replace_marker(index_text, "TW_DESC", f'\n  <meta name="twitter:description" content="{esc(tw_desc)}" />\n  ')
    index_text = replace_marker(index_text, "LD", json_ld_script(render_index_ld(cards, stats, site_date)))
    index_text = replace_marker(index_text, "STATS", render_stats_html(stats))
    index_text = replace_marker(index_text, "FIELD", render_bubbles_html(cards))
    index_text = replace_marker(index_text, "LATEST", render_latest_html(cards))
    expected_files[index_path] = stamp_assets(index_text, versions)

    # 2. contributors.html
    contrib_path = root / "contributors.html"
    contrib_text = contrib_path.read_text(encoding="utf-8")
    contrib_text = replace_marker(contrib_text, "LD", json_ld_script(render_contributors_ld(contrib_data, site_date)))
    sections = render_contributors_sections(contrib_data)
    for key, snippet in sections.items():
        contrib_text = replace_marker(contrib_text, key, snippet)
    expected_files[contrib_path] = stamp_assets(contrib_text, versions)

    # 2b. 404.html（只更新静态资源版本号）
    nf_path = root / "404.html"
    if nf_path.exists():
        expected_files[nf_path] = stamp_assets(nf_path.read_text(encoding="utf-8"), versions)

    # 3. cards/<id>/index.html + cards/<id>/index.md
    valid_card_ids = set()
    for c in cards:
        cid = c["id"]
        valid_card_ids.add(cid)
        expected_files[root / "cards" / cid / "index.html"] = stamp_assets(render_card_page_html(c, cards, site_date, eco_links), versions)
        expected_files[root / "cards" / cid / "index.md"] = render_card_markdown(c, cards, site_date, eco_links)

    # 4. sitemap.xml, llms.txt, llms-full.txt
    expected_files[root / "sitemap.xml"] = render_sitemap_xml(cards, site_date)
    expected_files[root / "llms.txt"] = render_llms_txt(cards, contrib_data, stats, site_date)
    expected_files[root / "llms-full.txt"] = render_llms_full_txt(cards, contrib_data, stats, site_date)

    diffs: list[str] = []
    for path, content in sorted(expected_files.items()):
        rel = str(path.relative_to(root))
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            diffs.append(rel)
            if not check_only:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")

    cards_dir = root / "cards"
    if cards_dir.exists():
        for child in sorted(cards_dir.iterdir()):
            if child.is_dir() and child.name not in valid_card_ids:
                diffs.append(f"cards/{child.name}/ (stale)")
                if not check_only:
                    shutil.rmtree(child)

    return diffs


def main() -> int:
    parser = argparse.ArgumentParser(description="构建 CNGPU Infra 静态 SEO 与 AI Agent 产物")
    parser.add_argument("--check", action="store_true", help="仅检查仓库内产物是否与数据同步")
    parser.add_argument("--check-build", action="store_true", help="在临时目录执行完整试构建以验证无异常")
    args = parser.parse_args()

    repo_root = pathlib.Path(__file__).resolve().parent.parent

    if args.check_build:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = pathlib.Path(tmp) / "site"
            shutil.copytree(
                repo_root,
                tmp_root,
                ignore=shutil.ignore_patterns(".git", "__pycache__"),
            )
            build_into(tmp_root, check_only=False)
            drift = build_into(tmp_root, check_only=True)
            if drift:
                print(f"::error::构建结果非幂等，存在漂移：{drift}")
                return 1
            print("OK：静态 SEO 与 Agent 产物试构建通过且幂等。")
            return 0

    diffs = build_into(repo_root, check_only=args.check)
    if args.check:
        if diffs:
            print("::error::检测到静态 SEO / llms 产物未同步，请运行 python3 scripts/build_site.py：")
            for d in diffs:
                print(f"  - {d}")
            return 1
        print("OK：所有静态 SEO、卡片页面、sitemap 与 llms 文件均与数据同步。")
        return 0

    print(f"OK：已更新 {len(diffs)} 个文件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

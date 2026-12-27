#!/usr/bin/env python3
"""Zero-dependency static site generator for Cross-Platform Updater Skill.

Builds GitHub Pages directly from skills/cross-platform-updater/SKILL.md and
references/*.md so documentation has a single source of truth.
"""

from __future__ import annotations

import argparse
import html
import pathlib
import re
import shutil


ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "cross-platform-updater"
REPO_URL = "https://github.com/sobhanrajabi31/cross-platform-updater-skill"


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not m:
        return {}, text
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^\s*([a-zA-Z0-9_-]+):\s*(.+?)\s*$", line)
        if kv:
            meta[kv.group(1)] = kv.group(2).strip('"').strip("'")
    return meta, text[m.end() :]


def slugify_doc(path: pathlib.Path) -> str:
    return "doc-" + path.stem.lower()


def format_inline(text: str, doc_map: dict[str, str]) -> str:
    # Extract inline code spans first so contents are escaped untouched.
    parts: list[str] = []
    pos = 0
    for m in re.finditer(r"`([^`]+)`", text):
        parts.append(_format_non_code(text[pos : m.start()], doc_map))
        parts.append(f"<code>{html.escape(m.group(1))}</code>")
        pos = m.end()
    parts.append(_format_non_code(text[pos:], doc_map))
    return "".join(parts)


def _format_non_code(text: str, doc_map: dict[str, str]) -> str:
    s = html.escape(text)

    def replace_link(m: re.Match[str]) -> str:
        label = m.group(1)
        href = html.unescape(m.group(2))
        if href.startswith("./references/") and href.endswith(".md"):
            fname = pathlib.Path(href).name
            if fname in doc_map:
                return f'<a href="#{doc_map[fname]}">{label}</a>'
        if href.startswith("./"):
            href = f"{REPO_URL}/blob/main/{href[2:]}"
        return f'<a href="{html.escape(href, quote=True)}" target="_blank" rel="noopener">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace_link, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def md_to_html(md: str, doc_map: dict[str, str]) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    in_list = False
    list_tag = "ul"

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append(f"</{list_tag}>")
            in_list = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Fenced code block
        if stripped.startswith("```"):
            close_list()
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(html.escape(lines[i]))
                i += 1
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>" + "\n".join(code_lines) + "</code></pre>")
            i += 1
            continue

        if not stripped:
            close_list()
            i += 1
            continue

        if stripped == "---":
            close_list()
            out.append("<hr>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            close_list()
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{format_inline(hm.group(2), doc_map)}</h{lvl}>")
            i += 1
            continue

        # Table
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|\-]+\|\s*$", lines[i + 1]):
            close_list()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            out.append('<div class="table-wrap"><table><thead><tr>')
            for h in headers:
                out.append(f"<th>{format_inline(h, doc_map)}</th>")
            out.append("</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>")
                for c in cells:
                    out.append(f"<td>{format_inline(c, doc_map)}</td>")
                out.append("</tr>")
                i += 1
            out.append("</tbody></table></div>")
            continue

        # Unordered / checklist / ordered list
        ul_m = re.match(r"^(\s*)[-*]\s+(.+)$", line)
        ol_m = re.match(r"^(\s*)\d+\.\s+(.+)$", line)
        if ul_m or ol_m:
            desired = "ul" if ul_m else "ol"
            item_text = (ul_m or ol_m).group(2)
            if not in_list or list_tag != desired:
                close_list()
                list_tag = desired
                out.append(f"<{list_tag}>")
                in_list = True
            cb_m = re.match(r"^\[( |x|X)\]\s+(.+)$", item_text)
            if cb_m:
                checked = " checked disabled" if cb_m.group(1).lower() == "x" else " disabled"
                out.append(f'<li class="task"><input type="checkbox"{checked}> {format_inline(cb_m.group(2), doc_map)}</li>')
            else:
                out.append(f"<li>{format_inline(item_text, doc_map)}</li>")
            i += 1
            continue

        # Paragraph
        close_list()
        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith("```")
                or nxt.startswith("|")
                or nxt == "---"
                or re.match(r"^[-*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para.append(nxt)
            i += 1
        out.append(f"<p>{format_inline(' '.join(para), doc_map)}</p>")

    close_list()
    return "\n".join(out)


def build_site(out_dir: pathlib.Path) -> None:
    skill_md = SKILL_DIR / "SKILL.md"
    ref_files = sorted((SKILL_DIR / "references").glob("*.md"))

    meta, skill_body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    version = meta.get("version", "1.0.0")
    license_name = meta.get("license", "Apache-2.0")
    author = meta.get("author", "sobhanrajabi31")

    docs: list[tuple[str, str, str, str]] = []
    doc_map = {skill_md.name: slugify_doc(skill_md)}
    for rf in ref_files:
        doc_map[rf.name] = slugify_doc(rf)

    docs.append((slugify_doc(skill_md), "SKILL.md (Core)", "SKILL.md", md_to_html(skill_body, doc_map)))
    for rf in ref_files:
        label = rf.stem.replace("-", " ").title()
        raw = rf.read_text(encoding="utf-8")
        docs.append((slugify_doc(rf), label, f"references/{rf.name}", md_to_html(raw, doc_map)))

    nav_links = "\n".join(
        f'<a class="nav-link" href="#{doc_id}">{html.escape(label)}</a>'
        for doc_id, label, _, _ in docs
    )
    doc_sections = "\n".join(
        f'<article class="doc-card" id="{doc_id}" data-search="{html.escape(label.lower() + " " + rel.lower())}">'
        f'<div class="doc-path">{html.escape(rel)}</div>'
        f"{body}</article>"
        for doc_id, label, rel, body in docs
    )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cross-Platform Updater Skill — Documentation &amp; Simulator</title>
  <style>
    :root {{
      --bg: #0d1117;
      --surface: #161b22;
      --surface-2: #1c222b;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --accent: #58a6ff;
      --green: #3fb950;
      --amber: #d29922;
      --red: #f85149;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      line-height: 1.6;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .container {{ max-width: 1180px; margin: 0 auto; padding: 24px 20px 64px; }}
    .hero {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 28px;
      margin-bottom: 24px;
      text-align: center;
    }}
    .hero img {{ width: 100%; max-width: 920px; border-radius: 10px; margin-bottom: 18px; }}
    .badges {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin: 14px 0; }}
    .badge {{
      display: inline-block;
      padding: 4px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--surface-2);
    }}
    .badge.ok {{ border-color: rgba(63,185,80,.45); color: #7ee787; }}
    .badge.info {{ border-color: rgba(88,166,255,.45); color: #79c0ff; }}
    .cta-row {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 16px; }}
    .btn {{
      padding: 8px 16px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn.primary {{ background: #1f6feb; border-color: #388bfd; color: #fff; }}
    .btn:hover {{ filter: brightness(1.1); text-decoration: none; }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 24px;
    }}
    .panel h2 {{ margin: 0 0 12px; font-size: 20px; }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .tab {{
      padding: 6px 12px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--muted);
      cursor: pointer;
      font-size: 13px;
      font-weight: 600;
    }}
    .tab.active {{ color: var(--text); border-color: var(--accent); background: rgba(88,166,255,.12); }}
    .cmd-box {{
      display: flex;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px 14px;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 13px;
      overflow-x: auto;
    }}
    .sim-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-bottom: 14px; }}
    .field label {{ display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; }}
    .field input[type="text"] {{
      width: 100%;
      padding: 8px 10px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 13px;
    }}
    .sim-presets {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }}
    .sim-out {{
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 13px;
    }}
    .layout {{ display: grid; grid-template-columns: 240px 1fr; gap: 20px; align-items: start; }}
    .sidebar {{
      position: sticky;
      top: 16px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px;
    }}
    .sidebar input {{
      width: 100%;
      padding: 7px 10px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      margin-bottom: 10px;
      font-size: 13px;
    }}
    .nav-link {{ display: block; padding: 6px 8px; border-radius: 6px; color: var(--muted); font-size: 13px; }}
    .nav-link:hover {{ background: var(--surface-2); color: var(--text); text-decoration: none; }}
    .doc-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 22px 24px;
      margin-bottom: 18px;
      overflow-wrap: break-word;
    }}
    .doc-path {{
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 12px;
      color: var(--muted);
      margin-bottom: 8px;
    }}
    .doc-card h1 {{ margin-top: 0; font-size: 24px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }}
    .doc-card h2 {{ font-size: 19px; margin-top: 22px; }}
    .doc-card h3 {{ font-size: 16px; }}
    .doc-card code {{
      background: rgba(110,118,129,.22);
      padding: 2px 5px;
      border-radius: 4px;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 0.9em;
    }}
    .doc-card pre {{
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px 14px;
      overflow-x: auto;
    }}
    .doc-card pre code {{ background: none; padding: 0; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13.5px; }}
    th, td {{ border: 1px solid var(--border); padding: 8px 10px; text-align: left; vertical-align: top; }}
    th {{ background: var(--surface-2); }}
    li.task {{ list-style: none; margin-left: -18px; }}
    footer {{ text-align: center; color: var(--muted); font-size: 13px; margin-top: 28px; }}
    @media (max-width: 860px) {{
      .layout {{ grid-template-columns: 1fr; }}
      .sidebar {{ position: static; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <img src="./assets/banner.svg" alt="Cross-Platform Updater Skill">
      <div class="badges">
        <span class="badge info">Version v{html.escape(version)}</span>
        <span class="badge ok">License {html.escape(license_name)}</span>
        <span class="badge">Author: {html.escape(author)}</span>
        <span class="badge">Single Source of Truth</span>
      </div>
      <div class="cta-row">
        <a class="btn primary" href="{REPO_URL}" target="_blank" rel="noopener">View on GitHub</a>
        <a class="btn" href="#install">Quick Install</a>
        <a class="btn" href="#simulator">SemVer Simulator</a>
        <a class="btn" href="{REPO_URL}/blob/main/NOTICE" target="_blank" rel="noopener">NOTICE</a>
      </div>
    </header>

    <section class="panel" id="install">
      <h2>One-Click Install</h2>
      <div class="tabs" id="install-tabs">
        <button class="tab active" data-cmd="npx skills add sobhanrajabi31/cross-platform-updater-skill">Universal CLI (npx skills)</button>
        <button class="tab" data-cmd="git clone {REPO_URL}.git && cp -r cross-platform-updater-skill/skills/cross-platform-updater .agents/skills/">Antigravity</button>
        <button class="tab" data-cmd="git clone {REPO_URL}.git && cp -r cross-platform-updater-skill/skills/cross-platform-updater .claude/skills/">Claude Code</button>
        <button class="tab" data-cmd="git clone {REPO_URL}.git && cp -r cross-platform-updater-skill/skills/cross-platform-updater .cursor/skills/">Cursor</button>
        <button class="tab" data-cmd="git clone {REPO_URL}.git && cp -r cross-platform-updater-skill/skills/cross-platform-updater ~/.agents/skills/">Codex / Global</button>
      </div>
      <div class="cmd-box">
        <span id="install-cmd">npx skills add sobhanrajabi31/cross-platform-updater-skill</span>
        <button class="btn" id="copy-btn" type="button">Copy</button>
      </div>
    </section>

    <section class="panel" id="simulator">
      <h2>Interactive SemVer 2.0 &amp; Rollback Lock Simulator</h2>
      <div class="sim-presets">
        <button class="tab" type="button" data-preset="jump">Pre → Official 1-Step Jump</button>
        <button class="tab" type="button" data-preset="both">Both Available</button>
        <button class="tab" type="button" data-preset="sha">Pre-release SHA Tie-Break</button>
        <button class="tab" type="button" data-preset="ahead">On Prerelease Ahead</button>
      </div>
      <div class="sim-grid">
        <div class="field"><label>Local Version (e.g. 0.5.1-test.2+aaaa111)</label><input id="s-local" type="text" value="0.5.1-test.2+aaaa111"></div>
        <div class="field"><label>Latest Official (e.g. 0.5.1)</label><input id="s-off" type="text" value="0.5.1"></div>
        <div class="field"><label>Latest Pre-release (optional)</label><input id="s-pre" type="text" value=""></div>
        <div class="field"><label>Compiled min_rollback_version</label><input id="s-min" type="text" value="0.5.0"></div>
        <div class="field"><label>Official Rollback-Lock stamp</label><input id="s-lock" type="text" value="0.5.1"></div>
        <div class="field"><label><input id="s-locked" type="checkbox"> lock_rollback compiled true</label></div>
      </div>
      <div class="sim-out" id="sim-out"></div>
    </section>

    <div class="layout">
      <aside class="sidebar">
        <input id="doc-filter" type="search" placeholder="Filter docs...">
        {nav_links}
      </aside>
      <main id="docs-main">
        {doc_sections}
      </main>
    </div>

    <footer>
      Copyright &copy; 2026 Sobhan Rajabi &middot; Licensed under <a href="{REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener">Apache-2.0</a> &middot; Built automatically from <code>SKILL.md</code> &amp; <code>references/*.md</code>.
    </footer>
  </div>

  <script>
    const tabs = document.querySelectorAll('#install-tabs .tab');
    const cmdEl = document.getElementById('install-cmd');
    const copyBtn = document.getElementById('copy-btn');
    tabs.forEach(t => t.addEventListener('click', () => {{
      tabs.forEach(x => x.classList.remove('active'));
      t.classList.add('active');
      cmdEl.textContent = t.dataset.cmd;
    }}));
    copyBtn.addEventListener('click', async () => {{
      try {{
        await navigator.clipboard.writeText(cmdEl.textContent);
        copyBtn.textContent = 'Copied!';
        setTimeout(() => copyBtn.textContent = 'Copy', 1200);
      }} catch {{
        copyBtn.textContent = 'Select text';
      }}
    }});

    const filterInput = document.getElementById('doc-filter');
    filterInput.addEventListener('input', () => {{
      const q = filterInput.value.trim().toLowerCase();
      document.querySelectorAll('.doc-card').forEach(card => {{
        const hay = (card.dataset.search + ' ' + card.textContent).toLowerCase();
        card.style.display = !q || hay.includes(q) ? '' : 'none';
      }});
    }});

    function parseVer(s) {{
      s = (s || '').trim().replace(/^v/, '');
      if (!s) return null;
      const m = s.match(/^(\\d+)\\.(\\d+)\\.(\\d+)(?:-test\\.(\\d+))?(?:\\+([0-9a-fA-F]{{7,40}}))?$/);
      if (!m) return null;
      const isPre = m[4] !== undefined;
      return {{
        major: +m[1], minor: +m[2], patch: +m[3],
        isPre, preNum: isPre ? +m[4] : 0,
        sha: m[5] ? m[5].toLowerCase() : null,
        raw: s
      }};
    }}
    function cmpKey(a, b) {{
      const ka = [a.major, a.minor, a.patch, a.isPre ? 0 : 1, a.preNum];
      const kb = [b.major, b.minor, b.patch, b.isPre ? 0 : 1, b.preNum];
      for (let i = 0; i < 5; i++) if (ka[i] !== kb[i]) return ka[i] - kb[i];
      return 0;
    }}
    function fmtKey(v) {{
      return `(${{v.major}}, ${{v.minor}}, ${{v.patch}}, ${{!v.isPre}}, ${{v.preNum}})`;
    }}
    function runSim() {{
      const local = parseVer(document.getElementById('s-local').value);
      const off = parseVer(document.getElementById('s-off').value);
      const pre = parseVer(document.getElementById('s-pre').value);
      const minV = parseVer(document.getElementById('s-min').value);
      const lockV = parseVer(document.getElementById('s-lock').value);
      const locked = document.getElementById('s-locked').checked;
      const out = document.getElementById('sim-out');
      if (!local) {{ out.textContent = 'Invalid local version. Use X.Y.Z or X.Y.Z-test.N[+sha].'; return; }}
      let decision = 'UpToDate';
      if (off && (cmpKey({{...off, isPre: true, preNum: 0}}, {{...local, isPre: true, preNum: 0}}) > 0 || (off.major === local.major && off.minor === local.minor && off.patch === local.patch && local.isPre))) {{
        decision = (pre && cmpKey(pre, off) > 0) ? `BothAvailable (official=${{off.raw}}, pre=${{pre.raw}})` : `OfficialOnly (${{off.raw}})`;
      }} else if (pre && (cmpKey(pre, local) > 0 || (pre.isPre && local.isPre && pre.major === local.major && pre.minor === local.minor && pre.patch === local.patch && pre.preNum === local.preNum && pre.sha && local.sha && pre.sha !== local.sha))) {{
        decision = `PrereleaseAvailable (${{pre.raw}})`;
      }} else if (local.isPre && off && cmpKey(local, off) > 0) {{
        decision = `OnPrereleaseAhead {{ official: ${{off.raw}} }}`;
      }}
      const floor = [minV, lockV].filter(Boolean).sort(cmpKey).pop() || null;
      const rollback = locked ? 'OMITTED (lock_rollback=true)' : (floor ? `Blocked strictly below ${{floor.raw}} key=${{fmtKey(floor)}}` : 'No floor set');
      out.textContent = `Decision:       ${{decision}}\nLocal key:      ${{fmtKey(local)}}\nRollback Lock:  ${{rollback}}`;
    }}
    ['s-local','s-off','s-pre','s-min','s-lock','s-locked'].forEach(id => document.getElementById(id).addEventListener('input', runSim));
    const presets = {{
      jump: ['0.5.1-test.2+aaaa111','0.5.1','','0.5.0','0.5.1',false],
      both: ['0.5.0','0.5.1','0.5.2-test.1','0.5.0','0.5.1',false],
      sha:  ['0.5.1-test.2+aaaa111','','0.5.1-test.2+bbbb222','0.5.0','',false],
      ahead:['0.5.2-test.1','0.5.1','','0.5.0','0.5.1',false]
    }};
    document.querySelectorAll('[data-preset]').forEach(btn => btn.addEventListener('click', () => {{
      const p = presets[btn.dataset.preset];
      ['s-local','s-off','s-pre','s-min','s-lock'].forEach((id, i) => document.getElementById(id).value = p[i]);
      document.getElementById('s-locked').checked = p[5];
      runSim();
    }}));
    runSim();
  </script>
</body>
</html>
"""

    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "assets" / "banner.svg", out_dir / "assets" / "banner.svg")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    print(f"Built GitHub Pages site at {out_dir} ({len(docs)} docs)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build GitHub Pages docs from SKILL.md and references/*.md")
    parser.add_argument("--out", default="_site", help="Output directory (default: _site)")
    args = parser.parse_args()
    build_site(pathlib.Path(args.out).resolve())


if __name__ == "__main__":
    main()

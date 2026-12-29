#!/usr/bin/env python3
"""Zero-dependency static site generator for Cross-Platform Updater Skill.

Builds a crisp, Swiss-blueprint editorial showcase for GitHub Pages directly
from SKILL.md metadata and references/*.md filenames (no dumped wall of docs).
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

REF_SUMMARIES = {
    "architecture-and-ipc.md": "Main App, Standalone Updater, --token-stdin, IPC options, and health-check rollback",
    "security-and-signing.md": "HTTPS allowlist, redirect checks, Ed25519 verify-before-parse, size and path caps",
    "version-engine-and-rollback.md": "Release discovery, ETag cache, SemVer 2.0 rules, and 5-tuple rollback floor",
    "platform-mechanics.md": "Unix noexec safety, Windows copy and Defender retries, PID-reuse exit wait",
    "ci-release-automation.md": "Archive signing, late macOS re-signing, and post-publish pre-release cleanup",
}


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not m:
        return {}
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^\s*([a-zA-Z0-9_-]+):\s*(.+?)\s*$", line)
        if kv:
            meta[kv.group(1)] = kv.group(2).strip('"').strip("'")
    return meta


def build_spec_rows(ref_files: list[pathlib.Path]) -> str:
    rows = [
        (
            "SKILL.md",
            f"{REPO_URL}/blob/main/skills/cross-platform-updater/SKILL.md",
            "Core workflow, read-only Phase 0 discovery gate, and invariant checklist",
        )
    ]
    for rf in ref_files:
        rows.append(
            (
                f"references/{rf.name}",
                f"{REPO_URL}/blob/main/skills/cross-platform-updater/references/{rf.name}",
                REF_SUMMARIES.get(rf.name, "Technical specification reference"),
            )
        )
    return "\n".join(
        f'<a class="spec-row" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">'
        f'<span class="spec-file">{html.escape(name)}</span>'
        f'<span class="spec-desc">{html.escape(desc)}</span>'
        f"</a>"
        for name, url, desc in rows
    )


def build_site(out_dir: pathlib.Path) -> None:
    skill_md = SKILL_DIR / "SKILL.md"
    ref_files = sorted((SKILL_DIR / "references").glob("*.md"))

    meta = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    version = meta.get("version", "1.0.0")
    license_name = meta.get("license", "Apache-2.0")
    author = meta.get("author", "sobhanrajabi31")
    spec_rows_html = build_spec_rows(ref_files)

    page = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cross-Platform Updater Skill</title>
  <meta name="description" content="Agent Skill for building secure, cross-platform binary self-updaters with Ed25519 signing, multi-channel SemVer, rollback locks, and automatic crash recovery.">
  <script>
    (function() {{
      try {{
        var saved = localStorage.getItem('updater-theme');
        if (saved === 'light' || saved === 'dark') {{
          document.documentElement.setAttribute('data-theme', saved);
        }}
        var params = new URLSearchParams(window.location.search);
        var qLang = params.get('lang');
        var lang = (qLang === 'fa' || qLang === 'en') ? qLang : (localStorage.getItem('updater-lang') || 'en');
        if (lang !== 'fa' && lang !== 'en') lang = 'en';
        document.documentElement.setAttribute('lang', lang);
        document.documentElement.setAttribute('dir', lang === 'fa' ? 'rtl' : 'ltr');
      }} catch (e) {{}}
    }})();
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&family=Vazirmatn:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
  <style>
    :root,
    [data-theme="dark"] {{
      --paper: #09090B;
      --sheet: #131316;
      --ink: #FAFAFA;
      --graphite: #A1A1AA;
      --rule: #26262A;
      --cobalt: #60A5FA;
      --cobalt-btn: #2563EB;
      --cobalt-btn-hover: #3B82F6;
      --cobalt-soft: rgba(59, 130, 246, 0.14);
      --verified: #22C55E;
      --verified-soft: rgba(34, 197, 94, 0.14);
      --fault: #F43F5E;
      --fault-soft: rgba(244, 63, 94, 0.14);
      --wire: #3F3F46;
      --dot-grid: rgba(255, 255, 255, 0.06);
      --term-bg: #050507;
      --term-bar: #0F0F12;
      --term-border: #26262A;
      --term-ink: #F4F4F5;
      --term-muted: #8B929E;
      --term-prompt: #60A5FA;
      --font-display: "Space Grotesk", "Helvetica Neue", Arial, sans-serif;
      --font-body: "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Consolas, monospace;
    }}

    [data-theme="light"] {{
      --paper: #F5F6F4;
      --sheet: #FFFFFF;
      --ink: #000000;
      --graphite: #4A525A;
      --rule: #D6DBE0;
      --cobalt: #0047AB;
      --cobalt-btn: #0047AB;
      --cobalt-btn-hover: #003A8C;
      --cobalt-soft: #EBF2FC;
      --verified: #166534;
      --verified-soft: #ECFDF3;
      --fault: #B42318;
      --fault-soft: #FEF3F2;
      --wire: #B8C1CC;
      --dot-grid: rgba(0, 0, 0, 0.06);
      --term-bg: #141519;
      --term-bar: #1C1E24;
      --term-border: #1C1E24;
      --term-ink: #F4F4F5;
      --term-muted: #9BA3B0;
      --term-prompt: #60A5FA;
    }}

    [dir="rtl"] {{
      --font-display: "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Tahoma, sans-serif;
      --font-body: "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Tahoma, sans-serif;
    }}
    [dir="rtl"] .brand,
    [dir="rtl"] .hero h1,
    [dir="rtl"] .section h2 {{
      letter-spacing: 0;
    }}
    [dir="rtl"] .hero h1 {{
      line-height: 1.3;
      max-width: 17ch;
      font-weight: 800;
    }}
    [dir="rtl"] .section h2 {{
      line-height: 1.32;
      font-weight: 700;
    }}
    [dir="rtl"] .ledger-row h3,
    [dir="rtl"] .spec-heading,
    [dir="rtl"] .rig-title {{
      font-weight: 700;
    }}
    [dir="rtl"] .hero-copy,
    [dir="rtl"] .section-lead,
    [dir="rtl"] .ledger-row p {{
      font-weight: 400;
      line-height: 1.8;
    }}
    [dir="rtl"] .btn,
    [dir="rtl"] .rig-btn,
    [dir="rtl"] .lang-toggle,
    [dir="rtl"] .theme-toggle,
    [dir="rtl"] .term-copy,
    [dir="rtl"] .install-tab.active,
    [dir="rtl"] .preset-btn.active {{
      font-weight: 600;
    }}
    [dir="rtl"] .nav a,
    [dir="rtl"] .install-tab,
    [dir="rtl"] .preset-btn,
    [dir="rtl"] .field label,
    [dir="rtl"] .readout-label,
    [dir="rtl"] .step-item.active,
    [dir="rtl"] .step-item.ok,
    [dir="rtl"] .step-item.fault {{
      font-weight: 500;
    }}
    [dir="rtl"] .install-note,
    [dir="rtl"] .footer,
    [dir="rtl"] .meta-strip {{
      font-weight: 300;
    }}
    [dir="rtl"] .spec-desc,
    [dir="rtl"] .step-item {{
      font-weight: 400;
    }}
    [dir="rtl"] .term-box,
    [dir="rtl"] .schematic,
    [dir="rtl"] code,
    [dir="rtl"] .field input[type="text"],
    [dir="rtl"] .readout-value,
    [dir="rtl"] .spec-file {{
      direction: ltr;
      unicode-bidi: isolate;
    }}
    [dir="rtl"] .rig-status {{
      border-left: 1px solid var(--rule);
      border-inline-start: 3px solid var(--cobalt);
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 400;
    }}
    [dir="rtl"] .inline-trigger {{
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 600;
    }}
    [dir="rtl"] .rollback-msg {{
      font-family: var(--font-body);
      font-size: 14px;
      font-weight: 300;
    }}
    [dir="rtl"] .svg-title {{
      font-family: var(--font-body);
      font-weight: 700;
    }}
    [dir="rtl"] #svg-rb-t {{
      font-family: var(--font-body);
      font-weight: 400;
    }}
    [dir="rtl"] .rig-status.idle {{ border-color: var(--cobalt); }}
    [dir="rtl"] .rig-status.state-ok {{ border-color: var(--verified); }}
    [dir="rtl"] .rig-status.state-fault {{ border-color: var(--fault); }}
    [dir="rtl"] .meta-strip strong {{
      margin-right: 0;
      margin-inline-end: 6px;
      font-weight: 700;
    }}
    [dir="rtl"] .rig-hand-arrow {{
      left: auto;
      right: calc(100% + 4px);
      transform: scaleX(-1);
    }}
    @media (min-width: 961px) and (max-width: 1360px) {{
      [dir="rtl"] .rig {{
        margin-right: 0;
        margin-left: 68px;
      }}
    }}

    * {{ box-sizing: border-box; }}
    html {{
      scroll-behavior: smooth;
      overflow-x: clip;
    }}
    body {{
      margin: 0;
      overflow-x: clip;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 16px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}

    a {{ color: inherit; text-decoration: none; }}
    a:focus-visible, button:focus-visible, input:focus-visible {{
      outline: 2px solid var(--cobalt);
      outline-offset: 2px;
    }}

    .wrap {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 0 max(28px, env(safe-area-inset-right)) 0 max(28px, env(safe-area-inset-left));
    }}

    /* Top navigation */
    .topbar {{
      border-bottom: 1px solid var(--rule);
      background: var(--paper);
    }}
    .topbar-inner {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      min-height: 68px;
    }}
    .brand {{
      font-family: var(--font-display);
      font-size: 17px;
      font-weight: 700;
      letter-spacing: -0.02em;
      order: 1;
    }}
    .nav {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 24px;
      font-size: 14px;
      color: var(--graphite);
      margin-left: auto;
      order: 2;
    }}
    .nav a:hover {{ color: var(--ink); }}
    .topbar-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      order: 3;
      flex: 0 0 auto;
    }}
    .lang-toggle,
    .theme-toggle {{
      padding: 6px 12px;
      border: 1px solid var(--rule);
      background: var(--sheet);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
    }}
    .lang-toggle:hover,
    .theme-toggle:hover {{ border-color: var(--cobalt); color: var(--cobalt); }}

    /* Semantic headline highlights */
    .hl-verify {{ color: var(--verified); }}
    .hl-rollback {{ color: var(--cobalt); }}
    .hl-crash {{ color: var(--fault); }}

    /* Glitch effect for "crash" in hero headline */
    .glitch {{
      position: relative;
      display: inline-block;
      color: var(--fault);
      transform-origin: 50% 60%;
      will-change: transform;
      animation: glitch-main 3.4s infinite steps(1, end);
    }}
    .glitch::before,
    .glitch::after {{
      content: attr(data-text);
      position: absolute;
      inset: 0;
      pointer-events: none;
      opacity: 0;
      will-change: transform, clip-path;
    }}
    .glitch::before {{
      color: var(--cobalt);
      animation: glitch-a 3.4s infinite steps(1, end);
    }}
    .glitch::after {{
      color: var(--ink);
      animation: glitch-b 3.4s infinite steps(1, end);
    }}
    .glitch.burst {{
      animation: glitch-main 0.42s infinite steps(1, end);
    }}
    .glitch.burst::before {{
      animation: glitch-a 0.42s infinite steps(1, end);
    }}
    .glitch.burst::after {{
      animation: glitch-b 0.42s infinite steps(1, end);
    }}
    .crash-canvas {{
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      pointer-events: none;
      z-index: 50;
      opacity: 0;
    }}
    .crash-meter {{
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 2px;
      background: var(--fault);
      transform-origin: left center;
      transform: scaleX(0);
      opacity: 0;
      pointer-events: none;
      z-index: 60;
    }}
    .shattered {{
      visibility: hidden !important;
      pointer-events: none !important;
    }}
    body.void-clean .topbar,
    body.void-clean .hero,
    body.void-clean .section,
    body.void-clean .ledger-list,
    body.void-clean .spec-table {{
      border-color: transparent !important;
    }}
    body.void-clean #page-shell,
    body.void-clean header.topbar,
    body.void-clean main,
    body.void-clean footer {{
      visibility: hidden !important;
      pointer-events: none !important;
    }}
    .rollback-overlay[hidden] {{
      display: none !important;
    }}
    .rollback-overlay {{
      position: fixed;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 16px;
      padding: 24px;
      text-align: center;
      opacity: 0;
      pointer-events: none;
      z-index: 55;
      transition: opacity 0.35s ease;
    }}
    .rollback-overlay.visible {{
      opacity: 1;
      pointer-events: auto;
    }}
    .rollback-msg {{
      margin: 0;
      font-family: var(--font-mono);
      font-size: 13px;
      color: var(--graphite);
    }}
    .glitch.disintegrating {{
      opacity: 0;
      animation-play-state: paused;
    }}
    .glitch.disintegrating::before,
    .glitch.disintegrating::after {{
      opacity: 0;
      animation-play-state: paused;
    }}
    @keyframes glitch-main {{
      0%, 82%, 100% {{ transform: translate(0, 0) skewX(0deg); }}
      84% {{ transform: translate(-2px, 0) skewX(-14deg); }}
      86% {{ transform: translate(3px, 1px) skewX(12deg); }}
      89% {{ transform: translate(-1px, -1px) skewX(-8deg); }}
      92% {{ transform: translate(2px, 0) skewX(6deg); }}
      95% {{ transform: translate(0, 0) skewX(0deg); }}
    }}
    @keyframes glitch-a {{
      0%, 82%, 100% {{ opacity: 0; transform: translate(0, 0) skewX(0deg); clip-path: inset(0 0 100% 0); }}
      84% {{ opacity: 0.95; transform: translate(-5px, -1px) skewX(18deg); clip-path: inset(8% 0 58% 0); }}
      86% {{ opacity: 0.9; transform: translate(5px, 1px) skewX(-12deg); clip-path: inset(44% 0 22% 0); }}
      89% {{ opacity: 0.95; transform: translate(-4px, 0) skewX(10deg); clip-path: inset(68% 0 6% 0); }}
      92% {{ opacity: 0.8; transform: translate(3px, -1px) skewX(-16deg); clip-path: inset(20% 0 48% 0); }}
      95% {{ opacity: 0; transform: translate(0, 0) skewX(0deg); clip-path: inset(0 0 100% 0); }}
    }}
    @keyframes glitch-b {{
      0%, 83%, 100% {{ opacity: 0; transform: translate(0, 0) skewX(0deg); clip-path: inset(100% 0 0 0); }}
      85% {{ opacity: 0.9; transform: translate(6px, 0) skewX(-16deg); clip-path: inset(18% 0 50% 0); }}
      88% {{ opacity: 0.95; transform: translate(-5px, 1px) skewX(14deg); clip-path: inset(54% 0 14% 0); }}
      91% {{ opacity: 0.85; transform: translate(4px, -1px) skewX(-10deg); clip-path: inset(6% 0 72% 0); }}
      94% {{ opacity: 0; transform: translate(0, 0) skewX(0deg); clip-path: inset(100% 0 0 0); }}
    }}

    /* Hero + interactive schematic */
    .hero {{
      padding: 64px 0 72px;
      border-bottom: 1px solid var(--rule);
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.15fr);
      gap: 48px;
      align-items: center;
    }}
    .hero h1 {{
      margin: 0 0 20px;
      font-family: var(--font-display);
      font-size: clamp(1.95rem, 4.4vw, 3.55rem);
      line-height: 1.04;
      letter-spacing: -0.035em;
      font-weight: 600;
      max-width: 14ch;
    }}
    .hero-copy {{
      margin: 0 0 28px;
      color: var(--graphite);
      font-size: 17px;
      line-height: 1.6;
      max-width: 46ch;
    }}
    .hero-actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 32px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 11px 18px;
      border: 1px solid var(--ink);
      background: transparent;
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 14px;
      font-weight: 500;
      cursor: pointer;
    }}
    .btn-primary {{
      background: var(--cobalt-btn);
      border-color: var(--cobalt-btn);
      color: #FFFFFF;
    }}
    .btn-primary:hover {{ background: var(--cobalt-btn-hover); border-color: var(--cobalt-btn-hover); }}
    .btn-outline {{
      border-color: var(--rule);
      background: var(--sheet);
    }}
    .btn-outline:hover {{ border-color: var(--ink); }}
    .meta-strip {{
      display: flex;
      flex-wrap: wrap;
      gap: 24px;
      padding-top: 20px;
      border-top: 1px solid var(--rule);
      font-size: 13px;
      color: var(--graphite);
    }}
    .meta-strip strong {{
      color: var(--ink);
      font-weight: 600;
      margin-right: 6px;
    }}

    /* Interactive cutaway rig */
    .rig {{
      position: relative;
      background: var(--sheet);
      border: 1px solid var(--rule);
      padding: 20px 22px 22px;
    }}
    .rig-hand-arrow {{
      position: absolute;
      left: calc(100% + 4px);
      top: 12px;
      height: calc(100% - 24px);
      width: auto;
      pointer-events: none;
      overflow: visible;
      transition: opacity 0.35s ease;
    }}
    .rig-hand-arrow.used {{
      opacity: 0.32;
    }}
    @media (min-width: 961px) and (max-width: 1360px) {{
      .rig {{ margin-right: 68px; }}
    }}
    @media (max-width: 960px) {{
      .rig-hand-arrow {{ display: none; }}
    }}
    .rig-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--rule);
      margin-bottom: 16px;
    }}
    .rig-title {{
      font-family: var(--font-display);
      font-size: 15px;
      font-weight: 600;
    }}
    .rig-controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .rig-btn {{
      padding: 7px 12px;
      border: 1px solid var(--rule);
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
    }}
    .rig-btn:hover {{
      border-color: var(--ink);
    }}
    .rig-btn.active {{
      border-color: var(--cobalt);
      background: var(--cobalt-soft);
      color: var(--cobalt);
    }}
    .rig-btn.fault-active {{
      border-color: var(--fault);
      background: var(--fault-soft);
      color: var(--fault);
    }}
    .schematic-wrap {{
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      margin-bottom: 16px;
      scrollbar-width: thin;
      scrollbar-color: var(--rule) transparent;
    }}
    .schematic {{
      width: 100%;
      height: auto;
      display: block;
      background-image: radial-gradient(var(--dot-grid) 1px, transparent 1px);
      background-size: 20px 20px;
    }}
    .node-rect {{
      fill: var(--paper);
      stroke: var(--rule);
      stroke-width: 1.5;
    }}
    .node-rect.active {{
      fill: var(--cobalt-soft);
      stroke: var(--cobalt);
      stroke-width: 2;
    }}
    .node-rect.ok {{
      fill: var(--verified-soft);
      stroke: var(--verified);
      stroke-width: 2;
    }}
    .node-rect.fault {{
      fill: var(--fault-soft);
      stroke: var(--fault);
      stroke-width: 2;
    }}
    .wire {{
      stroke: var(--wire);
      stroke-width: 1.6;
      fill: none;
    }}
    .svg-title {{ fill: var(--ink); }}
    .svg-sub {{ fill: var(--graphite); }}
    .wire.active {{ stroke: var(--cobalt); stroke-width: 2.2; }}
    .wire.ok {{ stroke: var(--verified); stroke-width: 2.2; }}
    .wire.fault {{ stroke: var(--fault); stroke-width: 2.2; }}
    .steps {{
      list-style: none;
      padding: 0;
      margin: 0;
      border-top: 1px solid var(--rule);
    }}
    .step-item {{
      display: grid;
      grid-template-columns: 28px 1fr;
      gap: 10px;
      padding: 9px 6px;
      border-bottom: 1px solid var(--rule);
      font-size: 13.5px;
      color: var(--graphite);
    }}
    .step-item:last-child {{ border-bottom: none; }}
    .step-num {{
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--graphite);
    }}
    .step-item.active {{
      background: var(--cobalt-soft);
      color: var(--ink);
    }}
    .step-item.active .step-num {{ color: var(--cobalt); font-weight: 500; }}
    .step-item.ok {{
      background: var(--verified-soft);
      color: var(--verified);
    }}
    .step-item.ok .step-num {{ color: var(--verified); font-weight: 500; }}
    .step-item.fault {{
      background: var(--fault-soft);
      color: var(--fault);
    }}
    .step-item.fault .step-num {{ color: var(--fault); font-weight: 500; }}
    .rig-status {{
      display: flex;
      align-items: flex-start;
      gap: 10px;
      margin-top: 12px;
      padding: 11px 13px;
      border: 1px solid var(--rule);
      border-left: 3px solid var(--cobalt);
      background: var(--paper);
      font-family: var(--font-mono);
      font-size: 12.5px;
      line-height: 1.5;
      color: var(--ink);
      min-height: 44px;
    }}
    .rig-status.idle {{
      background: var(--cobalt-soft);
      border-color: var(--cobalt);
    }}
    .rig-status.state-ok {{
      background: var(--verified-soft);
      border-color: var(--verified);
    }}
    .rig-status.state-fault {{
      background: var(--fault-soft);
      border-color: var(--fault);
    }}
    .status-dot {{
      flex: 0 0 auto;
      width: 7px;
      height: 7px;
      margin-top: 6px;
      border-radius: 50%;
      background: var(--cobalt);
    }}
    .rig-status.idle .status-dot {{
      animation: status-pulse 2s ease-in-out infinite;
    }}
    .rig-status.state-ok .status-dot {{
      background: var(--verified);
      animation: none;
    }}
    .rig-status.state-fault .status-dot {{
      background: var(--fault);
      animation: none;
    }}
    @keyframes status-pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .inline-trigger {{
      padding: 0 4px;
      border: none;
      border-bottom: 1px solid var(--cobalt);
      background: transparent;
      color: var(--cobalt);
      font-family: var(--font-mono);
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
    }}
    .inline-trigger.fault {{
      border-bottom-color: var(--fault);
      color: var(--fault);
    }}
    .inline-trigger:hover {{
      opacity: 0.8;
    }}

    /* Editorial guarantees ledger */
    .section {{
      padding: 72px 0;
      border-bottom: 1px solid var(--rule);
    }}
    .ledger-grid {{
      display: grid;
      grid-template-columns: minmax(0, 0.72fr) minmax(0, 1.28fr);
      gap: 56px;
      align-items: start;
    }}
    .ledger-intro {{
      position: sticky;
      top: 28px;
    }}
    .section h2 {{
      margin: 0 0 14px;
      font-family: var(--font-display);
      font-size: clamp(1.7rem, 2.7vw, 2.25rem);
      line-height: 1.12;
      letter-spacing: -0.025em;
      font-weight: 600;
    }}
    .section-lead {{
      margin: 0;
      color: var(--graphite);
      font-size: 16px;
      max-width: 38ch;
    }}
    .ledger-list {{
      border-top: 1px solid var(--ink);
    }}
    .ledger-row {{
      display: grid;
      grid-template-columns: 200px 1fr;
      gap: 24px;
      padding: 22px 0;
      border-bottom: 1px solid var(--rule);
    }}
    .ledger-row h3 {{
      margin: 0;
      font-family: var(--font-display);
      font-size: 16px;
      font-weight: 600;
      line-height: 1.3;
    }}
    .ledger-row p {{
      margin: 0;
      color: var(--graphite);
      font-size: 15px;
      max-width: 60ch;
    }}
    .ledger-row code, .spec-desc code {{
      font-family: var(--font-mono);
      font-size: 0.88em;
      color: var(--ink);
    }}

    /* SemVer drafting bench */
    .bench-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 20px;
      margin-bottom: 24px;
    }}
    .presets {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .preset-btn {{
      padding: 7px 12px;
      border: 1px solid var(--rule);
      background: var(--sheet);
      color: var(--graphite);
      font-family: var(--font-body);
      font-size: 13px;
      cursor: pointer;
    }}
    .preset-btn:hover, .preset-btn.active {{
      border-color: var(--cobalt);
      color: var(--cobalt);
      background: var(--cobalt-soft);
    }}
    .bench {{
      background: var(--sheet);
      border: 1px solid var(--rule);
      padding: 22px;
    }}
    .bench-inputs {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }}
    .field label {{
      display: block;
      font-size: 12.5px;
      color: var(--graphite);
      margin-bottom: 6px;
    }}
    .field input[type="text"] {{
      width: 100%;
      padding: 9px 10px;
      border: 1px solid var(--rule);
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-mono);
      font-size: 13px;
    }}
    .field-check {{
      display: flex;
      align-items: flex-end;
      padding-bottom: 8px;
      font-size: 13.5px;
      color: var(--ink);
    }}
    .field-check label {{
      display: flex;
      align-items: center;
      gap: 8px;
      margin: 0;
      color: var(--ink);
      cursor: pointer;
    }}
    .bench-readout {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
      padding-top: 16px;
      border-top: 1px solid var(--rule);
    }}
    .readout-label {{
      font-size: 12.5px;
      color: var(--graphite);
      margin-bottom: 4px;
    }}
    .readout-value {{
      font-family: var(--font-mono);
      font-size: 13.5px;
      color: var(--ink);
      font-weight: 500;
    }}

    /* Install section */
    .install-tabs {{
      display: flex;
      flex-wrap: wrap;
      gap: 0;
      border-bottom: 1px solid var(--rule);
      margin: 24px 0 0;
    }}
    .install-tab {{
      padding: 10px 16px;
      border: none;
      border-bottom: 2px solid transparent;
      background: transparent;
      color: var(--graphite);
      font-family: var(--font-body);
      font-size: 14px;
      font-weight: 500;
      cursor: pointer;
    }}
    .install-tab.active {{
      color: var(--cobalt);
      border-bottom-color: var(--cobalt);
    }}
    .term-box {{
      background: var(--term-bg);
      border: 1px solid var(--term-border);
      margin-bottom: 12px;
    }}
    .term-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      min-height: 38px;
      padding: 0 14px;
      background: var(--term-bar);
      border-bottom: 1px solid var(--term-border);
    }}
    .term-target {{
      flex: 1;
      min-width: 0;
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--term-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .term-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex: 0 0 auto;
    }}
    .shell-switch {{
      display: inline-flex;
      border: 1px solid var(--term-border);
    }}
    .shell-switch[hidden] {{
      display: none !important;
    }}
    .shell-btn {{
      padding: 4px 8px;
      border: none;
      background: transparent;
      color: var(--term-muted);
      font-family: var(--font-body);
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
    }}
    .shell-btn + .shell-btn {{
      border-left: 1px solid var(--term-border);
    }}
    .shell-btn.active {{
      background: var(--term-border);
      color: var(--term-ink);
    }}
    .term-copy {{
      flex: 0 0 auto;
      padding: 4px 10px;
      border: 1px solid var(--term-border);
      background: transparent;
      color: var(--term-ink);
      font-family: var(--font-body);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
    }}
    .term-copy:hover {{
      border-color: var(--term-prompt);
      color: var(--term-prompt);
    }}
    .term-body {{
      display: flex;
      align-items: center;
      gap: 10px;
      height: 56px;
      padding: 0 18px;
      overflow-x: auto;
      white-space: nowrap;
      scrollbar-width: thin;
      scrollbar-color: var(--term-border) transparent;
    }}
    .term-body::-webkit-scrollbar {{ height: 6px; }}
    .term-body::-webkit-scrollbar-thumb {{ background: var(--term-border); }}
    .term-prompt {{
      font-family: var(--font-mono);
      font-size: 13.5px;
      color: var(--term-prompt);
      user-select: none;
      flex: 0 0 auto;
    }}
    .term-body code {{
      font-family: var(--font-mono);
      font-size: 13.5px;
      color: var(--term-ink);
      white-space: nowrap;
    }}
    .install-note {{
      margin: 0 0 40px;
      min-height: 24px;
      font-size: 13.5px;
      color: var(--graphite);
    }}
    .spec-heading {{
      margin: 0 0 12px;
      font-family: var(--font-display);
      font-size: 18px;
      font-weight: 600;
    }}
    .spec-table {{
      border-top: 1px solid var(--ink);
    }}
    .spec-row {{
      display: grid;
      grid-template-columns: 280px 1fr;
      gap: 20px;
      padding: 13px 0;
      border-bottom: 1px solid var(--rule);
      font-size: 14px;
    }}
    .spec-row:hover .spec-file {{ color: var(--cobalt); text-decoration: underline; }}
    .spec-file {{
      font-family: var(--font-mono);
      font-size: 13px;
      color: var(--ink);
      font-weight: 500;
    }}
    .spec-desc {{ color: var(--graphite); }}

    /* Footer */
    .footer {{
      padding: 28px 0 44px;
      font-size: 13.5px;
      color: var(--graphite);
    }}
    .footer-inner {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }}
    .footer-links {{
      display: flex;
      flex-wrap: wrap;
      gap: 20px;
    }}
    .footer-links a:hover {{ color: var(--ink); }}

    .hero-grid > *,
    .ledger-grid > *,
    .bench-head > *,
    .bench-readout > *,
    .ledger-row > *,
    .spec-row > *,
    .rig,
    .bench,
    .term-box {{
      min-width: 0;
    }}
    @media (max-width: 960px) {{
      .hero-grid, .ledger-grid {{ grid-template-columns: minmax(0, 1fr); gap: 36px; }}
      .hero h1 {{ max-width: 18ch; }}
      .ledger-intro {{ position: static; }}
      .ledger-row, .spec-row {{ grid-template-columns: minmax(0, 1fr); gap: 6px; }}
    }}
    @media (max-width: 760px) {{
      .topbar {{
        padding-top: calc(14px + env(safe-area-inset-top));
      }}
      .topbar-inner {{
        display: grid;
        grid-template-columns: 1fr auto;
        align-items: center;
        gap: 8px 12px;
        min-height: 0;
        padding-top: 4px;
      }}
      .brand {{ order: 1; padding-bottom: 12px; }}
      .topbar-actions {{ order: 2; justify-self: end; margin-bottom: 12px; }}
      .nav {{
        order: 3;
        grid-column: 1 / -1;
        margin-left: 0;
        width: 100%;
        min-width: 0;
        flex-wrap: nowrap;
        overflow-x: auto;
        white-space: nowrap;
        gap: 22px;
        padding: 12px 0 14px;
        border-top: 1px solid var(--rule);
        scrollbar-width: none;
        -webkit-overflow-scrolling: touch;
      }}
      .nav::-webkit-scrollbar {{ display: none; }}
      .nav-desktop-only,
      #guarantees,
      #semver-bench {{ display: none; }}
      .wrap {{ padding: 0 22px; }}
      .hero {{ padding: 44px 0 54px; }}
      .section {{ padding: 52px 0 56px; }}
      .footer {{ padding: 36px 0 52px; }}
      .spec-row {{ padding: 14px 0; }}
    }}
    @media (max-width: 640px) {{
      .wrap {{ padding: 0 22px; }}
      .hero {{ padding: 44px 0 54px; }}
      .hero h1 {{ font-size: clamp(1.85rem, 6.2vw, 3.55rem); line-height: 1.08; }}
      .section {{ padding: 52px 0 56px; }}
      .rig {{ padding: 16px; }}
      .rig-head {{ flex-direction: column; align-items: stretch; }}
      .rig-controls {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); width: 100%; }}
      .rig-btn {{ min-height: 40px; }}
      .presets {{
        width: 100%;
        max-width: 100%;
        min-width: 0;
        flex-wrap: nowrap;
        overflow-x: auto;
        white-space: nowrap;
        scrollbar-width: none;
        -webkit-overflow-scrolling: touch;
        padding-bottom: 2px;
      }}
      .presets::-webkit-scrollbar {{ display: none; }}
      .preset-btn {{ flex: 0 0 auto; min-height: 38px; }}
      .bench {{ padding: 16px; }}
      .bench-inputs {{ grid-template-columns: minmax(0, 1fr); }}
      .bench-readout {{ grid-template-columns: minmax(0, 1fr); gap: 12px; }}
      .field input[type="text"] {{ font-size: 16px; }}
      .install-tabs {{
        width: 100%;
        max-width: 100%;
        min-width: 0;
        flex-wrap: nowrap;
        overflow-x: auto;
        white-space: nowrap;
        scrollbar-width: none;
        -webkit-overflow-scrolling: touch;
      }}
      .install-tabs::-webkit-scrollbar {{ display: none; }}
      .install-tab {{ flex: 0 0 auto; min-height: 42px; }}
      .meta-strip {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
      }}
      .meta-strip span {{ color: var(--ink); font-weight: 500; }}
      .meta-strip strong {{
        display: block;
        margin: 0 0 2px;
        font-size: 11.5px;
        color: var(--graphite);
        font-weight: 500;
      }}
      .step-item, .readout-value, .spec-file, .ledger-row p {{ overflow-wrap: anywhere; }}
      .footer-inner {{ flex-direction: column; align-items: flex-start; gap: 12px; }}
      .footer-links {{ gap: 12px 18px; }}
    }}
    @media (max-width: 520px) {{
      .hero h1 {{ max-width: none; }}
      .hero-actions {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .hero-actions .btn {{ min-height: 44px; padding: 10px 12px; }}
      .term-head {{ flex-wrap: wrap; padding: 6px 12px; }}
      .term-body {{ padding: 0 14px; -webkit-overflow-scrolling: touch; }}
    }}
    @media (max-width: 380px) {{
      .wrap {{ padding: 0 18px; }}
      .hero-actions {{ grid-template-columns: minmax(0, 1fr); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      html {{ scroll-behavior: auto; }}
      .glitch, .glitch::before, .glitch::after, .rig-status.idle .status-dot {{ animation: none; transform: none; }}
      .glitch::before, .glitch::after {{ opacity: 0; }}
    }}
  </style>
</head>
<body>
  <div id="page-shell">
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="#">cross-platform-updater</a>
      <div class="topbar-actions">
        <button class="lang-toggle" id="lang-toggle" type="button" aria-label="Switch language">فارسی</button>
        <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Switch color theme">Light mode</button>
      </div>
      <nav class="nav" aria-label="Primary">
        <a href="#how-it-works" data-i18n="nav_how">How it works</a>
        <a class="nav-desktop-only" href="#guarantees" data-i18n="nav_guarantees">Guarantees</a>
        <a class="nav-desktop-only" href="#semver-bench" data-i18n="nav_bench">SemVer bench</a>
        <a href="#install" data-i18n="nav_install">Install</a>
        <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
      </nav>
    </div>
  </header>

  <main>
    <section class="hero" id="how-it-works">
      <div class="wrap hero-grid">
        <div>
          <h1><span id="h1-a">Updates that </span><span class="hl-verify" id="h1-verify">verify</span><span id="h1-b"> before they parse, and </span><span class="hl-rollback" id="h1-rollback">roll back</span><span id="h1-c"> when they </span><span class="glitch hl-crash" id="hero-crash" data-text="crash">crash</span><span id="h1-d">.</span></h1>
          <p class="hero-copy" data-i18n="hero_copy">
            An Agent Skill that teaches your coding agent to build a secure, cross-platform binary self-updater for desktop and CLI apps in any language, without touching your UI.
          </p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="#install" data-i18n="cta_install">Install skill</a>
            <a class="btn btn-outline" href="{REPO_URL}/blob/main/skills/cross-platform-updater/SKILL.md" target="_blank" rel="noopener" data-i18n="cta_read">Read SKILL.md</a>
          </div>
          <div class="meta-strip">
            <span><strong data-i18n="meta_version">Version</strong>v{html.escape(version)}</span>
            <span><strong data-i18n="meta_license">License</strong>{html.escape(license_name)}</span>
            <span><strong data-i18n="meta_targets">Targets</strong><span data-i18n="meta_targets_val">Windows, macOS, Linux</span></span>
          </div>
        </div>

        <div class="rig" aria-label="Interactive two-program update simulator">
          <div class="rig-head">
            <div class="rig-title" data-i18n="rig_title">Two-program update sequence</div>
            <div class="rig-controls">
              <button class="rig-btn" id="btn-healthy" type="button" data-i18n="btn_healthy">Run healthy update</button>
              <button class="rig-btn" id="btn-crash" type="button" data-i18n="btn_crash">Simulate crash</button>
            </div>
          </div>

          <div class="schematic-wrap">
          <svg class="schematic" viewBox="0 0 560 156" role="img" aria-label="Diagram connecting GitHub Releases, Main App, Standalone Updater, and backup slot">
            <rect id="n-gh" class="node-rect" x="8" y="34" width="112" height="72" rx="2"/>
            <text class="svg-title" id="svg-gh-t" x="64" y="65" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="12" font-weight="600">GitHub Releases</text>
            <text class="svg-sub" x="64" y="83" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="10">archive + .sig</text>

            <rect id="n-app" class="node-rect" x="164" y="34" width="112" height="72" rx="2"/>
            <text class="svg-title" id="svg-app-t" x="220" y="65" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="12" font-weight="600">Main App</text>
            <text class="svg-sub" x="220" y="83" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="10">Program 1</text>

            <rect id="n-upd" class="node-rect" x="320" y="34" width="112" height="72" rx="2"/>
            <text class="svg-title" id="svg-upd-t" x="376" y="65" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="12" font-weight="600">Updater</text>
            <text class="svg-sub" x="376" y="83" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="10">Program 2</text>

            <rect id="n-bak" class="node-rect" x="462" y="34" width="90" height="72" rx="2"/>
            <text class="svg-title" id="svg-bak-t" x="507" y="65" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="12" font-weight="600">Backup</text>
            <text class="svg-sub" x="507" y="83" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="10">.old slot</text>

            <line id="w-1" class="wire" x1="120" y1="70" x2="164" y2="70"/>
            <line id="w-2" class="wire" x1="276" y1="58" x2="320" y2="58"/>
            <line id="w-3" class="wire" x1="320" y1="84" x2="276" y2="84"/>
            <line id="w-4" class="wire" x1="432" y1="70" x2="462" y2="70"/>
            <path id="w-rb" class="wire" d="M 507 106 L 507 134 L 220 134 L 220 106" stroke-dasharray="4 3"/>

            <text class="svg-sub" x="142" y="61" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="9">HTTPS</text>
            <text class="svg-sub" x="298" y="49" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="9">stdin</text>
            <text class="svg-sub" x="298" y="99" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="9">PING</text>
            <text class="svg-sub" id="svg-rb-t" x="364" y="148" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="9">auto-rollback path on crash</text>
          </svg>
          </div>

          <ol class="steps" id="sim-steps">
            <li class="step-item" data-step="0"><span class="step-num">1</span><span data-i18n="step_0">Verify Ed25519 signature before parsing SHA256SUMS.txt</span></li>
            <li class="step-item" data-step="1"><span class="step-num">2</span><span data-i18n="step_1">Stream archive in 64 KB chunks with inline SHA-256 check</span></li>
            <li class="step-item" data-step="2"><span class="step-num">3</span><span data-i18n="step_2">Send 128-bit exit token over --token-stdin (never CLI argv)</span></li>
            <li class="step-item" data-step="3"><span class="step-num">4</span><span data-i18n="step_3">Replace binary atomically while keeping .old backup intact</span></li>
            <li class="step-item" data-step="4"><span class="step-num">5</span><span data-i18n="step_4">Require IPC PONG and 1.5s survival within a 10s window</span></li>
          </ol>

          <div class="rig-status idle" id="rig-status">
            <span class="status-dot" aria-hidden="true"></span>
            <span id="rig-status-text">Interactive demo: press <button class="inline-trigger" type="button" data-run="healthy">Run healthy update</button> or <button class="inline-trigger fault" type="button" data-run="crash">Simulate crash</button> to step through the handoff.</span>
          </div>

          <svg class="rig-hand-arrow" id="rig-hand-arrow" viewBox="0 0 92 372" preserveAspectRatio="xMinYMid meet" aria-hidden="true">
            <defs>
              <filter id="sketch-ink" x="-15%" y="-8%" width="130%" height="116%">
                <feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="2" seed="11" result="noise"/>
                <feDisplacementMap in="SourceGraphic" in2="noise" scale="0.65" xChannelSelector="R" yChannelSelector="G"/>
              </filter>
            </defs>
            <g filter="url(#sketch-ink)">
              <!-- Offset hand-colored marker fill (single clean cobalt, Risograph style) -->
              <path transform="translate(3, 2)"
                    d="M 8 345 C 50 335, 73 274, 73 186 C 73 98, 56 44, 31 28 L 36 14 L 8 23 L 28 45 L 27 36 C 48 52, 62 104, 62 186 C 62 268, 41 324, 6 336 Z"
                    fill="var(--cobalt)" opacity="0.82"/>
              <!-- Crisp single-pass fine-liner ink outline -->
              <path d="M 8 345 C 50 335, 73 274, 73 186 C 73 98, 56 44, 31 28 L 36 14 L 8 23 L 28 45 L 27 36 C 48 52, 62 104, 62 186 C 62 268, 41 324, 6 336 Z"
                    fill="none" stroke="var(--ink)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
          </svg>
        </div>
      </div>
    </section>

    <section class="section" id="guarantees">
      <div class="wrap ledger-grid">
        <div class="ledger-intro">
          <h2 data-i18n="guar_title">Built for systems engineers, executed by your coding agent.</h2>
          <p class="section-lead" data-i18n="guar_lead">Every invariant applies identically to the main application and the standalone updater, with unit tests covering both binaries.</p>
        </div>

        <div class="ledger-list">
          <div class="ledger-row">
            <h3 data-i18n="g1_t">Verify before parse</h3>
            <p data-i18n-html="g1_p">Checks the Ed25519 signature in <code>SHA256SUMS.txt.sig</code> against a compiled public key before reading checksums, enforcing <code>128 B</code>, <code>1 MB</code>, <code>4 MB</code>, and <code>max_asset_mb</code> streaming caps.</p>
          </div>
          <div class="ledger-row">
            <h3 data-i18n="g2_t">Zero secrets in argv</h3>
            <p data-i18n-html="g2_p">Passes the per-process 128-bit exit token through piped <code>--token-stdin</code> instead of command-line arguments, paired with a Windows Named Pipe (<code>SY/BA/IU</code> SDDL), <code>0600</code> Unix socket, or loopback TCP.</p>
          </div>
          <div class="ledger-row">
            <h3 data-i18n="g3_t">Deterministic channels</h3>
            <p data-i18n-html="g3_p">Pre-releases follow <code>vX.Y.Z-test.N</code> so testing never burns official numbers. If the first 100 releases contain no official build, <code>/releases/latest</code> is appended for both discovery and the rollback floor.</p>
          </div>
          <div class="ledger-row">
            <h3 data-i18n="g4_t">Compiled rollback floor</h3>
            <p data-i18n-html="g4_p">Stores <code>lock_rollback</code> and <code>min_rollback_version</code> in both binaries with zero disk lock files. Full 5-tuple ordering prevents an official lock from leaking onto earlier pre-releases of the same version.</p>
          </div>
          <div class="ledger-row">
            <h3 data-i18n="g5_t">Read-only first turn</h3>
            <p data-i18n="g5_p">On the first turn the agent edits no files. It inspects your repository read-only, explains the architecture in your language, asks nine project-specific questions, and waits for confirmation.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="semver-bench">
      <div class="wrap">
        <div class="bench-head">
          <div>
            <h2 data-i18n="bench_title">SemVer 2.0 and rollback bench</h2>
            <p class="section-lead" data-i18n="bench_lead">Test the exact four-rule decision matrix and 5-tuple rollback floor used by both binaries.</p>
          </div>
          <div class="presets">
            <button class="preset-btn active" type="button" data-preset="jump" data-i18n="p_jump">Pre to official jump</button>
            <button class="preset-btn" type="button" data-preset="both" data-i18n="p_both">Both channels available</button>
            <button class="preset-btn" type="button" data-preset="sha" data-i18n="p_sha">Pre-release SHA rebuild</button>
            <button class="preset-btn" type="button" data-preset="nonleak" data-i18n="p_nonleak">Official lock non-leakage</button>
          </div>
        </div>

        <div class="bench">
          <div class="bench-inputs">
            <div class="field">
              <label for="s-local" data-i18n="f_local">Local version</label>
              <input id="s-local" type="text" value="0.5.1-test.2+aaaa111">
            </div>
            <div class="field">
              <label for="s-off" data-i18n="f_off">Latest official</label>
              <input id="s-off" type="text" value="0.5.1">
            </div>
            <div class="field">
              <label for="s-pre" data-i18n="f_pre">Latest pre-release</label>
              <input id="s-pre" type="text" value="">
            </div>
            <div class="field">
              <label for="s-min" data-i18n="f_min">Compiled min_rollback_version</label>
              <input id="s-min" type="text" value="0.5.0">
            </div>
            <div class="field">
              <label for="s-lock" data-i18n="f_lock">Official Rollback-Lock stamp</label>
              <input id="s-lock" type="text" value="0.5.1">
            </div>
            <div class="field field-check">
              <label for="s-locked"><input id="s-locked" type="checkbox"> <span data-i18n="f_locked">lock_rollback enabled</span></label>
            </div>
          </div>

          <div class="bench-readout">
            <div>
              <div class="readout-label" data-i18n="r_decision">Decision result</div>
              <div class="readout-value" id="out-decision"></div>
            </div>
            <div>
              <div class="readout-label" data-i18n="r_key">Local 5-tuple order key</div>
              <div class="readout-value" id="out-key"></div>
            </div>
            <div>
              <div class="readout-label" data-i18n="r_floor">Effective rollback floor</div>
              <div class="readout-value" id="out-floor"></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="install">
      <div class="wrap">
        <h2 data-i18n="install_title">Install the skill</h2>
        <p class="section-lead" data-i18n="install_lead">Works with the open Agent Skills specification. Pick your tool and copy the command.</p>

        <div class="install-tabs" role="tablist" aria-label="Agent installation options">
          <button class="install-tab active" role="tab" aria-selected="true" data-key="npx" data-target="registry: skills.sh" data-cmd-unix="npx skills add sobhanrajabi31/cross-platform-updater-skill" data-note="Installs directly from GitHub on Windows, macOS, and Linux (requires Node.js)." data-note-fa="مستقیماً از گیت‌هاب روی ویندوز، مک و لینوکس نصب می‌شود (نیازمند Node.js).">npx skills</button>
          <button class="install-tab" role="tab" aria-selected="false" data-key="agy" data-target=".agents/skills/cross-platform-updater" data-cmd-unix="git clone {REPO_URL}.git && mkdir -p .agents/skills && cp -R cross-platform-updater-skill/skills/cross-platform-updater .agents/skills/" data-cmd-win="git clone {REPO_URL}.git; New-Item -ItemType Directory -Force .agents\\skills | Out-Null; Copy-Item -Recurse -Force cross-platform-updater-skill\\skills\\cross-platform-updater .agents\\skills\\" data-note="Workspace install path for Antigravity. Global path: ~/.gemini/config/skills/cross-platform-updater" data-note-fa="مسیر نصب پروژه برای Antigravity. مسیر سراسری: ~/.gemini/config/skills/cross-platform-updater">Antigravity</button>
          <button class="install-tab" role="tab" aria-selected="false" data-key="claude" data-target=".claude/skills/cross-platform-updater" data-cmd-unix="git clone {REPO_URL}.git && mkdir -p .claude/skills && cp -R cross-platform-updater-skill/skills/cross-platform-updater .claude/skills/" data-cmd-win="git clone {REPO_URL}.git; New-Item -ItemType Directory -Force .claude\\skills | Out-Null; Copy-Item -Recurse -Force cross-platform-updater-skill\\skills\\cross-platform-updater .claude\\skills\\" data-note="Workspace install path for Claude Code. Global path: ~/.claude/skills/cross-platform-updater" data-note-fa="مسیر نصب پروژه برای Claude Code. مسیر سراسری: ~/.claude/skills/cross-platform-updater">Claude Code</button>
          <button class="install-tab" role="tab" aria-selected="false" data-key="cursor" data-target=".cursor/skills/cross-platform-updater" data-cmd-unix="git clone {REPO_URL}.git && mkdir -p .cursor/skills && cp -R cross-platform-updater-skill/skills/cross-platform-updater .cursor/skills/" data-cmd-win="git clone {REPO_URL}.git; New-Item -ItemType Directory -Force .cursor\\skills | Out-Null; Copy-Item -Recurse -Force cross-platform-updater-skill\\skills\\cross-platform-updater .cursor\\skills\\" data-note="Workspace install path for Cursor. Global path: ~/.cursor/skills/cross-platform-updater" data-note-fa="مسیر نصب پروژه برای Cursor. مسیر سراسری: ~/.cursor/skills/cross-platform-updater">Cursor</button>
          <button class="install-tab" role="tab" aria-selected="false" data-key="codex" data-target="~/.agents/skills/cross-platform-updater" data-cmd-unix="git clone {REPO_URL}.git && mkdir -p ~/.agents/skills && cp -R cross-platform-updater-skill/skills/cross-platform-updater ~/.agents/skills/" data-cmd-win='git clone {REPO_URL}.git; New-Item -ItemType Directory -Force "$HOME\\.agents\\skills" | Out-Null; Copy-Item -Recurse -Force cross-platform-updater-skill\\skills\\cross-platform-updater "$HOME\\.agents\\skills\\"' data-note="Global open-spec install path for Codex and compatible CLI agents." data-note-fa="مسیر نصب سراسری برای Codex و ابزارهای سازگار با استاندارد باز.">Codex</button>
        </div>
        <div class="term-box">
          <div class="term-head">
            <span class="term-target" id="install-target">registry: skills.sh</span>
            <div class="term-actions">
              <div class="shell-switch" id="shell-switch" hidden role="group" aria-label="Operating system">
                <button class="shell-btn" type="button" data-os="unix">macOS / Linux</button>
                <button class="shell-btn" type="button" data-os="win">Windows</button>
              </div>
              <button class="term-copy" id="copy-btn" type="button">Copy command</button>
            </div>
          </div>
          <div class="term-body">
            <span class="term-prompt" id="term-prompt" aria-hidden="true">$</span>
            <code id="install-cmd">npx skills add sobhanrajabi31/cross-platform-updater-skill</code>
          </div>
        </div>
        <p class="install-note" id="install-note">Installs directly from GitHub on Windows, macOS, and Linux (requires Node.js).</p>

        <h3 class="spec-heading" data-i18n="spec_heading">Specification files on GitHub</h3>
        <div class="spec-table">
          {spec_rows_html}
        </div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="wrap footer-inner">
      <span data-i18n="footer_copy">Copyright 2026 {html.escape(author)}</span>
      <div class="footer-links">
        <a href="{REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener" data-i18n="ft_lic">Apache-2.0 License</a>
        <a href="{REPO_URL}/blob/main/NOTICE" target="_blank" rel="noopener">NOTICE</a>
        <a href="{REPO_URL}/blob/main/SECURITY.md" target="_blank" rel="noopener" data-i18n="ft_sec">Security Policy</a>
        <a href="{REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener" data-i18n="ft_con">Contributing</a>
        <a href="{REPO_URL}" target="_blank" rel="noopener" data-i18n="ft_repo">GitHub Repository</a>
      </div>
    </div>
  </footer>
  </div>

  <div class="crash-meter" id="crash-meter" aria-hidden="true"></div>
  <canvas class="crash-canvas" id="crash-canvas" aria-hidden="true"></canvas>
  <div class="rollback-overlay" id="rollback-overlay" hidden role="status" aria-live="polite">
    <p class="rollback-msg" data-i18n="rb_msg">Health check failed. Previous build preserved in .old.</p>
    <button class="btn btn-primary" id="rollback-btn" type="button" data-i18n="rb_btn">Roll back from .old</button>
  </div>
  <script>
    // Theme & language switchers (defaults: dark, EN unless ?lang=fa or saved)
    const themeToggle = document.getElementById('theme-toggle');
    const langToggle = document.getElementById('lang-toggle');
    let onThemeChanged = null;
    let onLangChanged = null;
    let currentLang = document.documentElement.getAttribute('lang') === 'fa' ? 'fa' : 'en';
    let lastSimState = null;

    const I18N = {{
      en: {{
        page_title: 'Cross-Platform Updater Skill',
        nav_how: 'How it works',
        nav_guarantees: 'Guarantees',
        nav_bench: 'SemVer bench',
        nav_install: 'Install',
        lang_btn: 'فارسی',
        theme_light: 'Light mode',
        theme_dark: 'Dark mode',
        h1_a: 'Updates that ', h1_verify: 'verify', h1_b: ' before they parse, and ', h1_rollback: 'roll back', h1_c: ' when they ', h1_crash: 'crash', h1_d: '.',
        hero_copy: 'An Agent Skill that teaches your coding agent to build a secure, cross-platform binary self-updater for desktop and CLI apps in any language, without touching your UI.',
        cta_install: 'Install skill',
        cta_read: 'Read SKILL.md',
        meta_version: 'Version',
        meta_license: 'License',
        meta_targets: 'Targets',
        meta_targets_val: 'Windows, macOS, Linux',
        rig_title: 'Two-program update sequence',
        btn_healthy: 'Run healthy update',
        btn_crash: 'Simulate crash',
        svg_gh: 'GitHub Releases',
        svg_app: 'Main App',
        svg_upd: 'Updater',
        svg_bak: 'Backup',
        svg_rb: 'auto-rollback path on crash',
        step_0: 'Verify Ed25519 signature before parsing SHA256SUMS.txt',
        step_1: 'Stream archive in 64 KB chunks with inline SHA-256 check',
        step_2: 'Send 128-bit exit token over --token-stdin (never CLI argv)',
        step_3: 'Replace binary atomically while keeping .old backup intact',
        step_4: 'Require IPC PONG and 1.5s survival within a 10s window',
        idle_prompt: 'Interactive demo: press <button class="inline-trigger" type="button" data-run="healthy">Run healthy update</button> or <button class="inline-trigger fault" type="button" data-run="crash">Simulate crash</button> to step through the handoff.',
        sim_msgs: [
          'Verifying Ed25519 signature of SHA256SUMS.txt.sig before parsing checksums.',
          'Streaming release archive in 64 KB chunks with inline SHA-256 verification.',
          'Passing 128-bit exit token over --token-stdin. Main App flushes and exits.',
          'Atomic binary swap complete. Previous healthy binary preserved in .old slot.',
          'IPC PING/PONG succeeded and process stayed alive for 1.5s. Update verified.',
          'Health check failed before 1.5s PONG. Killed bad build, restored .old, kept version.txt unchanged.'
        ],
        guar_title: 'Built for systems engineers, executed by your coding agent.',
        guar_lead: 'Every invariant applies identically to the main application and the standalone updater, with unit tests covering both binaries.',
        g1_t: 'Verify before parse',
        g1_p: 'Checks the Ed25519 signature in <code>SHA256SUMS.txt.sig</code> against a compiled public key before reading checksums, enforcing <code>128 B</code>, <code>1 MB</code>, <code>4 MB</code>, and <code>max_asset_mb</code> streaming caps.',
        g2_t: 'Zero secrets in argv',
        g2_p: 'Passes the per-process 128-bit exit token through piped <code>--token-stdin</code> instead of command-line arguments, paired with a Windows Named Pipe (<code>SY/BA/IU</code> SDDL), <code>0600</code> Unix socket, or loopback TCP.',
        g3_t: 'Deterministic channels',
        g3_p: 'Pre-releases follow <code>vX.Y.Z-test.N</code> so testing never burns official numbers. If the first 100 releases contain no official build, <code>/releases/latest</code> is appended for both discovery and the rollback floor.',
        g4_t: 'Compiled rollback floor',
        g4_p: 'Stores <code>lock_rollback</code> and <code>min_rollback_version</code> in both binaries with zero disk lock files. Full 5-tuple ordering prevents an official lock from leaking onto earlier pre-releases of the same version.',
        g5_t: 'Read-only first turn',
        g5_p: 'On the first turn the agent edits no files. It inspects your repository read-only, explains the architecture in your language, asks nine project-specific questions, and waits for confirmation.',
        bench_title: 'SemVer 2.0 and rollback bench',
        bench_lead: 'Test the exact four-rule decision matrix and 5-tuple rollback floor used by both binaries.',
        p_jump: 'Pre to official jump',
        p_both: 'Both channels available',
        p_sha: 'Pre-release SHA rebuild',
        p_nonleak: 'Official lock non-leakage',
        f_local: 'Local version',
        f_off: 'Latest official',
        f_pre: 'Latest pre-release',
        f_min: 'Compiled min_rollback_version',
        f_lock: 'Official Rollback-Lock stamp',
        f_locked: 'lock_rollback enabled',
        r_decision: 'Decision result',
        r_key: 'Local 5-tuple order key',
        r_floor: 'Effective rollback floor',
        install_title: 'Install the skill',
        install_lead: 'Works with the open Agent Skills specification. Pick your tool and copy the command.',
        copy_btn: 'Copy command',
        copied_btn: 'Copied',
        select_btn: 'Select command',
        spec_heading: 'Specification files on GitHub',
        footer_copy: 'Copyright 2026 {html.escape(author)}',
        ft_lic: 'Apache-2.0 License',
        ft_sec: 'Security Policy',
        ft_con: 'Contributing',
        ft_repo: 'GitHub Repository',
        rb_msg: 'Health check failed. Previous build preserved in .old.',
        rb_btn: 'Roll back from .old',
        spec_descs: {{
          'SKILL.md': 'Core workflow, read-only Phase 0 discovery gate, and invariant checklist',
          'references/architecture-and-ipc.md': 'Main App, Standalone Updater, --token-stdin, IPC options, and health-check rollback',
          'references/security-and-signing.md': 'HTTPS allowlist, redirect checks, Ed25519 verify-before-parse, size and path caps',
          'references/version-engine-and-rollback.md': 'Release discovery, ETag cache, SemVer 2.0 rules, and 5-tuple rollback floor',
          'references/platform-mechanics.md': 'Unix noexec safety, Windows copy and Defender retries, PID-reuse exit wait',
          'references/ci-release-automation.md': 'Archive signing, late macOS re-signing, and post-publish pre-release cleanup'
        }}
      }},
      fa: {{
        page_title: 'اسکیل آپدیتر کراس‌پلتفرم',
        nav_how: 'نحوه کار',
        nav_guarantees: 'تضمین‌ها',
        nav_bench: 'آزمایشگاه SemVer',
        nav_install: 'نصب',
        lang_btn: 'EN',
        theme_light: 'حالت روشن',
        theme_dark: 'حالت تاریک',
        h1_a: 'آپدیت‌هایی که قبل از اجرا ', h1_verify: 'احراز اصالت', h1_b: ' می‌شوند و ', h1_rollback: 'به حالت قبل بازمی‌گردند', h1_c: ' در صورت ', h1_crash: 'کرش', h1_d: '.',
        hero_copy: 'یک Agent Skill که به دستیار کدنویسی شما یاد می‌دهد یک آپدیتر خودکار امن و کراس‌پلتفرم برای اپلیکیشن‌های دسکتاپ و CLI در هر زبانی بسازد، بدون دست زدن به رابط کاربری.',
        cta_install: 'نصب اسکیل',
        cta_read: 'مطالعه SKILL.md',
        meta_version: 'نسخه',
        meta_license: 'لایسنس',
        meta_targets: 'پلتفرم‌ها',
        meta_targets_val: 'ویندوز، مک، لینوکس',
        rig_title: 'چرخه‌ی آپدیت دوبرنامه‌ای',
        btn_healthy: 'اجرای آپدیت سالم',
        btn_crash: 'شبیه‌سازی کرش',
        svg_gh: 'گیت‌هاب ریلیز',
        svg_app: 'اپ اصلی',
        svg_upd: 'آپدیتر',
        svg_bak: 'پشتیبان',
        svg_rb: 'مسیر بازگشت خودکار هنگام کرش',
        step_0: 'بررسی امضای Ed25519 پیش از خواندن SHA256SUMS.txt',
        step_1: 'دانلود استریم در تکه‌های ۶۴KB همراه با بررسی SHA-256',
        step_2: 'ارسال توکن ۱۲۸بیتی از طریق --token-stdin (هرگز در argv)',
        step_3: 'جایگزینی اتمیک باینری با حفظ نسخه پشتیبان .old',
        step_4: 'نیاز به پاسخ IPC PONG و بقای ۱.۵ ثانیه در بازه ۱۰ ثانیه',
        idle_prompt: 'دموی تعاملی: روی <button class="inline-trigger" type="button" data-run="healthy">اجرای آپدیت سالم</button> یا <button class="inline-trigger fault" type="button" data-run="crash">شبیه‌سازی کرش</button> کلیک کنید.',
        sim_msgs: [
          'در حال بررسی امضای Ed25519 فایل SHA256SUMS.txt.sig پیش از پارس چک‌سام‌ها.',
          'در حال دانلود استریم آرشیو در تکه‌های ۶۴KB همراه با بررسی آنلاین SHA-256.',
          'ارسال توکن خروج ۱۲۸بیتی از طریق --token-stdin؛ اپ اصلی ذخیره و بسته می‌شود.',
          'جایگزینی اتمیک انجام شد. نسخه سالم قبلی در جایگاه .old محفوظ است.',
          'پاسخ IPC PING/PONG موفق بود و برنامه ۱.۵ ثانیه پایدار ماند. آپدیت تایید شد.',
          'بررسی سلامت پیش از ۱.۵ ثانیه شکست خورد. نسخه خراب متوقف و .old بازگردانی شد.'
        ],
        guar_title: 'ساخته‌شده برای مهندسی سیستم، اجراشده توسط دستیار شما.',
        guar_lead: 'تمام اصول امنیتی به‌صورت یکسان در برنامه اصلی و آپدیتر مستقل پیاده و در هر دو باینری تست واحد می‌شوند.',
        g1_t: 'احراز اصالت قبل از خواندن',
        g1_p: 'امضای Ed25519 فایل <code>SHA256SUMS.txt.sig</code> را قبل از خواندن چک‌سام‌ها با کلید عمومی کامپایل‌شده بررسی می‌کند و سقف‌های <code>128 B</code>، <code>1 MB</code>، <code>4 MB</code> و <code>max_asset_mb</code> را اعمال می‌کند.',
        g2_t: 'صفر اطلاعات حساس در argv',
        g2_p: 'توکن ۱۲۸بیتی خروج را به‌جای آرگومان خط فرمان از طریق پایپ <code>--token-stdin</code> منتقل می‌کند و با Named Pipe ویندوز (<code>SY/BA/IU</code> SDDL)، سوکت <code>0600</code> یونیکس یا TCP محلی هماهنگ می‌شود.',
        g3_t: 'کانال‌های قطعی SemVer',
        g3_p: 'پیش‌انتشارها از الگوی <code>vX.Y.Z-test.N</code> پیروی می‌کنند تا شماره‌های رسمی نسوزند. اگر در ۱۰۰ ریلیز اول نسخه رسمی نباشد، <code>/releases/latest</code> هم برای کشف و هم برای کف rollback اضافه می‌شود.',
        g4_t: 'کف Rollback کامپایل‌شده',
        g4_p: 'مقادیر <code>lock_rollback</code> و <code>min_rollback_version</code> داخل هر دو باینری کامپایل می‌شوند (بدون فایل قفل روی دیسک). تاپل ۵تایی مانع نشت قفل نسخه رسمی به پیش‌انتشارهای همان نسخه می‌شود.',
        g5_t: 'نوبت اول فقط‌خواندنی',
        g5_p: 'دستیار در نوبت اول هیچ فایلی را تغییر نمی‌دهد؛ مخزن را می‌خواند، معماری را به زبان شما توضیح می‌دهد، ۹ سؤال تخصصی می‌پرسد و منتظر تایید می‌ماند.',
        bench_title: 'آزمایشگاه SemVer 2.0 و قفل Rollback',
        bench_lead: 'ماتریس تصمیم ۴قانونی و کف rollback مبتنی بر تاپل ۵تایی را که در هر دو باینری استفاده می‌شود امتحان کنید.',
        p_jump: 'پرش از پیش‌انتشار به رسمی',
        p_both: 'وجود هر دو کانال',
        p_sha: 'بیلد مجدد با SHA جدید',
        p_nonleak: 'عدم نشت قفل رسمی',
        f_local: 'نسخه نصب‌شده',
        f_off: 'آخرین نسخه رسمی',
        f_pre: 'آخرین پیش‌انتشار',
        f_min: 'مقدار کامپایل‌شده min_rollback_version',
        f_lock: 'برچسب Rollback-Lock نسخه رسمی',
        f_locked: 'فعال بودن lock_rollback',
        r_decision: 'نتیجه تصمیم',
        r_key: 'کلید مرتب‌سازی ۵تایی',
        r_floor: 'کف موثر Rollback',
        install_title: 'نصب اسکیل',
        install_lead: 'سازگار با استاندارد باز Agent Skills. ابزار خود را انتخاب و دستور را کپی کنید.',
        copy_btn: 'کپی دستور',
        copied_btn: 'کپی شد',
        select_btn: 'انتخاب متن',
        spec_heading: 'فایل‌های مستندات در گیت‌هاب',
        footer_copy: 'حق نشر ۲۰۲۶ {html.escape(author)}',
        ft_lic: 'لایسنس Apache-2.0',
        ft_sec: 'سیاست امنیتی',
        ft_con: 'مشارکت',
        ft_repo: 'مخزن گیت‌هاب',
        rb_msg: 'بررسی سلامت ناموفق بود. نسخه سالم قبلی در .old حفظ شده است.',
        rb_btn: 'بازگردانی از .old',
        spec_descs: {{
          'SKILL.md': 'روند اصلی، پروتکل فقط‌خواندنی فاز ۰ و چک‌لیست اصول امنیتی',
          'references/architecture-and-ipc.md': 'اپ اصلی، آپدیتر مستقل، --token-stdin، گزینه‌های IPC و بازگشت خودکار',
          'references/security-and-signing.md': 'فهرست مجاز دامنه‌ها، بررسی ریدایرکت، Ed25519 قبل از پارس و سقف حجم',
          'references/version-engine-and-rollback.md': 'کشف ریلیزها، کش ETag، قوانین SemVer 2.0 و کف rollback ۵تایی',
          'references/platform-mechanics.md': 'ایمنی noexec یونیکس، retryهای Defender ویندوز و انتظار ایمن PID',
          'references/ci-release-automation.md': 'امضای آرشیوها، امضای مجدد macOS و پاک‌سازی امن پیش‌انتشارها'
        }}
      }}
    }};

    function syncThemeLabel() {{
      const cur = document.documentElement.getAttribute('data-theme') || 'dark';
      const dict = I18N[currentLang];
      themeToggle.textContent = cur === 'dark' ? dict.theme_light : dict.theme_dark;
    }}
    themeToggle.addEventListener('click', () => {{
      const cur = document.documentElement.getAttribute('data-theme') || 'dark';
      const next = cur === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      try {{ localStorage.setItem('updater-theme', next); }} catch (e) {{}}
      syncThemeLabel();
      if (onThemeChanged) onThemeChanged();
    }});
    syncThemeLabel();

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const stepItems = Array.from(document.querySelectorAll('#sim-steps .step-item'));
    const statusEl = document.getElementById('rig-status');
    const statusTextEl = document.getElementById('rig-status-text');
    const heroCrash = document.getElementById('hero-crash');
    const btnHealthy = document.getElementById('btn-healthy');
    const btnCrash = document.getElementById('btn-crash');
    const svgIds = ['n-gh', 'n-app', 'n-upd', 'n-bak', 'w-1', 'w-2', 'w-3', 'w-4', 'w-rb'];
    let simTimer = null;

    function resetDiagram() {{
      svgIds.forEach(id => document.getElementById(id).classList.remove('active', 'ok', 'fault'));
      stepItems.forEach(el => el.classList.remove('active', 'ok', 'fault'));
    }}

    function applyFrame(frame) {{
      resetDiagram();
      frame.active.forEach(id => document.getElementById(id).classList.add('active'));
      frame.ok.forEach(id => document.getElementById(id).classList.add('ok'));
      frame.fault.forEach(id => document.getElementById(id).classList.add('fault'));
      stepItems.forEach((el, idx) => {{
        if (idx < frame.step) el.classList.add('ok');
        else if (idx === frame.step) el.classList.add(frame.stepClass);
      }});
      statusEl.classList.remove('idle', 'state-ok', 'state-fault');
      if (frame.stepClass === 'ok') statusEl.classList.add('state-ok');
      else if (frame.stepClass === 'fault') statusEl.classList.add('state-fault');
      statusTextEl.textContent = frame.msg;
    }}

    function runSequence(isCrash) {{
      if (simTimer) clearInterval(simTimer);
      const handArrow = document.getElementById('rig-hand-arrow');
      if (handArrow) handArrow.classList.add('used');
      btnHealthy.classList.toggle('active', !isCrash);
      btnCrash.classList.toggle('fault-active', isCrash);

      const msgs = I18N[currentLang].sim_msgs;
      const frames = [
        {{ step: 0, stepClass: 'active', active: ['n-gh', 'w-1', 'n-app'], ok: [], fault: [], msg: msgs[0] }},
        {{ step: 1, stepClass: 'active', active: ['w-1', 'n-app'], ok: ['n-gh'], fault: [], msg: msgs[1] }},
        {{ step: 2, stepClass: 'active', active: ['n-app', 'w-2', 'n-upd'], ok: ['n-gh'], fault: [], msg: msgs[2] }},
        {{ step: 3, stepClass: 'active', active: ['n-upd', 'w-4', 'n-bak'], ok: ['n-gh'], fault: [], msg: msgs[3] }},
        isCrash
          ? {{ step: 4, stepClass: 'fault', active: [], ok: ['n-bak'], fault: ['n-upd', 'w-3', 'n-app', 'w-rb'], msg: msgs[5] }}
          : {{ step: 4, stepClass: 'ok', active: [], ok: ['n-gh', 'n-app', 'n-upd', 'n-bak', 'w-3'], fault: [], msg: msgs[4] }}
      ];

      if (reducedMotion) {{
        applyFrame(frames[frames.length - 1]);
        return;
      }}
      let idx = 0;
      applyFrame(frames[idx]);
      simTimer = setInterval(() => {{
        idx += 1;
        if (idx >= frames.length) {{
          clearInterval(simTimer);
          simTimer = null;
          return;
        }}
        applyFrame(frames[idx]);
        if (isCrash && idx === frames.length - 1 && heroCrash) {{
          heroCrash.classList.add('burst');
          setTimeout(() => heroCrash.classList.remove('burst'), 650);
        }}
      }}, 850);
    }}

    function bindInlineTriggers() {{
      document.querySelectorAll('[data-run]').forEach(el => {{
        el.addEventListener('click', () => runSequence(el.dataset.run === 'crash'));
      }});
    }}
    btnHealthy.addEventListener('click', () => runSequence(false));
    btnCrash.addEventListener('click', () => runSequence(true));
    bindInlineTriggers();

    // Install switcher with automatic OS detection (macOS/Linux POSIX & Windows PowerShell)
    const tabs = document.querySelectorAll('.install-tab');
    const targetEl = document.getElementById('install-target');
    const cmdEl = document.getElementById('install-cmd');
    const promptEl = document.getElementById('term-prompt');
    const noteEl = document.getElementById('install-note');
    const shellSwitch = document.getElementById('shell-switch');
    const shellBtns = document.querySelectorAll('.shell-btn');
    const copyBtn = document.getElementById('copy-btn');
    let currentOs = /Win/i.test(navigator.userAgent || '') ? 'win' : 'unix';
    let activeTab = document.querySelector('.install-tab.active');

    function renderInstallCommand() {{
      if (!activeTab) return;
      const hasWin = Boolean(activeTab.dataset.cmdWin);
      shellSwitch.hidden = !hasWin;
      shellBtns.forEach(b => b.classList.toggle('active', b.dataset.os === currentOs));
      const useWin = hasWin && currentOs === 'win';
      cmdEl.textContent = useWin ? activeTab.dataset.cmdWin : activeTab.dataset.cmdUnix;
      promptEl.textContent = useWin ? 'PS>' : '$';
      targetEl.textContent = activeTab.dataset.target;
      noteEl.textContent = currentLang === 'fa' ? (activeTab.dataset.noteFa || activeTab.dataset.note) : activeTab.dataset.note;
      copyBtn.textContent = I18N[currentLang].copy_btn;
    }}

    tabs.forEach(tab => tab.addEventListener('click', () => {{
      tabs.forEach(t => {{ t.classList.remove('active'); t.setAttribute('aria-selected', 'false'); }});
      tab.classList.add('active');
      tab.setAttribute('aria-selected', 'true');
      activeTab = tab;
      renderInstallCommand();
    }}));
    shellBtns.forEach(btn => btn.addEventListener('click', () => {{
      currentOs = btn.dataset.os;
      renderInstallCommand();
    }}));
    renderInstallCommand();
    copyBtn.addEventListener('click', async () => {{
      const dict = I18N[currentLang];
      try {{
        await navigator.clipboard.writeText(cmdEl.textContent);
        copyBtn.textContent = dict.copied_btn;
        setTimeout(() => copyBtn.textContent = I18N[currentLang].copy_btn, 1400);
      }} catch {{
        copyBtn.textContent = dict.select_btn;
      }}
    }});

    function applyLanguage(lang) {{
      currentLang = lang === 'fa' ? 'fa' : 'en';
      document.documentElement.setAttribute('lang', currentLang);
      document.documentElement.setAttribute('dir', currentLang === 'fa' ? 'rtl' : 'ltr');
      try {{ localStorage.setItem('updater-lang', currentLang); }} catch (e) {{}}
      const dict = I18N[currentLang];
      document.title = dict.page_title;
      langToggle.textContent = dict.lang_btn;
      syncThemeLabel();

      document.querySelectorAll('[data-i18n]').forEach(el => {{
        const key = el.dataset.i18n;
        if (dict[key] !== undefined) el.textContent = dict[key];
      }});
      document.querySelectorAll('[data-i18n-html]').forEach(el => {{
        const key = el.dataset.i18nHtml;
        if (dict[key] !== undefined) el.innerHTML = dict[key];
      }});

      document.getElementById('h1-a').textContent = dict.h1_a;
      document.getElementById('h1-verify').textContent = dict.h1_verify;
      document.getElementById('h1-b').textContent = dict.h1_b;
      document.getElementById('h1-rollback').textContent = dict.h1_rollback;
      document.getElementById('h1-c').textContent = dict.h1_c;
      heroCrash.textContent = dict.h1_crash;
      heroCrash.dataset.text = dict.h1_crash;
      document.getElementById('h1-d').textContent = dict.h1_d;

      document.getElementById('svg-gh-t').textContent = dict.svg_gh;
      document.getElementById('svg-app-t').textContent = dict.svg_app;
      document.getElementById('svg-upd-t').textContent = dict.svg_upd;
      document.getElementById('svg-bak-t').textContent = dict.svg_bak;
      document.getElementById('svg-rb-t').textContent = dict.svg_rb;

      if (statusEl.classList.contains('idle')) {{
        statusTextEl.innerHTML = dict.idle_prompt;
        bindInlineTriggers();
      }}
      document.querySelectorAll('.spec-row').forEach(row => {{
        const file = row.querySelector('.spec-file');
        const desc = row.querySelector('.spec-desc');
        if (file && desc && dict.spec_descs[file.textContent.trim()]) {{
          desc.textContent = dict.spec_descs[file.textContent.trim()];
        }}
      }});
      renderInstallCommand();
      if (onLangChanged) onLangChanged();
    }}

    langToggle.addEventListener('click', () => {{
      applyLanguage(currentLang === 'fa' ? 'en' : 'fa');
    }});

    // SemVer 2.0 & rollback floor bench
    function parseVer(raw) {{
      const s = (raw || '').trim().replace(/^v/, '');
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
    function runBench() {{
      const local = parseVer(document.getElementById('s-local').value);
      const off = parseVer(document.getElementById('s-off').value);
      const pre = parseVer(document.getElementById('s-pre').value);
      const minV = parseVer(document.getElementById('s-min').value);
      const lockV = parseVer(document.getElementById('s-lock').value);
      const locked = document.getElementById('s-locked').checked;
      const outD = document.getElementById('out-decision');
      const outK = document.getElementById('out-key');
      const outF = document.getElementById('out-floor');
      if (!local) {{
        outD.textContent = 'Enter a valid SemVer like 0.5.1-test.2+aaaa111';
        outK.textContent = 'n/a';
        outF.textContent = 'n/a';
        return;
      }}
      let decision = 'UpToDate';
      if (off && (cmpKey({{...off, isPre: true, preNum: 0}}, {{...local, isPre: true, preNum: 0}}) > 0 || (off.major === local.major && off.minor === local.minor && off.patch === local.patch && local.isPre))) {{
        decision = (pre && cmpKey(pre, off) > 0)
          ? `BothAvailable (${{off.raw}}, ${{pre.raw}})`
          : `OfficialOnly (${{off.raw}})`;
      }} else if (pre && (cmpKey(pre, local) > 0 || (pre.isPre && local.isPre && pre.major === local.major && pre.minor === local.minor && pre.patch === local.patch && pre.preNum === local.preNum && pre.sha && local.sha && pre.sha !== local.sha))) {{
        decision = `PrereleaseAvailable (${{pre.raw}})`;
      }} else if (local.isPre && off && cmpKey(local, off) > 0) {{
        decision = `OnPrereleaseAhead (${{off.raw}})`;
      }}
      const floor = [minV, lockV].filter(Boolean).sort(cmpKey).pop() || null;
      outD.textContent = decision;
      outK.textContent = fmtKey(local);
      outF.textContent = locked
        ? 'All rollbacks omitted (lock_rollback=true)'
        : (floor ? `Blocked below ${{floor.raw}} ${{fmtKey(floor)}}` : 'No floor configured');
    }}
    ['s-local', 's-off', 's-pre', 's-min', 's-lock', 's-locked'].forEach(id => {{
      document.getElementById(id).addEventListener('input', runBench);
    }});
    const presets = {{
      jump:    ['0.5.1-test.2+aaaa111', '0.5.1', '', '0.5.0', '0.5.1', false],
      both:    ['0.5.0', '0.5.1', '0.5.2-test.1', '0.5.0', '0.5.1', false],
      sha:     ['0.5.1-test.2+aaaa111', '', '0.5.1-test.2+bbbb222', '0.5.0', '', false],
      nonleak: ['0.5.1-test.2', '', '', '0.5.0', '0.5.1', false]
    }};
    const presetBtns = document.querySelectorAll('.preset-btn');
    presetBtns.forEach(btn => btn.addEventListener('click', () => {{
      presetBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const p = presets[btn.dataset.preset];
      ['s-local', 's-off', 's-pre', 's-min', 's-lock'].forEach((id, i) => {{
        document.getElementById(id).value = p[i];
      }});
      document.getElementById('s-locked').checked = p[5];
      runBench();
    }}));
    runBench();

    // Full-viewport gravity, DOM collision & fast upward rewind on #hero-crash
    (function initCrashDisintegrate() {{
      if (reducedMotion) return;
      function isMobileOrTouch() {{
        return window.innerWidth <= 760 || window.matchMedia('(hover: none), (pointer: coarse)').matches;
      }}
      const word = document.getElementById('hero-crash');
      const canvas = document.getElementById('crash-canvas');
      if (!word || !canvas || !canvas.getContext) return;
      const ctx = canvas.getContext('2d');

      const COLLIDER_SELECTOR = '.hero-actions .btn, .meta-strip, .rig, .ledger-row, .bench, .term-box';
      const SHATTER_SELECTOR = '.hero h1, .hero-copy, .hero-actions, .meta-strip, .rig, header.topbar, .ledger-intro, .ledger-row, .bench-head, .bench, .install-tabs, .term-box, .spec-row, .footer';
      const HOLD_DURATION = 10.0;
      const METER_START = 0.0;
      const TREMOR_START = 3.0;

      const meterEl = document.getElementById('crash-meter');
      const pageShell = document.getElementById('page-shell');
      const overlayEl = document.getElementById('rollback-overlay');
      const rollbackBtn = document.getElementById('rollback-btn');

      let particles = [];
      let shatterParticles = [];
      let shatterElements = [];
      let fractureBlocks = [];
      let shockwaves = [];
      let joltUntil = 0;
      const CELL = 3;
      const GRAIN_SIZE = 2.6;
      let gridW = 1;
      let gridH = 1;
      let grid = new Int32Array(1);
      let rowHead = new Int32Array(1);
      let nextInRow = new Int32Array(1);
      let sandTopY = 99999;
      let frameParity = 0;
      let lastScrollY = window.scrollY;
      let holdStartScrollY = window.scrollY;
      let colliders = [];
      let cFault = '#F43F5E';
      let mode = 'idle'; // 'idle' | 'fall' | 'rewind' | 'crumble' | 'page-rewind'
      let fallElapsed = 0;
      let holdSeconds = 0;
      let holdTimerId = null;
      let lastHoldTs = 0;
      let crumbleElapsed = 0;
      let overlayShowAt = 1.0;
      let curX = -9999;
      let curY = -9999;
      let prevCurX = -9999;
      let prevCurY = -9999;
      let curVx = 0;
      let curVy = 0;
      let curSpeed = 0;
      let curActive = false;
      let lastMoveTs = 0;
      const R_AIR = 9.5;
      const R_SAND = 11.5;
      let overlayShown = false;
      let maxCrumbleEnd = 6.0;
      let rewindElapsed = 0;
      let rafId = null;
      let lastTs = 0;
      let vw = window.innerWidth;
      let vh = window.innerHeight;
      let dpr = 1;
      let sampledW = 0;
      let sampledH = 0;

      function clamp(v, lo, hi) {{
        return v < lo ? lo : (v > hi ? hi : v);
      }}

      function resizeCanvas() {{
        vw = window.innerWidth;
        vh = window.innerHeight;
        dpr = Math.min(window.devicePixelRatio || 1, 2);
        canvas.width = Math.ceil(vw * dpr);
        canvas.height = Math.ceil(vh * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }}

      function measureColliders(wordRect) {{
        const list = [];
        const nodes = document.querySelectorAll(COLLIDER_SELECTOR);
        for (let i = 0; i < nodes.length; i++) {{
          const r = nodes[i].getBoundingClientRect();
          if (r.width < 20 || r.height < 6) continue;
          if (r.top < wordRect.top + 8 || r.top > vh - 12 || r.bottom <= wordRect.top + 8) continue;
          list.push({{ left: r.left, right: r.right, top: r.top }});
        }}
        colliders = list;
      }}

      function sampleGlyph() {{
        resizeCanvas();
        const rect = word.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const w = Math.ceil(rect.width);
        const h = Math.ceil(rect.height);
        sampledW = w;
        sampledH = h;

        const off = document.createElement('canvas');
        off.width = w;
        off.height = h;
        const octx = off.getContext('2d');
        const cs = getComputedStyle(word);
        const text = word.textContent;
        octx.font = `${{cs.fontStyle}} ${{cs.fontWeight}} ${{cs.fontSize}} ${{cs.fontFamily}}`;
        if ('direction' in octx) octx.direction = document.documentElement.getAttribute('dir') || 'ltr';
        if ('letterSpacing' in octx && cs.letterSpacing && cs.letterSpacing !== 'normal') {{
          octx.letterSpacing = cs.letterSpacing;
        }}
        octx.textBaseline = 'alphabetic';
        octx.textAlign = 'left';
        const m = octx.measureText(text);
        const scaleX = m.width > 0 ? clamp(rect.width / m.width, 0.85, 1.15) : 1;
        const ascent = m.actualBoundingBoxAscent || h * 0.72;
        const descent = m.actualBoundingBoxDescent || h * 0.2;
        const baselineY = (h + ascent - descent) * 0.5;
        octx.fillStyle = '#FFFFFF';
        octx.save();
        octx.translate(0, baselineY);
        octx.scale(scaleX, 1);
        octx.fillText(text, 0, 0);
        octx.restore();

        const rootCs = getComputedStyle(document.documentElement);
        cFault = rootCs.getPropertyValue('--fault').trim() || '#F43F5E';

        const img = octx.getImageData(0, 0, w, h).data;
        const next = [];
        for (let y = 0; y < h; y += 1) {{
          for (let x = 0; x < w; x += 1) {{
            const a = img[(y * w + x) * 4 + 3];
            if (a > 28) {{
              const seed = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453;
              const r1 = seed - Math.floor(seed);
              const r2 = (seed * 1.7) - Math.floor(seed * 1.7);
              const normY = clamp(y / Math.max(h, 1), 0, 1);
              next.push({{
                ox: x,
                oy: y,
                a0: a / 255,
                x: rect.left + x,
                y: rect.top + y,
                vx: 0,
                vy: 0,
                alpha: a / 255,
                age: 0,
                released: false,
                fadedOut: false,
                delay: clamp((1 - normY) * 0.14 + r1 * 0.10, 0, 0.24),
                initVx: (r2 - 0.5) * 70,
                initVy: 15 + r1 * 50,
                grav: 680 + r1 * 240,
                restitution: 0.26 + r2 * 0.20,
                friction: 0.78 + r1 * 0.12,
                lifeMax: 1.6 + r2 * 0.9
              }});
            }}
          }}
        }}
        particles = next;
      }}

      function startLoop() {{
        if (!rafId) {{
          lastTs = 0;
          rafId = requestAnimationFrame(tick);
        }}
      }}

      function lockScroll() {{
        const sbw = window.innerWidth - document.documentElement.clientWidth;
        document.documentElement.style.overflow = 'hidden';
        document.body.style.overflow = 'hidden';
        if (sbw > 0) document.body.style.paddingRight = `${{sbw}}px`;
      }}

      function unlockScroll() {{
        document.documentElement.style.overflow = '';
        document.body.style.overflow = '';
        document.body.style.paddingRight = '';
      }}

      function resetTensionUI() {{
        holdSeconds = 0;
        lastHoldTs = 0;
        if (holdTimerId) {{
          clearInterval(holdTimerId);
          holdTimerId = null;
        }}
        if (meterEl) {{
          meterEl.style.opacity = '0';
          meterEl.style.transform = 'scaleX(0)';
        }}
        if (pageShell) pageShell.style.transform = '';
      }}

      function startHoldMonitor() {{
        if (holdTimerId) return;
        lastHoldTs = performance.now();
        holdTimerId = setInterval(() => {{
          if (mode !== 'fall') {{
            resetTensionUI();
            return;
          }}
          const now = performance.now();
          const dt = Math.min((now - lastHoldTs) / 1000, 0.1);
          lastHoldTs = now;
          holdSeconds += dt;

          if (meterEl && holdSeconds >= METER_START) {{
            const t = clamp((holdSeconds - METER_START) / (HOLD_DURATION - METER_START), 0, 1);
            meterEl.style.opacity = '1';
            meterEl.style.transform = `scaleX(${{t}})`;
          }}
          if (holdSeconds >= TREMOR_START) {{
            const tr = clamp((holdSeconds - TREMOR_START) / (HOLD_DURATION - TREMOR_START), 0, 1);
            const amp = 0.25 + (tr * tr) * 2.55;
            const sx = (Math.random() * 2 - 1) * amp;
            const sy = (Math.random() * 2 - 1) * (amp * 0.65);
            if (pageShell) pageShell.style.transform = `translate(${{sx.toFixed(2)}}px, ${{sy.toFixed(2)}}px)`;
          }}
          if (holdSeconds >= HOLD_DURATION) {{
            triggerPageCrumble();
          }}
        }}, 32);
      }}

      function resetGrid() {{
        gridW = Math.max(1, Math.floor(vw / CELL));
        gridH = Math.max(1, Math.floor(vh / CELL));
        grid = new Int32Array(gridW * gridH);
        grid.fill(-1);
        rowHead = new Int32Array(gridH);
        rowHead.fill(-1);
        sandTopY = vh;
      }}

      function ensureRowLinks(count) {{
        if (nextInRow.length < count) {{
          nextInRow = new Int32Array(Math.max(count + 1024, nextInRow.length * 2));
        }}
      }}

      function isBlockedByCursor(gx, gy) {{
        if (!curActive || mode !== 'crumble') return false;
        const cx = (gx + 0.5) * CELL;
        const cy = (gy + 0.5) * CELL;
        const dx = cx - curX;
        const dy = cy - curY;
        return dx * dx + dy * dy < R_SAND * R_SAND;
      }}

      function isFreeCell(gx, gy) {{
        if (gx < 0 || gx >= gridW || gy < 0 || gy >= gridH) return false;
        if (grid[gy * gridW + gx] !== -1) return false;
        return !isBlockedByCursor(gx, gy);
      }}

      function placeInGrid(p, idx, gx, gy) {{
        gx = clamp(gx, 0, gridW - 1);
        gy = clamp(gy, 0, gridH - 1);
        grid[gy * gridW + gx] = idx;
        p.gx = gx;
        p.gy = gy;
        p.x = gx * CELL;
        p.y = gy * CELL;
        p.vx = 0;
        p.vy = 0;
        p.air = false;
        p.settled = true;
        if (p.y < sandTopY) sandTopY = p.y;
      }}

      function removeFromGrid(p) {{
        if (p.gx >= 0 && p.gy >= 0 && p.gx < gridW && p.gy < gridH) {{
          grid[p.gy * gridW + p.gx] = -1;
        }}
        p.gx = -1;
        p.gy = -1;
        p.air = true;
        p.settled = false;
      }}

      function findNearestFreeCell(startGx, startGy, maxR) {{
        startGx = clamp(startGx, 0, gridW - 1);
        startGy = clamp(startGy, 0, gridH - 1);
        if (isFreeCell(startGx, startGy)) return {{ x: startGx, y: startGy }};
        for (let r = 1; r <= maxR; r++) {{
          // Search outward laterally and slightly upward so sand forms natural mounds
          for (let dx = -r; dx <= r; dx++) {{
            const tx = startGx + dx;
            const ty = startGy - Math.floor(r * 0.5);
            if (isFreeCell(tx, ty)) return {{ x: tx, y: ty }};
          }}
          for (let dy = -r; dy <= Math.min(r, 2); dy++) {{
            const ty = startGy + dy;
            if (isFreeCell(startGx - r, ty)) return {{ x: startGx - r, y: ty }};
            if (isFreeCell(startGx + r, ty)) return {{ x: startGx + r, y: ty }};
          }}
        }}
        return null;
      }}

      function prepareFractureScene() {{
        resizeCanvas();
        resetGrid();
        shatterParticles = [];
        lastScrollY = window.scrollY;
        holdStartScrollY = window.scrollY;
        const wr = word.getBoundingClientRect();
        const originX = wr.left + wr.width * 0.5;
        const originY = wr.top + wr.height * 0.5;
        const candidates = Array.from(document.querySelectorAll(SHATTER_SELECTOR));
        const visible = [];
        for (let i = 0; i < candidates.length; i++) {{
          const el = candidates[i];
          const r = el.getBoundingClientRect();
          if (r.width < 24 || r.height < 16) continue;
          const top = Math.max(r.top, 0);
          const bottom = Math.min(r.bottom, vh);
          const left = Math.max(r.left, 0);
          const right = Math.min(r.right, vw);
          const bw = right - left;
          const bh = bottom - top;
          if (bw < 24 || bh < 24 || (bh / r.height) < 0.20) continue;
          const cx = left + bw * 0.5;
          const cy = top + bh * 0.5;
          const elDist = Math.hypot(cx - originX, cy - originY);
          visible.push({{ el, r, top, bottom, left, right, bw, bh, cx, cy, elDist }});
        }}
        visible.sort((a, b) => a.elDist - b.elDist);

        fractureBlocks = [];
        for (let i = 0; i < visible.length; i++) {{
          const item = visible[i];
          const {{ r, top, bottom, left, right, bw, bh }} = item;
          const palette = pickElementPalette(item.el);
          const crackCount = clamp(Math.round((bw * bh) / 42000) + 2, 2, 4);
          const cracks = [];
          const baseFrac = clamp(0.10 + (i / Math.max(visible.length, 1)) * 0.52, 0.10, 0.65);

          for (let c = 0; c < crackCount; c++) {{
            const seed = Math.sin((i + 1) * 41.3 + (c + 1) * 97.7) * 43758.5453;
            const rs = seed - Math.floor(seed);
            const fromTop = rs < 0.55;
            let px = left + bw * (0.12 + ((c + rs * 0.7) / crackCount) * 0.76);
            let py = fromTop ? top : bottom;
            const dirY = fromTop ? 1 : -1;
            const pts = [{{ x: px, y: py }}];
            const segs = 4 + (c % 3);
            for (let s = 1; s <= segs; s++) {{
              const nSeed = Math.sin(px * 13.7 + py * 29.1 + s * 7.3) * 43758.5453;
              const nr = nSeed - Math.floor(nSeed);
              px = clamp(px + (nr - 0.5) * Math.min(bw * 0.22, 34), left, right);
              py = clamp(py + dirY * (bh / segs) * (0.55 + nr * 0.55), top, bottom);
              pts.push({{ x: px, y: py }});
            }}
            cracks.push({{ pts, startFrac: clamp(baseFrac + c * 0.05, 0.10, 0.78) }});
          }}
          fractureBlocks.push({{
            el: item.el,
            r,
            top, bottom, left, right, bw, bh,
            palette,
            cracks,
            hidden: false
          }});
        }}
      }}

      function drawCracks(progress01) {{
        const rootCs = getComputedStyle(document.documentElement);
        const cPaper = rootCs.getPropertyValue('--paper').trim() || '#09090B';
        const cRule = rootCs.getPropertyValue('--rule').trim() || '#26262A';
        for (let b = 0; b < fractureBlocks.length; b++) {{
          const blk = fractureBlocks[b];
          if (blk.hidden || blk.bw <= 0 || blk.bh <= 0) continue;
          ctx.save();
          ctx.beginPath();
          ctx.rect(blk.left, blk.top, blk.bw, blk.bh);
          ctx.clip();
          for (let c = 0; c < blk.cracks.length; c++) {{
            const cr = blk.cracks[c];
            if (progress01 <= cr.startFrac) continue;
            const lp = clamp((progress01 - cr.startFrac) / (1 - cr.startFrac), 0, 1);
            const maxSeg = lp * (cr.pts.length - 1);
            const fullSegs = Math.floor(maxSeg);
            const frac = maxSeg - fullSegs;

            ctx.beginPath();
            ctx.moveTo(cr.pts[0].x, cr.pts[0].y);
            for (let s = 1; s <= fullSegs; s++) {{
              ctx.lineTo(cr.pts[s].x, cr.pts[s].y);
            }}
            if (fullSegs < cr.pts.length - 1) {{
              const p0 = cr.pts[fullSegs];
              const p1 = cr.pts[fullSegs + 1];
              ctx.lineTo(p0.x + (p1.x - p0.x) * frac, p0.y + (p1.y - p0.y) * frac);
            }}
            ctx.strokeStyle = cPaper;
            ctx.lineWidth = 1.05;
            ctx.globalAlpha = 0.85;
            ctx.stroke();

            ctx.strokeStyle = cRule;
            ctx.lineWidth = 0.55;
            ctx.globalAlpha = 0.45;
            ctx.stroke();
          }}
          ctx.restore();
        }}
        ctx.globalAlpha = 1;
      }}

      function distToSegment(px, py, ax, ay, bx, by) {{
        const abx = bx - ax;
        const aby = by - ay;
        const lenSq = abx * abx + aby * aby;
        if (lenSq < 0.001) {{
          return {{ dist: Math.hypot(px - ax, py - ay), cx: ax, cy: ay }};
        }}
        const t = clamp(((px - ax) * abx + (py - ay) * aby) / lenSq, 0, 1);
        const cx = ax + abx * t;
        const cy = ay + aby * t;
        return {{ dist: Math.hypot(px - cx, py - cy), cx, cy }};
      }}

      function squeezeOutSide(p, radius, downPress) {{
        const dy = clamp(p.y - curY, -radius, radius);
        const halfChord = Math.sqrt(Math.max(0, radius * radius - dy * dy));
        const bias = (p.x - curX) + curVx * 0.035;
        let side = bias >= 0 ? 1 : -1;
        if (curX < radius + 12) side = 1;
        else if (curX > vw - radius - 12) side = -1;
        p.x = clamp(curX + side * (halfChord + 1.5 + Math.random() * 2.5), 2, vw - 2);
        p.y = clamp(p.y, 2, vh - 2.5);
        const pressDown = Math.max(0, curVy);
        const squeeze = downPress
          ? (70 + Math.min(pressDown * 0.40, 250) + Math.min(curSpeed * 0.14, 170))
          : (55 + Math.random() * 35);
        p.vx = clamp(p.vx * 0.25 + side * squeeze + curVx * 0.32, -980, 980);
        p.vy = clamp(-(25 + Math.random() * 48 + Math.min(pressDown * 0.16, 120)), -760, 40);
      }}

      function applyCursorPhysics(p) {{
        if (!curActive) return false;
        const minX = Math.min(prevCurX, curX) - R_SAND - 14;
        const maxX = Math.max(prevCurX, curX) + R_SAND + 14;
        const minY = Math.min(prevCurY, curY) - R_SAND - 14;
        const maxY = Math.max(prevCurY, curY) + R_SAND + 14;

        if (!p.settled) {{
          if (p.x < minX || p.x > maxX || p.y < minY || p.y > maxY) return false;
          const hit = distToSegment(p.x, p.y, prevCurX, prevCurY, curX, curY);
          if (hit.dist >= R_AIR) return false;
          const inv = hit.dist > 0.001 ? 1 / hit.dist : 0;
          const nx = hit.dist > 0.001 ? (p.x - hit.cx) * inv : (Math.random() < 0.5 ? -1 : 1);
          const ny = hit.dist > 0.001 ? (p.y - hit.cy) * inv : -1;
          const nearFloor = p.y >= sandTopY - 24 || curY + R_AIR >= vh - 6;
          if (nearFloor || (curVy > 25 && ny > 0.15)) {{
            squeezeOutSide(p, R_AIR, true);
            return true;
          }}
          p.x = clamp(hit.cx + nx * (R_AIR + 1), 2, vw - 2);
          p.y = clamp(hit.cy + ny * (R_AIR + 1), 2, vh - 2.5);
          if (curSpeed < 130) {{
            const slideDir = nx >= 0 ? 1 : -1;
            p.vx += slideDir * (55 + Math.abs(nx) * 75);
            p.vy = Math.max(p.vy * 0.25, 22);
          }} else {{
            p.vx = clamp(p.vx * 0.3 + curVx * 0.44 + nx * (45 + curSpeed * 0.12), -1150, 1150);
            p.vy = clamp(p.vy * 0.3 + curVy * 0.36 + ny * (35 + curSpeed * 0.10) - Math.min(curSpeed * 0.07, 150), -1150, 1150);
          }}
          return true;
        }}

        // Settled sandpile interaction: incompressible squeeze-out or fast flick
        if (p.x >= minX && p.x <= maxX && p.y >= minY && p.y <= maxY) {{
          const hit = distToSegment(p.x, p.y, prevCurX, prevCurY, curX, curY);
          if (hit.dist < R_SAND) {{
            removeFromGrid(p);
            const inv = hit.dist > 0.001 ? 1 / hit.dist : 0;
            const nx = hit.dist > 0.001 ? (p.x - hit.cx) * inv : (Math.random() < 0.5 ? -1 : 1);
            const ny = hit.dist > 0.001 ? (p.y - hit.cy) * inv : -1;
            const pressingDown = (curVy > 25 && ny > 0.15) || curY + R_SAND >= vh - 8;
            if (curSpeed <= 18) {{
              squeezeOutSide(p, R_SAND, false);
            }} else if (pressingDown || curSpeed < 220) {{
              squeezeOutSide(p, R_SAND, true);
            }} else {{
              p.vx = clamp(curVx * 0.55 + nx * (85 + curSpeed * 0.11) + (Math.random() - 0.5) * 100, -1100, 1100);
              p.vy = clamp(curVy * 0.45 - (95 + Math.min(curSpeed * 0.22, 420)), -1100, 600);
              p.y = clamp(p.y, 2, vh - CELL - 1);
            }}
            return true;
          }}
        }}
        return false;
      }}

      function stepBallisticGrain(p, idx, dt) {{
        p.vy += p.grav * dt;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.vx *= 0.992;
        if (p.x <= 1) {{ p.x = 1; p.vx = Math.abs(p.vx) * 0.45; }}
        if (p.x >= vw - CELL - 1) {{ p.x = vw - CELL - 1; p.vx = -Math.abs(p.vx) * 0.45; }}
        if (p.y <= 1) {{ p.y = 1; p.vy = Math.abs(p.vy) * 0.35; }}

        const gx = clamp(Math.floor(p.x / CELL), 0, gridW - 1);
        const gy = clamp(Math.floor(p.y / CELL), 0, gridH - 1);
        const hitFloor = p.y >= (gridH - 1) * CELL;
        const hitGrain = grid[gy * gridW + gx] !== -1;

        if (hitFloor || hitGrain) {{
          if (hitFloor && p.vy > 240 && !p.bounced) {{
            p.bounced = true;
            p.y = (gridH - 1) * CELL - 1;
            p.vy = -p.vy * 0.24;
            p.vx *= 0.65;
            return true;
          }}
          const cell = findNearestFreeCell(gx, hitFloor ? gridH - 1 : gy, 14);
          if (cell) {{
            placeInGrid(p, idx, cell.x, cell.y);
            return false;
          }}
          // If completely crowded under the cursor, squeeze cleanly out sideways
          if (curActive) {{
            squeezeOutSide(p, R_SAND, true);
          }} else {{
            p.y = (gridH - 1) * CELL;
            p.vx = (Math.random() - 0.5) * 40;
            p.vy = -18;
          }}
        }}
        return true;
      }}

      function stepCellularBottomUp() {{
        const n = shatterParticles.length;
        ensureRowLinks(n);
        rowHead.fill(-1);
        sandTopY = vh;

        for (let i = 0; i < n; i++) {{
          const p = shatterParticles[i];
          if (p.released && !p.air && p.gy >= 0 && p.gy < gridH) {{
            nextInRow[i] = rowHead[p.gy];
            rowHead[p.gy] = i;
            if (p.y < sandTopY) sandTopY = p.y;
          }}
        }}

        let moved = 0;
        frameParity = (frameParity + 1) & 1;
        for (let row = gridH - 2; row >= 0; row--) {{
          let i = rowHead[row];
          while (i !== -1) {{
            const next = nextInRow[i];
            const p = shatterParticles[i];
            const gx = p.gx;
            const gy = p.gy;
            if (isFreeCell(gx, gy + 1)) {{
              grid[gy * gridW + gx] = -1;
              placeInGrid(p, i, gx, gy + 1);
              moved++;
            }} else {{
              const dFirst = ((i + frameParity) & 1) === 0 ? -1 : 1;
              if (isFreeCell(gx + dFirst, gy + 1)) {{
                grid[gy * gridW + gx] = -1;
                placeInGrid(p, i, gx + dFirst, gy + 1);
                moved++;
              }} else if (isFreeCell(gx - dFirst, gy + 1)) {{
                grid[gy * gridW + gx] = -1;
                placeInGrid(p, i, gx - dFirst, gy + 1);
                moved++;
              }}
            }}
            i = next;
          }}
        }}
        return moved;
      }}

      function spawnErosionGrain(progress01) {{
        if (shatterParticles.length >= 560 || !fractureBlocks.length || progress01 < 0.16) return;
        const rate = progress01 < 0.45 ? 2 : (progress01 < 0.78 ? 4 : 7);
        for (let k = 0; k < rate; k++) {{
          if (shatterParticles.length >= 560) break;
          const blk = fractureBlocks[Math.floor(Math.random() * fractureBlocks.length)];
          if (!blk || blk.hidden) continue;
          const cr = blk.cracks[Math.floor(Math.random() * blk.cracks.length)];
          if (!cr || progress01 < cr.startFrac) continue;
          const pt = cr.pts[Math.floor(Math.random() * cr.pts.length)];
          const x = clamp(pt.x + (Math.random() - 0.5) * 14, blk.left, blk.right);
          const y = Math.random() < 0.35 ? blk.bottom : pt.y;
          const color = blk.palette[Math.floor(Math.random() * blk.palette.length)];
          shatterParticles.push({{
            hx: x,
            hy: y,
            x,
            y,
            gx: -1,
            gy: -1,
            vx: (Math.random() - 0.5) * 32,
            vy: 8 + Math.random() * 28,
            grav: 720 + Math.random() * 260,
            size: GRAIN_SIZE,
            alpha: 0.92,
            air: true,
            settled: false,
            bounced: false,
            released: true,
            delay: 0,
            color
          }});
        }}
      }}

      function pickElementPalette(el) {{
        const cs = getComputedStyle(el);
        const rootCs = getComputedStyle(document.documentElement);
        const cInk = rootCs.getPropertyValue('--ink').trim() || '#FAFAFA';
        const cGraph = rootCs.getPropertyValue('--graphite').trim() || '#A1A1AA';
        const cRule = rootCs.getPropertyValue('--rule').trim() || '#26262A';
        const cCobalt = rootCs.getPropertyValue('--cobalt').trim() || '#60A5FA';
        const cFaultLocal = rootCs.getPropertyValue('--fault').trim() || '#F43F5E';
        const cVerified = rootCs.getPropertyValue('--verified').trim() || '#22C55E';

        if (el.classList.contains('btn-primary')) return [cCobalt, cCobalt, '#FFFFFF'];
        if (el.classList.contains('term-box')) return ['#26262A', '#60A5FA', '#F4F4F5'];
        if (el.tagName === 'H1') return [cInk, cInk, cFaultLocal, cCobalt, cVerified];
        const border = cs.borderTopColor || cRule;
        const textCol = cs.color || cInk;
        const bg = cs.backgroundColor;
        const hasBg = bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
        return hasBg ? [textCol, border, bg, cGraph] : [textCol, cGraph, border];
      }}

      function triggerPageCrumble() {{
        resetTensionUI();
        lockScroll();
        resizeCanvas();
        if (!fractureBlocks.length) prepareFractureScene();

        // Refresh live bounding rects at the user's exact locked scroll offset
        const activeBlocks = [];
        let totalArea = 0;
        for (let i = 0; i < fractureBlocks.length; i++) {{
          const blk = fractureBlocks[i];
          const r = blk.el.getBoundingClientRect();
          if (r.width < 24 || r.height < 16) continue;
          const top = Math.max(r.top, 0);
          const bottom = Math.min(r.bottom, vh);
          const left = Math.max(r.left, 0);
          const right = Math.min(r.right, vw);
          const bw = right - left;
          const bh = bottom - top;
          if (bw < 24 || bh < 24 || (bh / r.height) < 0.20) continue;
          blk.left = left;
          blk.right = right;
          blk.top = top;
          blk.bottom = bottom;
          blk.bw = bw;
          blk.bh = bh;
          totalArea += bw * bh;
          activeBlocks.push(blk);
        }}

        const targetTotal = 5200;
        const nextParticles = shatterParticles;
        shatterElements = [];
        shockwaves = [];

        for (let idx = 0; idx < activeBlocks.length; idx++) {{
          const blk = activeBlocks[idx];
          const elDelay = idx * 0.5;
          const cx = blk.left + blk.bw * 0.5;
          const cy = blk.top + blk.bh * 0.5;
          blk.hidden = false;
          shatterElements.push({{ blk, el: blk.el, delay: elDelay, hidden: false, cx, cy }});

          const visArea = blk.bw * blk.bh;
          const rawCount = Math.round((visArea / Math.max(totalArea, 1)) * targetTotal);
          const maxForArea = Math.max(24, Math.round(visArea / 22));
          const count = clamp(rawCount, 24, Math.min(1150, maxForArea));
          for (let j = 0; j < count; j++) {{
            let px, py;
            if (j % 3 === 0) {{
              const edge = j % 4;
              if (edge === 0) {{ px = blk.left + Math.random() * blk.bw; py = blk.top; }}
              else if (edge === 1) {{ px = blk.left + Math.random() * blk.bw; py = blk.bottom; }}
              else if (edge === 2) {{ px = blk.left; py = blk.top + Math.random() * blk.bh; }}
              else {{ px = blk.right; py = blk.top + Math.random() * blk.bh; }}
            }} else {{
              px = blk.left + Math.random() * blk.bw;
              py = blk.top + Math.random() * blk.bh;
            }}
            const dx = px - cx;
            const dy = py - cy;
            const dist = Math.hypot(dx, dy) + 1;
            const ux = dx / dist;
            const uy = dy / dist;
            const blast = 360 + 620 / (1 + dist / 340);
            const color = blk.palette[j % blk.palette.length];
            nextParticles.push({{
              hx: px,
              hy: py,
              x: px,
              y: py,
              gx: -1,
              gy: -1,
              vx: ux * blast + (Math.random() - 0.5) * 340,
              vy: uy * blast - (160 + Math.random() * 270),
              grav: 920 + Math.random() * 440,
              size: GRAIN_SIZE,
              alpha: 1,
              delay: elDelay + Math.random() * 0.04,
              released: false,
              air: true,
              settled: false,
              bounced: false,
              color
            }});
          }}
        }}

        const lastDelay = activeBlocks.length > 0 ? (activeBlocks.length - 1) * 0.5 : 0;
        overlayShowAt = lastDelay + 0.85;
        overlayShown = false;
        maxCrumbleEnd = lastDelay + 3.2;
        shatterParticles = nextParticles;
        crumbleElapsed = 0;
        joltUntil = 0;
        mode = 'crumble';
        word.classList.add('disintegrating');
        canvas.style.opacity = '1';
        if (overlayEl) {{ overlayEl.classList.remove('visible'); overlayEl.hidden = true; }}
        startLoop();
      }}

      function triggerPageRollback() {{
        if (mode !== 'crumble') return;
        if (overlayEl) {{ overlayEl.classList.remove('visible'); overlayEl.hidden = true; }}
        grid.fill(-1);
        mode = 'page-rewind';
        rewindElapsed = 0;
        const maxY = Math.max(vh - 4, 40);
        for (let i = 0; i < shatterParticles.length; i++) {{
          const p = shatterParticles[i];
          if (p.y > maxY) p.y = maxY;
          p.x = clamp(p.x, 4, vw - 4);
          p.gx = -1;
          p.gy = -1;
          p.air = true;
          p.settled = false;
        }}
        canvas.style.opacity = '1';
        startLoop();
      }}

      function enterFall() {{
        if (isMobileOrTouch()) return;
        if (mode === 'fall' || mode === 'crumble' || mode === 'page-rewind') return;
        const rect = word.getBoundingClientRect();
        if (!particles.length || Math.abs(Math.ceil(rect.width) - sampledW) > 1 || Math.abs(Math.ceil(rect.height) - sampledH) > 1) {{
          sampleGlyph();
        }}
        measureColliders(rect);
        const fromIdle = mode === 'idle';
        if (fromIdle) {{
          prepareFractureScene();
          fallElapsed = 0;
          for (let i = 0; i < particles.length; i++) {{
            const p = particles[i];
            p.x = rect.left + p.ox;
            p.y = rect.top + p.oy;
            p.vx = 0;
            p.vy = 0;
            p.alpha = p.a0;
            p.age = 0;
            p.released = false;
            p.fadedOut = false;
          }}
        }} else {{
          // Mid-rewind interruption: keep exact current position and hand smoothly to gravity
          if (!fractureBlocks.length) prepareFractureScene();
          fallElapsed = 0.25;
          for (let i = 0; i < particles.length; i++) {{
            const p = particles[i];
            p.vx *= 0.25;
            p.vy = Math.max(p.vy * 0.15, 0);
            p.released = true;
            p.fadedOut = false;
            p.age = Math.min(p.age, p.lifeMax * 0.35);
          }}
        }}
        mode = 'fall';
        word.classList.add('disintegrating');
        canvas.style.opacity = '1';
        startHoldMonitor();
        startLoop();
      }}

      function enterRewind() {{
        if (mode !== 'fall') return;
        resetTensionUI();
        shatterParticles = [];
        grid.fill(-1);
        fractureBlocks = [];
        mode = 'rewind';
        const maxY = Math.max(vh - 6, 40);
        for (let i = 0; i < particles.length; i++) {{
          const p = particles[i];
          if (p.y > maxY) p.y = maxY;
          p.fadedOut = false;
        }}
        canvas.style.opacity = '1';
        startLoop();
      }}

      function tick(ts) {{
        if (!lastTs) lastTs = ts;
        const dt = Math.min((ts - lastTs) / 1000, 0.04);
        lastTs = ts;

        const rect = word.getBoundingClientRect();
        ctx.clearRect(0, 0, vw, vh);
        ctx.fillStyle = cFault;

        if (mode === 'fall') {{
          fallElapsed += dt;
          let alive = 0;
          for (let i = 0; i < particles.length; i++) {{
            const p = particles[i];
            if (p.fadedOut) continue;
            if (!p.released) {{
              if (fallElapsed >= p.delay) {{
                p.released = true;
                p.vx = p.initVx;
                p.vy = p.initVy;
              }} else {{
                p.x = rect.left + p.ox;
                p.y = rect.top + p.oy;
                ctx.globalAlpha = p.a0;
                ctx.fillRect(p.x, p.y, 1, 1);
                alive++;
                continue;
              }}
            }}

            const prevY = p.y;
            p.vy += p.grav * dt;
            p.x += p.vx * dt;
            p.y += p.vy * dt;
            p.age += dt;

            // Collide with visible DOM element top edges below #hero-crash
            if (p.vy > 0) {{
              for (let c = 0; c < colliders.length; c++) {{
                const col = colliders[c];
                if (p.x >= col.left && p.x <= col.right && prevY <= col.top && p.y >= col.top) {{
                  p.y = col.top - 1;
                  p.vy = -p.vy * p.restitution;
                  p.vx = p.vx * p.friction + (Math.sin(p.x * 0.37) * 28);
                  break;
                }}
              }}
            }}

            // Viewport floor bounce
            if (p.y >= vh - 2) {{
              p.y = vh - 2;
              p.vy = -p.vy * p.restitution * 0.8;
              p.vx *= p.friction;
            }}

            // Smooth fade-out after falling/bouncing
            const lifeT = p.age / p.lifeMax;
            if (lifeT >= 1) {{
              p.alpha = 0;
              p.fadedOut = true;
              continue;
            }}
            const fadeStart = 0.52;
            p.alpha = lifeT > fadeStart
              ? p.a0 * (1 - (lifeT - fadeStart) / (1 - fadeStart))
              : p.a0;

            const sz = p.released ? 1.15 : 1;
            ctx.globalAlpha = p.alpha;
            ctx.fillRect(p.x, p.y, sz, sz);
            alive++;
          }}
          const holdFrac = clamp(holdSeconds / HOLD_DURATION, 0, 1);
          drawCracks(holdFrac);
          spawnErosionGrain(holdFrac);
          for (let i = 0; i < shatterParticles.length; i++) {{
            const ep = shatterParticles[i];
            if (ep.air) stepBallisticGrain(ep, i, dt);
          }}
          stepCellularBottomUp();
          for (let i = 0; i < shatterParticles.length; i++) {{
            const ep = shatterParticles[i];
            ctx.globalAlpha = ep.alpha;
            ctx.fillStyle = ep.color;
            ctx.fillRect(ep.x, ep.y, ep.size, ep.size);
          }}
          ctx.globalAlpha = 1;
          rafId = requestAnimationFrame(tick);
        }} else if (mode === 'rewind') {{
          let settled = 0;
          const k = 1 - Math.exp(-10.5 * dt);
          const alphaK = 1 - Math.exp(-12 * dt);
          for (let i = 0; i < particles.length; i++) {{
            const p = particles[i];
            const tx = rect.left + p.ox;
            const ty = rect.top + p.oy;
            const dx = tx - p.x;
            const dy = ty - p.y;
            p.x += dx * k;
            p.y += dy * k;
            p.vx = dx * 8;
            p.vy = dy * 8;
            p.alpha += (p.a0 - p.alpha) * alphaK;
            p.age = Math.max(0, p.age - dt * 2.5);
            if (Math.abs(dx) < 0.9 && Math.abs(dy) < 0.9) {{
              p.x = tx;
              p.y = ty;
              p.alpha = p.a0;
              settled++;
            }}
            ctx.globalAlpha = p.alpha;
            ctx.fillRect(p.x, p.y, 1, 1);
          }}
          ctx.globalAlpha = 1;
          if (settled === particles.length) {{
            mode = 'idle';
            ctx.clearRect(0, 0, vw, vh);
            canvas.style.opacity = '0';
            word.classList.remove('disintegrating');
            rafId = null;
            lastTs = 0;
            return;
          }}
          rafId = requestAnimationFrame(tick);
        }} else if (mode === 'crumble') {{
          crumbleElapsed += dt;
          let hiddenCount = 0;
          for (let i = 0; i < shatterElements.length; i++) {{
            const se = shatterElements[i];
            if (!se.hidden && crumbleElapsed >= se.delay) {{
              se.hidden = true;
              se.blk.hidden = true;
              se.el.classList.add('shattered');
              shockwaves.push({{ x: se.cx, y: se.cy, age: 0, maxAge: 0.30 }});
              joltUntil = crumbleElapsed + 0.09;
            }}
            if (se.hidden) hiddenCount++;
          }}

          // Brief micro-jolt on each sequential wave detonation
          if (crumbleElapsed < joltUntil) {{
            const jx = (Math.random() * 2 - 1) * 2.5;
            const jy = (Math.random() * 2 - 1) * 1.8;
            if (pageShell) pageShell.style.transform = `translate(${{jx.toFixed(2)}}px, ${{jy.toFixed(2)}}px)`;
          }} else if (pageShell && pageShell.style.transform) {{
            pageShell.style.transform = '';
          }}

          // Draw hairline cracks on elements still awaiting their detonation turn
          drawCracks(1.0);

          // Crisp expanding shockwave ring per block detonation
          for (let s = shockwaves.length - 1; s >= 0; s--) {{
            const sw = shockwaves[s];
            sw.age += dt;
            if (sw.age >= sw.maxAge) {{
              shockwaves.splice(s, 1);
              continue;
            }}
            const rt = sw.age / sw.maxAge;
            ctx.beginPath();
            ctx.arc(sw.x, sw.y, 16 + rt * 220, 0, Math.PI * 2);
            ctx.strokeStyle = cFault;
            ctx.lineWidth = 1.2;
            ctx.globalAlpha = (1 - rt) * 0.42;
            ctx.stroke();
          }}
          ctx.globalAlpha = 1;

          if (hiddenCount === shatterElements.length && !document.body.classList.contains('void-clean')) {{
            document.body.classList.add('void-clean');
          }}
          if (hiddenCount === shatterElements.length && !overlayShown && crumbleElapsed >= overlayShowAt) {{
            overlayShown = true;
            if (overlayEl) {{
              overlayEl.hidden = false;
              requestAnimationFrame(() => overlayEl.classList.add('visible'));
            }}
          }}

      let moving = 0;
          if (performance.now() - lastMoveTs > 40) {{
            curVx *= 0.72;
            curVy *= 0.72;
            curSpeed = Math.hypot(curVx, curVy);
            if (curSpeed < 1) {{ curVx = 0; curVy = 0; curSpeed = 0; }}
          }}

          for (let i = 0; i < shatterParticles.length; i++) {{
            const p = shatterParticles[i];
            if (!p.released) {{
              if (crumbleElapsed >= p.delay) p.released = true;
              else {{ moving++; continue; }}
            }}
            if (applyCursorPhysics(p)) moving++;
            if (p.air) {{
              if (stepBallisticGrain(p, i, dt)) moving++;
            }}
          }}
          moving += stepCellularBottomUp();
          for (let i = 0; i < shatterParticles.length; i++) {{
            const p = shatterParticles[i];
            if (!p.released) continue;
            ctx.globalAlpha = p.alpha;
            ctx.fillStyle = p.color;
            ctx.fillRect(p.x, p.y, p.size, p.size);
          }}
          prevCurX = curX;
          prevCurY = curY;
          ctx.globalAlpha = 1;
          if (moving === 0 && hiddenCount === shatterElements.length && (!curActive || curSpeed < 4)) {{
            if (pageShell) pageShell.style.transform = '';
            document.body.classList.add('void-clean');
            if (overlayEl && !overlayShown) {{
              overlayShown = true;
              overlayEl.hidden = false;
              requestAnimationFrame(() => overlayEl.classList.add('visible'));
            }}
            rafId = null;
            lastTs = 0;
            return;
          }}
          rafId = requestAnimationFrame(tick);
        }} else if (mode === 'page-rewind') {{
          rewindElapsed += dt;
          let settled = 0;
          const k = 1 - Math.exp(-9.5 * dt);
          const alphaK = 1 - Math.exp(-11 * dt);
          for (let i = 0; i < shatterParticles.length; i++) {{
            const p = shatterParticles[i];
            const dx = p.hx - p.x;
            const dy = p.hy - p.y;
            p.x += dx * k;
            p.y += dy * k;
            p.alpha += (1 - p.alpha) * alphaK;
            if (Math.abs(dx) < 1.2 && Math.abs(dy) < 1.2) {{
              p.x = p.hx;
              p.y = p.hy;
              p.alpha = 1;
              settled++;
            }}
            ctx.globalAlpha = p.alpha;
            ctx.fillStyle = p.color;
            ctx.fillRect(p.x, p.y, p.size, p.size);
          }}
          ctx.globalAlpha = 1;
          if (settled >= shatterParticles.length * 0.99 || rewindElapsed > 0.85) {{
            for (let i = 0; i < shatterElements.length; i++) {{
              shatterElements[i].el.classList.remove('shattered');
            }}
            document.body.classList.remove('void-clean');
            if (pageShell) pageShell.style.transform = '';
            unlockScroll();
            word.classList.remove('disintegrating');
            shatterElements = [];
            shatterParticles = [];
            fractureBlocks = [];
            shockwaves = [];
            grid.fill(-1);
            ctx.clearRect(0, 0, vw, vh);
            canvas.style.opacity = '0';
            mode = 'idle';
            rafId = null;
            lastTs = 0;
            return;
          }}
          rafId = requestAnimationFrame(tick);
        }} else {{
          rafId = null;
          lastTs = 0;
        }}
      }}

      if (rollbackBtn) {{
        rollbackBtn.addEventListener('click', () => triggerPageRollback());
      }}
      window.addEventListener('keydown', (e) => {{
        if (mode === 'crumble' && (e.key === 'Escape' || e.key === ' ')) {{
          e.preventDefault();
          triggerPageRollback();
        }}
      }});

      window.addEventListener('pointermove', (e) => {{
        if (e.pointerType !== 'mouse' || isMobileOrTouch()) return;
        const x = e.clientX;
        const y = e.clientY;
        const now = performance.now();
        if (!curActive) {{
          prevCurX = x;
          prevCurY = y;
          curVx = 0;
          curVy = 0;
          curSpeed = 0;
        }} else {{
          const mdt = Math.max((now - lastMoveTs) / 1000, 0.008);
          const rvx = clamp((x - curX) / mdt, -2200, 2200);
          const rvy = clamp((y - curY) / mdt, -2200, 2200);
          curVx = curVx * 0.35 + rvx * 0.65;
          curVy = curVy * 0.35 + rvy * 0.65;
          curSpeed = Math.hypot(curVx, curVy);
        }}
        curX = x;
        curY = y;
        curActive = true;
        lastMoveTs = now;

        if (mode === 'crumble') {{
          if (!rafId && y >= sandTopY - R_SAND - 20) {{
            startLoop();
          }}
          return;
        }}
        const r = word.getBoundingClientRect();
        if (mode !== 'fall') {{
          if (x >= r.left - 5 && x <= r.right + 5 && y >= r.top - 5 && y <= r.bottom + 5) {{
            enterFall();
          }}
        }} else {{
          if (x < r.left - 14 || x > r.right + 14 || y < r.top - 14 || y > r.bottom + 14) {{
            enterRewind();
          }}
        }}
      }});
      document.addEventListener('mouseleave', () => {{
        curActive = false;
        curVx = 0;
        curVy = 0;
        curSpeed = 0;
        enterRewind();
      }});
      window.addEventListener('resize', () => {{
        if (isMobileOrTouch()) {{
          if (mode === 'fall' || mode === 'rewind') {{
            resetTensionUI();
            if (rafId) {{ cancelAnimationFrame(rafId); rafId = null; }}
            lastTs = 0;
            mode = 'idle';
            ctx.clearRect(0, 0, vw, vh);
            canvas.style.opacity = '0';
            word.classList.remove('disintegrating');
          }}
          return;
        }}
        if (mode === 'idle') sampleGlyph();
        else {{
          resizeCanvas();
          measureColliders(word.getBoundingClientRect());
        }}
      }});
      window.addEventListener('scroll', () => {{
        if (mode === 'fall') {{
          if (Math.abs(window.scrollY - holdStartScrollY) > 24) {{
            enterRewind();
            return;
          }}
          const dy = window.scrollY - lastScrollY;
          lastScrollY = window.scrollY;
          if (dy !== 0) {{
            for (let b = 0; b < fractureBlocks.length; b++) {{
              const blk = fractureBlocks[b];
              blk.top -= dy;
              blk.bottom -= dy;
              for (let c = 0; c < blk.cracks.length; c++) {{
                const pts = blk.cracks[c].pts;
                for (let s = 0; s < pts.length; s++) pts[s].y -= dy;
              }}
            }}
          }}
          const wr = word.getBoundingClientRect();
          if (wr.bottom < 0 || wr.top > vh) {{
            enterRewind();
            return;
          }}
          measureColliders(wr);
        }}
      }}, {{ passive: true }});
      onThemeChanged = () => {{
        const rootCs = getComputedStyle(document.documentElement);
        cFault = rootCs.getPropertyValue('--fault').trim() || '#F43F5E';
        if (mode === 'idle') sampleGlyph();
      }};
      onLangChanged = () => {{
        if (mode === 'idle') sampleGlyph();
      }};
      applyLanguage(currentLang);

      if (document.fonts && document.fonts.ready) {{
        document.fonts.ready.then(() => sampleGlyph());
      }} else {{
        sampleGlyph();
      }}
    }})();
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
    print(f"Built showcase GitHub Pages site at {out_dir} ({len(ref_files) + 1} spec links)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build GitHub Pages showcase for Cross-Platform Updater Skill")
    parser.add_argument("--out", default="_site", help="Output directory (default: _site)")
    args = parser.parse_args()
    build_site(pathlib.Path(args.out).resolve())


if __name__ == "__main__":
    main()

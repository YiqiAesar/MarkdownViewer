"""
MarkdownViewer — Typora-style Markdown reader
Tech: Python + pywebview + marked.js
"""
import sys
import os
import json
import webview
import markdown
from pathlib import Path

# ── Design tokens (Typora-inspired dark theme) ──────────
THEME = {
    "bg":             "#f8f6f3",
    "surface":        "#f0edeb",
    "card":           "#eae7e4",
    "input":          "#faf9f7",
    "border":         "#dcd8d3",
    "text":           "#2d2d38",
    "secondary":      "#6b6b78",
    "muted":          "#9b9aa5",
    "accent":         "#7b8db8",
    "accent2":        "#9aacd0",
    "green":          "#5d9a7a",
    "orange":         "#c8926a",
    "red":            "#c4717b",
    "purple":         "#9c84b8",
    "yellow":         "#c4a86a",
    "heading":        "#1f1f2a",
    "code_bg":        "#eeecf0",
    "inline_code":    "#e8e5ec",
    "blockquote_bg":  "#f0edeb",
    "blockquote_bdr": "#7b8db8",
    "table_bdr":      "#dcd8d3",
    "table_stripe":   "#f0edeb",
    "link":           "#5c6ea4",
    "scrollbar":      "#c5c1bc",
}

DARK_THEME = {
    "bg":             "#1a1b26",
    "surface":        "#1f2030",
    "card":           "#26273d",
    "input":          "#161720",
    "border":         "#323350",
    "text":           "#c9d1e0",
    "secondary":      "#8b8fa8",
    "muted":          "#5b5d78",
    "accent":         "#7b8db8",
    "accent2":        "#9aacd0",
    "green":          "#7bc49a",
    "orange":         "#d4a373",
    "red":            "#e08090",
    "purple":         "#b4a0d8",
    "yellow":         "#d4b873",
    "heading":        "#e0e4f0",
    "code_bg":        "#1e1f30",
    "inline_code":    "#2a2b40",
    "blockquote_bg":  "#1f2030",
    "blockquote_bdr": "#7b8db8",
    "table_bdr":      "#323350",
    "table_stripe":   "#1f2030",
    "link":           "#9aacd0",
    "scrollbar":      "#3a3c55",
}

CSS = f"""
:root {{
    --bg: {THEME['bg']};
    --surface: {THEME['surface']};
    --card: {THEME['card']};
    --input: {THEME['input']};
    --border: {THEME['border']};
    --text: {THEME['text']};
    --secondary: {THEME['secondary']};
    --muted: {THEME['muted']};
    --accent: {THEME['accent']};
    --accent2: {THEME['accent2']};
    --green: {THEME['green']};
    --orange: {THEME['orange']};
    --red: {THEME['red']};
    --purple: {THEME['purple']};
    --yellow: {THEME['yellow']};
    --heading: {THEME['heading']};
    --code-bg: {THEME['code_bg']};
    --inline-code: {THEME['inline_code']};
    --blockquote-bg: {THEME['blockquote_bg']};
    --blockquote-bdr: {THEME['blockquote_bdr']};
    --table-bdr: {THEME['table_bdr']};
    --table-stripe: {THEME['table_stripe']};
    --link: {THEME['link']};
    --scrollbar: {THEME['scrollbar']};
    --font-sans: "Segoe UI", "PingFang SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    --font-mono: "Cascadia Code", "JetBrains Mono", "Fira Code", "Consolas", monospace;
    --content-width: 760px;
    --line-height: 1.75;
    --content-scale: 1;
}}

html.dark {{
    --bg: {DARK_THEME['bg']};
    --surface: {DARK_THEME['surface']};
    --card: {DARK_THEME['card']};
    --input: {DARK_THEME['input']};
    --border: {DARK_THEME['border']};
    --text: {DARK_THEME['text']};
    --secondary: {DARK_THEME['secondary']};
    --muted: {DARK_THEME['muted']};
    --accent: {DARK_THEME['accent']};
    --accent2: {DARK_THEME['accent2']};
    --green: {DARK_THEME['green']};
    --orange: {DARK_THEME['orange']};
    --red: {DARK_THEME['red']};
    --purple: {DARK_THEME['purple']};
    --yellow: {DARK_THEME['yellow']};
    --heading: {DARK_THEME['heading']};
    --code-bg: {DARK_THEME['code_bg']};
    --inline-code: {DARK_THEME['inline_code']};
    --blockquote-bg: {DARK_THEME['blockquote_bg']};
    --blockquote-bdr: {DARK_THEME['blockquote_bdr']};
    --table-bdr: {DARK_THEME['table_bdr']};
    --table-stripe: {DARK_THEME['table_stripe']};
    --link: {DARK_THEME['link']};
    --scrollbar: {DARK_THEME['scrollbar']};
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

html, body {{
    height: 100%;
    font-family: var(--font-sans);
    font-size: 16px;
    line-height: var(--line-height);
    color: var(--text);
    background: var(--bg);
    overflow: hidden;
}}

/* ── Layout ─────────────────────────────────── */
#app {{
    display: flex;
    height: 100vh;
}}

/* ── Sidebar ────────────────────────────────── */
#sidebar {{
    width: 260px;
    min-width: 260px;
    background: var(--surface);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    transition: margin-left 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    z-index: 10;
}}

#sidebar.collapsed {{
    margin-left: -260px;
    min-width: 0;
    width: 0;
    border: none;
    overflow: hidden;
}}

#sidebar-header {{
    padding: 14px 14px 0;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--surface);
}}

#sidebar-tabs {{
    display: flex;
    gap: 4px;
}}

.sidebar-tab {{
    padding: 8px 16px;
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    color: var(--muted);
    font-size: 13px;
    cursor: pointer;
    transition: all 0.15s ease;
    font-weight: 500;
}}

.sidebar-tab:hover {{
    color: var(--secondary);
}}

.sidebar-tab.active {{
    color: var(--accent);
    border-bottom-color: var(--accent);
}}

#sidebar-header h2 {{
    font-size: 14px;
    font-weight: 600;
    color: var(--secondary);
    letter-spacing: 0.5px;
    text-transform: uppercase;
}}

#file-list {{
    flex: 1;
    overflow-y: auto;
    padding: 8px 0;
    background: var(--surface);
}}

.file-item {{
    padding: 9px 18px;
    cursor: pointer;
    font-size: 13px;
    color: var(--secondary);
    transition: all 0.15s ease;
    border-left: 3px solid transparent;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    display: flex;
    align-items: center;
    gap: 8px;
}}

.file-item:hover {{
    color: var(--text);
    background: var(--card);
}}

.file-item.active {{
    color: var(--text);
    background: var(--card);
    border-left-color: var(--accent);
    font-weight: 500;
}}

.file-item:focus-visible {{
    outline: 2px solid var(--accent);
    outline-offset: -2px;
}}

.file-item .icon {{
    font-size: 14px;
    opacity: 0.7;
}}

/* ── Main Content ───────────────────────────── */
#main {{
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
    background: var(--bg);
}}

/* ── Toolbar ────────────────────────────────── */
#toolbar {{
    height: 52px;
    min-height: 52px;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    padding: 0 16px;
    gap: 10px;
}}

.btn {{
    width: 38px;
    height: 38px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--secondary);
    cursor: pointer;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
}}

.btn:active {{
    transform: scale(0.94);
}}

.btn:hover {{
    background: var(--card);
    color: var(--text);
}}

.btn.active {{
    background: var(--card);
    color: var(--accent);
}}

.btn:focus-visible {{
    outline: 2px solid var(--accent);
    outline-offset: -2px;
}}

#toolbar .spacer {{
    flex: 1;
}}

#toolbar .file-name {{
    font-size: 13px;
    color: var(--secondary);
    font-weight: 500;
}}

/* ── Tab Bar ────────────────────────────────── */
#tab-bar {{
    height: 38px;
    min-height: 38px;
    background: var(--bg);
    border-bottom: 1px solid var(--border);
    display: flex;
    overflow-x: auto;
    overflow-y: hidden;
    scrollbar-width: thin;
}}

#tab-bar::-webkit-scrollbar {{
    height: 3px;
}}

#tab-bar::-webkit-scrollbar-thumb {{
    background: var(--scrollbar);
    border-radius: 2px;
}}

.tab {{
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 0 14px;
    height: 100%;
    min-width: 100px;
    max-width: 200px;
    font-size: 12px;
    color: var(--secondary);
    cursor: pointer;
    border-right: 1px solid var(--border);
    border-bottom: 2px solid transparent;
    white-space: nowrap;
    transition: all 0.15s ease;
    user-select: none;
    flex-shrink: 0;
}}

.tab:hover {{
    color: var(--text);
    background: var(--card);
}}

.tab:active {{
    background: var(--card);
}}

.tab.active {{
    color: var(--text);
    background: var(--surface);
    border-bottom-color: var(--accent);
    font-weight: 500;
}}

.tab:focus-visible {{
    outline: 2px solid var(--accent);
    outline-offset: -2px;
}}

.tab .tab-name {{
    overflow: hidden;
    text-overflow: ellipsis;
}}

.tab .tab-close {{
    width: 24px;
    height: 24px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    line-height: 1;
    color: var(--muted);
    flex-shrink: 0;
    transition: all 0.12s ease;
}}

.tab .tab-close:hover {{
    background: var(--red);
    color: #fff;
}}

.tab.dirty .tab-name::before {{
    content: "● ";
    color: var(--accent);
    font-size: 8px;
    vertical-align: middle;
}}

/* ── Reading Progress ──────────────────────── */
#progress-bar {{
    height: 3px;
    background: var(--border);
    flex-shrink: 0;
    opacity: 0;
    transition: opacity 0.2s ease;
}}

#progress-bar.active {{
    opacity: 1;
}}

#progress-fill {{
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, var(--accent), var(--accent2));
    transition: width 0.1s linear;
}}

/* ── Tab Content ────────────────────────────── */
#panels-container {{
    display: none;
    flex: 1;
    overflow: hidden;
    position: relative;
}}

.tab-panel {{
    display: none;
    position: absolute;
    inset: 0;
    overflow-y: auto;
    scroll-behavior: smooth;
    background: var(--bg);
}}

.tab-panel .content-inner {{
    background: var(--bg);
}}

.tab-panel.active {{
    display: block;
}}

.tab-panel .content-inner {{
    max-width: var(--content-width);
    margin: 0 auto;
    padding: 48px 40px 80px;
}}

/* ── Context Menu ──────────────────────────── */
.context-menu {{
    position: fixed;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.12);
    min-width: 140px;
    z-index: 500;
    display: none;
    overflow: hidden;
    padding: 4px 0;
}}

.context-menu.visible {{
    display: block;
}}

.ctx-item {{
    padding: 8px 16px;
    font-size: 13px;
    color: var(--secondary);
    cursor: pointer;
    transition: background 0.1s ease;
}}

.ctx-item:hover {{
    background: var(--card);
    color: var(--text);
}}

.ctx-sep {{
    height: 1px;
    background: var(--border);
    margin: 4px 0;
}}

/* ── Edit Mode ─────────────────────────────── */
.lineno-layer {{
    position: absolute;
    top: 0;
    left: 0;
    width: 48px;
    bottom: 0;
    overflow: hidden;
    pointer-events: none;
    font-family: var(--font-mono);
    font-size: 15px;
    line-height: 1.75;
    color: var(--muted);
    text-align: right;
    padding: 48px 8px 80px 0;
    white-space: pre;
    border-right: 1px solid var(--border);
    user-select: none;
}}
.edit-area {{
    width: 100%;
    max-width: var(--content-width);
    margin: 0 auto;
    padding: 48px 40px 80px 60px;
    font-family: var(--font-mono);
    font-size: 15px;
    line-height: 1.75;
    color: var(--text);
    background: transparent;
    border: none;
    outline: none;
    resize: none;
    min-height: 100%;
    tab-size: 4;
}}

.edit-area:focus {{
    background: rgba(123, 141, 184, 0.03);
    border-radius: 4px;
}}

/* ── Content Area (legacy, now handled by tab-panels) ── */

/* ── Empty State ────────────────────────────── */
#empty-state {{
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: var(--muted);
    background: var(--bg);
    gap: 12px;
}}

#empty-state .empty-icon {{
    font-size: 56px;
    opacity: 0.3;
    margin-bottom: 8px;
}}

#empty-state .empty-title {{
    font-size: 18px;
    font-weight: 600;
    color: var(--secondary);
}}

#empty-state .empty-hint {{
    font-size: 13px;
    color: var(--muted);
}}

#empty-state .empty-actions {{
    display: flex;
    gap: 12px;
    margin-top: 16px;
}}

#empty-state .empty-btn {{
    padding: 10px 28px;
    background: var(--accent);
    color: var(--bg);
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
}}

#empty-state .empty-btn:hover {{
    background: var(--accent2);
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(123, 141, 184, 0.25);
}}

#empty-state .empty-btn:focus-visible {{
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}}

#empty-state .empty-btn-secondary {{
    background: var(--card);
    color: var(--text);
}}

#empty-state .empty-btn-secondary:hover {{
    background: var(--border);
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
}}

/* ── Markdown Typography ────────────────────── */
.content-inner h1 {{
    font-size: 2em;
    font-weight: 700;
    color: var(--heading);
    margin: 1.2em 0 0.6em;
    padding-bottom: 0.3em;
    border-bottom: 1px solid var(--border);
    line-height: 1.3;
}}

.content-inner h2 {{
    font-size: 1.5em;
    font-weight: 600;
    color: var(--heading);
    margin: 1.2em 0 0.5em;
    line-height: 1.35;
}}

.content-inner h3 {{
    font-size: 1.25em;
    font-weight: 600;
    color: var(--heading);
    margin: 1em 0 0.4em;
    line-height: 1.4;
}}

.content-inner h4, .content-inner h5, .content-inner h6 {{
    font-size: 1.1em;
    font-weight: 600;
    color: var(--heading);
    margin: 0.8em 0 0.3em;
}}

.content-inner h1:first-child,
.content-inner h2:first-child,
.content-inner h3:first-child {{
    margin-top: 0;
}}

.content-inner p {{
    margin: 0.8em 0;
}}

.content-inner a {{
    color: var(--link);
    text-decoration: none;
    border-bottom: 1px solid transparent;
    transition: border-color 0.15s ease;
}}

.content-inner a:hover {{
    border-bottom-color: var(--link);
}}

.content-inner strong {{
    font-weight: 600;
    color: var(--heading);
}}

.content-inner em {{
    font-style: italic;
    color: var(--secondary);
}}

.content-inner del {{
    opacity: 0.5;
}}

/* ── Code ───────────────────────────────────── */
.content-inner code {{
    font-family: var(--font-mono);
    font-size: 0.88em;
    background: var(--inline-code);
    padding: 2px 6px;
    border-radius: 4px;
    color: #b4446a;
}}

.content-inner pre {{
    background: var(--code-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 18px 20px;
    margin: 1em 0;
    overflow-x: auto;
    line-height: 1.55;
    position: relative;
}}

.content-inner pre:hover .code-lang {{
    opacity: 0;
}}

.content-inner pre:hover .code-copy {{
    opacity: 1;
}}

.content-inner pre code {{
    background: none;
    padding: 0;
    font-size: 0.85em;
    color: var(--text);
    border-radius: 0;
}}

/* ── 代码块标签与复制 ─────────────────────── */
.code-lang {{
    position: absolute;
    top: 8px;
    right: 12px;
    font-size: 11px;
    color: var(--muted);
    font-family: var(--font-sans);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    pointer-events: none;
    transition: opacity 0.15s ease;
}}

.code-copy {{
    position: absolute;
    top: 6px;
    right: 8px;
    padding: 3px 10px;
    font-size: 11px;
    font-family: var(--font-sans);
    color: var(--secondary);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    cursor: pointer;
    opacity: 0;
    transition: opacity 0.15s ease;
}}

.code-copy:hover {{
    color: var(--text);
    border-color: var(--accent);
}}

.code-copy.copied {{
    color: var(--green);
    border-color: var(--green);
}}

/* ── 代码高亮（亮色主题）─────────────────────── */
.hljs-keyword    {{ color: #8250df; }}
.hljs-string     {{ color: #0a7a3c; }}
.hljs-number     {{ color: #0550ae; }}
.hljs-comment    {{ color: #6a737d; font-style: italic; }}
.hljs-function   {{ color: #8250df; }}
.hljs-title      {{ color: #8250df; }}
.hljs-params     {{ color: var(--text); }}
.hljs-built_in   {{ color: #0550ae; }}
.hljs-type       {{ color: #0550ae; }}
.hljs-literal    {{ color: #0550ae; }}
.hljs-meta       {{ color: #6a737d; }}
.hljs-attr       {{ color: #0550ae; }}
.hljs-variable   {{ color: #953800; }}
.hljs-selector-class {{ color: #0550ae; }}
.hljs-selector-tag   {{ color: #116329; }}
.hljs-name       {{ color: #116329; }}
.hljs-attribute  {{ color: #0550ae; }}
.hljs-addition   {{ color: #0a7a3c; }}
.hljs-deletion   {{ color: #c4717b; }}

html.dark .hljs-keyword    {{ color: #c4a0ff; }}
html.dark .hljs-string     {{ color: #a6e3a1; }}
html.dark .hljs-number     {{ color: #89b4fa; }}
html.dark .hljs-comment    {{ color: #6c7086; }}
html.dark .hljs-function   {{ color: #c4a0ff; }}
html.dark .hljs-title      {{ color: #c4a0ff; }}
html.dark .hljs-built_in   {{ color: #89b4fa; }}
html.dark .hljs-type       {{ color: #89b4fa; }}
html.dark .hljs-literal    {{ color: #fab387; }}
html.dark .hljs-variable   {{ color: #fab387; }}
html.dark .hljs-attr       {{ color: #89b4fa; }}
html.dark .hljs-name       {{ color: #a6e3a1; }}

.content-inner blockquote {{
    margin: 1em 0;
    padding: 14px 20px;
    background: var(--blockquote-bg);
    border-left: 4px solid var(--blockquote-bdr);
    border-radius: 0 6px 6px 0;
    color: var(--secondary);
}}

.content-inner blockquote p {{
    margin: 0.4em 0;
}}

/* ── Lists ──────────────────────────────────── */
.content-inner ul, .content-inner ol {{
    margin: 0.6em 0;
    padding-left: 1.8em;
}}

.content-inner li {{
    margin: 0.3em 0;
}}

.content-inner li > ul,
.content-inner li > ol {{
    margin: 0.2em 0;
}}

.content-inner input[type="checkbox"] {{
    margin-right: 8px;
    accent-color: var(--accent);
}}

/* ── Tables ─────────────────────────────────── */
.content-inner table {{
    width: 100%;
    border-collapse: collapse;
    margin: 1em 0;
    font-size: 0.95em;
}}

.content-inner thead {{
    background: var(--surface);
}}

.content-inner th {{
    padding: 10px 14px;
    text-align: left;
    font-weight: 600;
    color: var(--heading);
    border: 1px solid var(--table-bdr);
}}

.content-inner td {{
    padding: 8px 14px;
    border: 1px solid var(--table-bdr);
}}

.content-inner tbody tr:nth-child(even) {{
    background: var(--table-stripe);
}}

/* ── Horizontal Rule ────────────────────────── */
.content-inner hr {{
    border: none;
    height: 1px;
    background: var(--border);
    margin: 2em 0;
}}

/* ── Images ─────────────────────────────────── */
.content-inner img {{
    max-width: 100%;
    border-radius: 8px;
    margin: 1em 0;
}}

/* ── Scrollbar ──────────────────────────────── */
::-webkit-scrollbar {{
    width: 8px;
    height: 8px;
}}

::-webkit-scrollbar-track {{
    background: transparent;
}}

::-webkit-scrollbar-thumb {{
    background: var(--scrollbar);
    border-radius: 4px;
}}

::-webkit-scrollbar-thumb:hover {{
    background: var(--muted);
}}

/* ── KaTeX & Mermaid ────────────────────────── */
.math-block {{
    text-align: center;
    margin: 1.2em 0;
    overflow-x: auto;
}}

.mermaid-container {{
    text-align: center;
    margin: 1.2em 0;
    overflow-x: auto;
}}

.mermaid-container svg {{
    max-width: 100%;
    border-radius: 8px;
}}

/* ── Selection ──────────────────────────────── */
::selection {{
    background: rgba(123, 141, 184, 0.25);
    color: var(--text);
}}

html.dark ::selection {{
    background: rgba(123, 141, 184, 0.35);
}}

html.dark .search-highlight {{
    background: #b8960c;
    color: #1a1a1a;
}}

html.dark .search-highlight.current {{
    background: #d4a017;
}}

html.dark .edit-area:focus {{
    background: rgba(123, 141, 184, 0.06);
}}

/* ── Drop Zone ──────────────────────────────── */
.drop-overlay {{
    position: fixed;
    inset: 0;
    background: rgba(123, 141, 184, 0.06);
    border: 3px dashed var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 100;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.2s ease;
}}

.drop-overlay.visible {{
    opacity: 1;
    pointer-events: auto;
}}

.drop-overlay .drop-text {{
    font-size: 20px;
    font-weight: 600;
    color: var(--accent);
}}

/* ── TOC Panel ──────────────────────────────── */
#toc-panel {{
    flex: 1;
    overflow-y: auto;
    padding: 8px 0;
    background: var(--surface);
}}

.toc-item {{
    display: block;
    width: 100%;
    padding: 6px 18px;
    font-size: 13px;
    color: var(--secondary);
    cursor: pointer;
    background: none;
    border: none;
    text-align: left;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    transition: all 0.12s ease;
    border-left: 3px solid transparent;
}}

.toc-item:hover {{
    color: var(--text);
    background: var(--card);
}}

.toc-item.active {{
    color: var(--accent);
    border-left-color: var(--accent);
}}

.toc-h1 {{ padding-left: 18px; font-weight: 600; }}
.toc-h2 {{ padding-left: 32px; }}
.toc-h3 {{ padding-left: 46px; font-size: 12px; }}

/* ── Dropdown Menu ──────────────────────────── */
.toolbar-dropdown {{
    position: relative;
}}

.dropdown-menu {{
    position: absolute;
    top: 100%;
    right: 0;
    margin-top: 4px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.1);
    min-width: 160px;
    z-index: 60;
    display: none;
    overflow: hidden;
}}

.dropdown-menu.visible {{
    display: block;
}}

.dropdown-item {{
    padding: 10px 16px;
    font-size: 13px;
    color: var(--secondary);
    cursor: pointer;
    transition: background 0.1s ease;
}}

.dropdown-item:hover {{
    background: var(--card);
    color: var(--text);
}}

.dropdown-item + .dropdown-item {{
    border-top: 1px solid var(--border);
}}

/* ── Search Bar ─────────────────────────────── */
#search-bar {{
    height: 40px;
    min-height: 40px;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    display: none;
    align-items: center;
    padding: 0 12px;
    gap: 8px;
}}

#search-bar.visible {{
    display: flex;
}}

#search-input {{
    flex: 0 1 240px;
    height: 28px;
    padding: 0 10px;
    background: var(--input);
    border: 1px solid var(--border);
    border-radius: 6px;
    color: var(--text);
    font-size: 13px;
    font-family: var(--font-sans);
    outline: none;
}}

#search-input:focus {{
    border-color: var(--accent);
}}

#search-count {{
    font-size: 12px;
    color: var(--muted);
    min-width: 40px;
    text-align: center;
}}

.search-btn {{
    width: 28px;
    height: 28px;
    border: none;
    border-radius: 4px;
    background: transparent;
    color: var(--secondary);
    cursor: pointer;
    font-size: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s ease;
}}

.search-btn:hover {{
    background: var(--card);
    color: var(--text);
}}

/* 搜索高亮标记 */
.search-highlight {{
    background: #f5d76e;
    color: #1a1a1a;
    border-radius: 2px;
    padding: 0 1px;
}}

.search-highlight.current {{
    background: #e8a030;
    outline: 2px solid var(--accent);
    outline-offset: 1px;
}}

/* ── Status Bar ─────────────────────────────── */
#status-bar {{
    height: 26px;
    min-height: 26px;
    background: var(--surface);
    border-top: 1px solid var(--border);
    display: flex;
    align-items: center;
    padding: 0 14px;
    font-size: 11px;
    color: var(--muted);
    gap: 12px;
}}

.status-spacer {{
    flex: 1;
}}

#status-stats {{
    color: var(--muted);
}}

/* ── Toast ──────────────────────────────────── */
.toast {{
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%) translateY(12px);
    background: var(--surface);
    color: var(--text);
    padding: 10px 22px;
    border-radius: 8px;
    font-size: 13px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    z-index: 200;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.25s ease-out, transform 0.25s ease-out;
}}

.toast.visible {{
    opacity: 1;
    transform: translateX(-50%) translateY(0);
}}

"""

JS = r"""
// ── 最近文件 ────────────────────────────────
const MAX_RECENT = 5;

function getRecentFiles() {
    try { return JSON.parse(localStorage.getItem('mdv_recent') || '[]'); } catch(e) { return []; }
}

function addRecentFile(path, filename) {
    if (!path) return;
    let list = getRecentFiles().filter(f => f.path !== path);
    list.unshift({path, filename});
    if (list.length > MAX_RECENT) list = list.slice(0, MAX_RECENT);
    localStorage.setItem('mdv_recent', JSON.stringify(list));
    updateRecentMenu();
}

function updateRecentMenu() {
    const list = getRecentFiles();
    const dropdown = document.getElementById('dropdown-menu');
    dropdown.querySelectorAll('.recent-item').forEach(el => el.remove());
    if (list.length === 0) return;
    const aboutItem = dropdown.querySelector('[data-action="about"]');
    if (!aboutItem) return;
    const sep = document.createElement('div');
    sep.className = 'recent-item';
    sep.style.cssText = 'height:1px;background:var(--border);margin:4px 0;';
    dropdown.insertBefore(sep, aboutItem);
    list.forEach(f => {
        const item = document.createElement('div');
        item.className = 'dropdown-item recent-item';
        item.textContent = f.filename;
        item.title = f.path;
        item.addEventListener('click', async () => {
            document.getElementById('dropdown-menu').classList.remove('visible');
            try {
                const data = await pywebview.api.read_file(f.path);
                if (data && data.content) openFileInTab(data.content, data.path, data.filename);
            } catch(e) { toast('无法打开'); }
        });
        dropdown.insertBefore(item, aboutItem);
    });
}

// ── Tab 右键菜单 ─────────────────────────────
function setupTabContextMenu() {
    const menu = document.getElementById('tab-menu');
    const tabBar = document.getElementById('tab-bar');
    tabBar.addEventListener('contextmenu', (e) => {
        const tabEl = e.target.closest('.tab');
        if (!tabEl) return;
        e.preventDefault();
        menu.setAttribute('data-tab-id', tabEl.id);
        menu.style.left = e.clientX + 'px';
        menu.style.top = e.clientY + 'px';
        menu.classList.add('visible');
    });
    document.addEventListener('click', () => menu.classList.remove('visible'));
    menu.querySelectorAll('.ctx-item').forEach(item => {
        item.addEventListener('click', () => {
            const tabId = menu.getAttribute('data-tab-id');
            const action = item.dataset.action;
            menu.classList.remove('visible');
            if (action === 'close') closeTab(tabId);
            else if (action === 'close-others') {
                tabs.filter(t => t.id !== tabId).forEach(t => closeTab(t.id));
            }
            else if (action === 'close-all') {
                [...tabs].forEach(t => closeTab(t.id));
            }
            else if (action === 'copy-path') {
                const tab = tabs.find(t => t.id === tabId);
                if (tab && tab.path) {
                    navigator.clipboard.writeText(tab.path).then(() => toast('路径已复制'));
                }
            }
        });
    });
}

// ── 编辑行号 ────────────────────────────────
function updateLineNumbers(panel, textarea) {
    const lines = textarea.value.split('\n').length;
    let nums = '';
    for (let i = 1; i <= lines; i++) nums += i + '\n';
    let layer = panel.querySelector('.lineno-layer');
    if (!layer) {
        layer = document.createElement('div');
        layer.className = 'lineno-layer';
        panel.appendChild(layer);
    }
    layer.textContent = nums;
    const syncScroll = () => { layer.scrollTop = textarea.scrollTop; };
    textarea.removeEventListener('scroll', syncScroll);
    textarea.addEventListener('scroll', syncScroll);
}

// ── 自动保存草稿 ─────────────────────────────
function autoSaveDraft(tab, content) {
    if (!tab || !tab.path) return;
    localStorage.setItem('mdv_draft_' + tab.path, content);
}

function loadDraft(path) {
    try { return localStorage.getItem('mdv_draft_' + path) || null; } catch(e) { return null; }
}

function clearDraft(path) {
    localStorage.removeItem('mdv_draft_' + path);
}

// ── Tab State ─────────────────────────────────
let tabs = [];           // {id, path, filename, content, dirty, renderedHtml}
let activeTabId = null;
let tabCounter = 0;

// ── Init ──────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    setupButtons();
    setupDragDrop();
    setupKeyboard();
    setupTabBarClick();
    setupSidebarTabs();
    setupDropdown();
    setupExport();
    setupProgressBar();
    setupSearch();
    setupTabContextMenu();
    updateRecentMenu();
});

// ── Sidebar Tabs (文件 / 大纲) ────────────────
function setupSidebarTabs() {
    const fileList = document.getElementById('file-list');
    const tocPanel = document.getElementById('toc-panel');
    document.querySelectorAll('.sidebar-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.sidebar-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            if (tab.dataset.panel === 'files') {
                fileList.style.display = '';
                tocPanel.style.display = 'none';
            } else {
                fileList.style.display = 'none';
                tocPanel.style.display = '';
                buildTOC();
            }
        });
    });
}

// ── TOC 生成 ─────────────────────────────────
let tocHeadings = [];

function buildTOC() {
    const tocList = document.getElementById('toc-list');
    tocList.innerHTML = '';
    if (!activeTabId) return;

    const panel = document.getElementById('panel-' + activeTabId);
    if (!panel) return;

    const headings = panel.querySelectorAll('h1, h2, h3');
    if (headings.length === 0) {
        tocList.innerHTML = '<div style="padding:16px;color:var(--muted);font-size:13px;">无标题</div>';
        tocHeadings = [];
        return;
    }

    tocHeadings = [];

    headings.forEach((h, i) => {
        if (!h.id) h.id = 'toc-h-' + i;

        const item = document.createElement('button');
        item.className = 'toc-item toc-' + h.tagName.toLowerCase();
        item.setAttribute('data-heading', h.id);
        item.textContent = h.textContent;
        item.addEventListener('click', () => {
            h.scrollIntoView({behavior: 'smooth', block: 'start'});
        });
        tocList.appendChild(item);
        tocHeadings.push({heading: h, item: item});
    });

    updateTocHighlight(panel);
}

// 根据当前滚动位置高亮大纲对应项
function updateTocHighlight(panel) {
    if (tocHeadings.length === 0) return;

    const scrollTop = panel.scrollTop;
    const panelHeight = panel.clientHeight;
    const triggerLine = scrollTop + panelHeight * 0.25; // 离顶部 25% 为触发线

    let activeItem = null;
    for (let i = tocHeadings.length - 1; i >= 0; i--) {
        const rect = tocHeadings[i].heading.getBoundingClientRect();
        const panelRect = panel.getBoundingClientRect();
        const hPos = rect.top - panelRect.top + scrollTop;
        if (hPos <= triggerLine) {
            activeItem = tocHeadings[i].item;
            break;
        }
    }
    if (!activeItem && tocHeadings.length > 0) activeItem = tocHeadings[0].item;

    tocHeadings.forEach(t => {
        t.item.classList.toggle('active', t.item === activeItem);
    });
}

// ── 导出 ─────────────────────────────────────
function setupExport() {
    document.getElementById('btn-export').addEventListener('click', (e) => {
        e.stopPropagation();
        document.getElementById('export-menu').classList.toggle('visible');
    });

    document.getElementById('export-menu').querySelectorAll('.dropdown-item').forEach(item => {
        item.addEventListener('click', async () => {
            document.getElementById('export-menu').classList.remove('visible');
            const fmt = item.dataset.fmt;
            if (!activeTabId) { toast('没有打开的文件'); return; }
            const tab = tabs.find(t => t.id === activeTabId);
            if (!tab) return;

            if (fmt === 'html') await exportHTML(tab);
            else if (fmt === 'pdf') exportPDF(tab);
        });
    });
}

async function buildFullHTML(tab) {
    const panel = document.getElementById('panel-' + activeTabId);
    const contentInner = panel ? panel.querySelector('.content-inner') : null;
    const bodyHTML = contentInner ? contentInner.innerHTML : marked.parse(tab.content || '');

    return '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
        + '<title>' + (tab.filename || '文档') + '</title>\n'
        + '<style>\n'
        + 'body{max-width:760px;margin:48px auto;padding:0 40px 80px;'
        + 'font-family:"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;'
        + 'font-size:16px;line-height:1.75;color:#2d2d38;background:#fff}\n'
        + 'pre{background:#f5f5f5;border-radius:8px;padding:16px 20px;overflow-x:auto}\n'
        + 'code{font-family:"Cascadia Code",Consolas,monospace;font-size:0.88em}\n'
        + 'img{max-width:100%}\n'
        + 'table{border-collapse:collapse;width:100%}\n'
        + 'td,th{border:1px solid #ddd;padding:8px 12px}\n'
        + 'blockquote{border-left:4px solid #7b8db8;padding:10px 20px;background:#f0edeb;margin:1em 0}\n'
        + 'a{color:#5c6ea4}\n'
        + '</style>\n</head>\n<body>\n<div class="content-inner">\n'
        + bodyHTML + '\n</div>\n</body>\n</html>';
}

async function exportHTML(tab) {
    const html = await buildFullHTML(tab);
    const name = (tab.filename || '文档').replace(/\.[^.]+$/, '') + '.html';
    const result = await pywebview.api.save_file_dialog(name, html);
    if (result && result.success) toast('HTML 已导出');
    else if (result) toast('已取消');
}

function exportPDF(tab) {
    toast('正在打开打印对话框，请在打印机中选择"另存为 PDF"');
    setTimeout(() => window.print(), 500);
}

// ── Dropdown ─────────────────────────────────
function setupDropdown() {
    const btn = document.getElementById('btn-more');
    const menu = document.getElementById('dropdown-menu');

    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        menu.classList.toggle('visible');
    });

    document.addEventListener('click', () => {
        menu.classList.remove('visible');
        document.getElementById('export-menu').classList.remove('visible');
    });

    menu.querySelectorAll('.dropdown-item').forEach(item => {
        item.addEventListener('click', () => {
            menu.classList.remove('visible');
            const action = item.dataset.action;
            if (action === 'shortcuts') {
                const lines = [
                    'Ctrl+O    打开文件',
                    'Ctrl+N    新建文件',
                    'Ctrl+F    页内搜索',
                    'Ctrl+E    编辑当前文件',
                    'Ctrl+S    保存（编辑模式）',
                    'Ctrl+W    关闭标签页',
                    'Ctrl+Tab  切换标签页',
                    'Ctrl+1~9  跳转标签页',
                ];
                toast(lines.join('  |  '));
            } else if (action === 'about') {
                toast('MarkdownViewer — Typora 风格 Markdown 阅读器');
            }
        });
    });
}

// ── 状态栏更新 ───────────────────────────────
function updateStatusBar() {
    const pathEl = document.getElementById('status-path');
    const statsEl = document.getElementById('status-stats');
    if (!activeTabId) {
        pathEl.textContent = '';
        statsEl.textContent = '';
        return;
    }
    const tab = tabs.find(t => t.id === activeTabId);
    if (!tab) return;

    // 路径
    pathEl.textContent = tab.path || tab.filename || '';

    // 统计
    const lines = tab.content ? tab.content.split('\n').length : 0;
    const chars = tab.content ? tab.content.length : 0;
    const words = tab.content ? tab.content.replace(/[\r\n]/g, ' ').split(/\s+/).filter(Boolean).length : 0;
    statsEl.textContent = lines + ' 行  ' + words + ' 词  ' + chars + ' 字';
}

// ── Tab Management ────────────────────────────
function createTab(filename, path, content) {
    const id = 'tab-' + (++tabCounter);
    tabs.push({id, path: path || '', filename, content, dirty: false, renderedHtml: null});
    renderTabBar();
    renderTabContent(id);  // 先创建面板（否则 switchTab 找不到 DOM 元素）
    switchTab(id);           // 再激活面板
    updateUI();
    return id;
}

function closeTab(id, e) {
    if (e) e.stopPropagation();

    // 若正在编辑且有修改，提示保存
    const closingTab = tabs.find(t => t.id === id);
    if (closingTab && closingTab.isEditing && editDirty) {
        if (confirm('内容已修改，是否保存后再关闭？')) {
            saveCurrentFile();
        } else {
            exitEditMode(true); // 强制退出，丢弃修改
        }
    }

    const idx = tabs.findIndex(t => t.id === id);
    if (idx === -1) return;

    tabs.splice(idx, 1);
    const panel = document.getElementById('panel-' + id);
    if (panel) panel.remove();

    if (tabs.length === 0) {
        activeTabId = null;
    } else if (activeTabId === id) {
        // Activate nearest tab
        const next = tabs[Math.min(idx, tabs.length - 1)];
        activeTabId = next.id;
        switchTab(next.id);
    }

    renderTabBar();
    updateUI();
}

function switchTab(id) {
    // 切换标签时关闭搜索
    closeSearch();

    // 离开编辑中的标签页时退出编辑模式
    if (activeTabId && activeTabId !== id) {
        const oldTab = tabs.find(t => t.id === activeTabId);
        if (oldTab && oldTab.isEditing) exitEditMode();
    }
    activeTabId = id;

    // Update tab bar
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    const tabEl = document.getElementById(id);
    if (tabEl) tabEl.classList.add('active');

    // Update panels
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    const panel = document.getElementById('panel-' + id);
    if (panel) panel.classList.add('active');

    // Update toolbar
    const tab = tabs.find(t => t.id === id);
    if (tab) {
        document.getElementById('file-name').textContent = tab.filename || '';
    }

    updateStatusBar();

    // 如果大纲面板可见，重建 TOC
    const tocPanel = document.getElementById('toc-panel');
    if (tocPanel.style.display !== 'none') {
        buildTOC();
    }

    updateEditButton();
}

function renderTabBar() {
    const bar = document.getElementById('tab-bar');
    bar.innerHTML = tabs.map(t => {
        const isActive = t.id === activeTabId;
        const dirtyMark = t.dirty ? ' dirty' : '';
        return `<div class="tab${isActive ? ' active' : ''}${dirtyMark}" id="${t.id}" title="${t.filename}">
            <span class="tab-name">${escapeHtml(t.filename || '未命名')}</span>
            <span class="tab-close" data-close="${t.id}">x</span>
        </div>`;
    }).join('');

    // Bind events
    bar.querySelectorAll('.tab').forEach(el => {
        el.addEventListener('click', (e) => {
            if (!e.target.classList.contains('tab-close')) {
                switchTab(el.id);
            }
        });
    });
    bar.querySelectorAll('.tab-close').forEach(el => {
        el.addEventListener('click', (e) => closeTab(el.dataset.close, e));
    });

    // Middle-click to close
    bar.querySelectorAll('.tab').forEach(el => {
        el.addEventListener('auxclick', (e) => {
            if (e.button === 1) closeTab(el.id, e);
        });
    });

    // Scroll active tab into view
    const activeEl = bar.querySelector('.tab.active');
    if (activeEl) activeEl.scrollIntoView({block: 'nearest', inline: 'nearest'});
}

function renderTabContent(id) {
    const tab = tabs.find(t => t.id === id);
    if (!tab) return;

    // 内容未变且有缓存 → 直接使用缓存，跳过重复渲染
    if (tab.renderedHtml && !tab.dirty) {
        applyRenderedHtml(id, tab.renderedHtml);
        return;
    }

    const html = marked.parse(tab.content);
    tab.renderedHtml = html;
    tab.dirty = false;
    applyRenderedHtml(id, html);
}

function applyRenderedHtml(id, html) {
    let panel = document.getElementById('panel-' + id);
    if (!panel) {
        panel = document.createElement('div');
        panel.className = 'tab-panel';
        panel.id = 'panel-' + id;
        document.getElementById('panels-container').appendChild(panel);
    }

    panel.innerHTML = '<div class="content-inner">' + html + '</div>';

    // 高亮代码块 + 语言标签 + 复制按钮
    panel.querySelectorAll('pre code').forEach((block) => {
        hljs.highlightElement(block);
        enhanceCodeBlock(block);
    });

    // 外链在新窗口打开
    panel.querySelectorAll('a[href^="http"]').forEach(a => {
        a.setAttribute('target', '_blank');
        a.setAttribute('rel', 'noopener');
    });

    // KaTeX 数学公式渲染
    renderMath(panel);

    // Mermaid 图表渲染
    renderMermaid(panel);
}

function setupTabBarClick() {
    document.getElementById('tab-bar').addEventListener('click', (e) => {
        // Handled by per-element bindings in renderTabBar
    });
}

// ── UI Helpers ────────────────────────────────
function updateUI() {
    const empty = document.getElementById('empty-state');
    const panels = document.getElementById('panels-container');
    const fileName = document.getElementById('file-name');

    if (tabs.length === 0) {
        empty.style.display = 'flex';
        panels.style.display = 'none';
        fileName.textContent = '';
        document.getElementById('status-path').textContent = '';
        document.getElementById('status-stats').textContent = '';
    } else {
        empty.style.display = 'none';
        panels.style.display = 'flex';
        const active = tabs.find(t => t.id === activeTabId);
        if (active) fileName.textContent = active.filename;
    }
    updateEditButton();
}

function openFileInTab(content, path, filename) {
    const existing = tabs.find(t => t.path === path && path);
    if (existing) {
        switchTab(existing.id);
        return;
    }
    // 检查草稿
    if (path) {
        const draft = loadDraft(path);
        if (draft && draft !== content) {
            if (confirm('检测到未保存的编辑草稿，是否恢复？')) {
                content = draft;
            }
        }
    }
    createTab(filename, path, content);
    if (path) addRecentFile(path, filename);
}

// 由 Python CLI 调用：通过 API 逐个读取文件，避免 evaluate_js 传大内容被截断
async function loadFilesFromCLI(paths) {
    if (!paths || paths.length === 0) return;
    for (const p of paths) {
        try {
            const data = await pywebview.api.read_file(p);
            if (data && data.content) {
                openFileInTab(data.content, data.path, data.filename);
            }
        } catch(e) {
            toast('无法加载: ' + p);
        }
    }
}

function reloadActiveTab() {
    if (!activeTabId) return;
    const tab = tabs.find(t => t.id === activeTabId);
    if (!tab || !tab.path) return;

    pywebview.api.read_file(tab.path).then(data => {
        if (data) {
            tab.content = data.content;
            tab.dirty = true;  // 标记为脏，强制在 renderTabContent 中重新渲染
            tab.renderedHtml = null;  // 清除缓存
            renderTabContent(activeTabId);
            renderTabBar();
        }
    });
}

// ── 新建文件 ────────────────────────────────
async function newFile() {
    try {
        const result = await pywebview.api.new_file();
        if (!result || !result.success) {
            // 用户取消了对话框（result.cancelled === true），静默返回
            return;
        }
        // 成功创建文件：在标签页中打开并直接进入编辑模式
        createTab(result.filename, result.path, '# 未命名\n\n');
        // createTab 内部已调用 switchTab，此时 activeTabId 指向新标签
        // 由于 tab.path 已存在，enterEditMode 的路径检查会通过
        setTimeout(() => enterEditMode(), 100);
        toast('新建文件: ' + result.filename);
    } catch (e) {
        toast('新建文件失败: ' + e);
    }
}

// ── Buttons ───────────────────────────────────
function setupButtons() {
    // 空状态"打开文件"按钮 → 触发相同打开逻辑
    document.getElementById('empty-open-btn').addEventListener('click', () => {
        document.getElementById('btn-open').click();
    });

    // 空状态"新建文件"按钮
    document.getElementById('empty-new-btn').addEventListener('click', () => {
        newFile();
    });

    document.getElementById('btn-open').addEventListener('click', async () => {
        try {
            const paths = await window.pywebview.api.open_files();
            if (paths && Array.isArray(paths)) {
                for (const p of paths) {
                    try {
                        const data = await pywebview.api.read_file(p);
                        if (data && data.content) {
                            openFileInTab(data.content, data.path, data.filename);
                        }
                    } catch(e) { toast('读取失败: ' + p); }
                }
            }
        } catch(e) { toast('打开文件失败: ' + e); }
    });

    // 新建文件按钮
    document.getElementById('btn-new').addEventListener('click', () => {
        newFile();
    });

    document.getElementById('btn-files').addEventListener('click', async () => {
        try {
            const files = await window.pywebview.api.open_folder();
            renderFileList(files);
        } catch(e) { toast('打开文件夹失败: ' + e); }
    });

    // 编辑 / 保存按钮
    document.getElementById('btn-edit').addEventListener('click', () => {
        enterEditMode();
    });

    document.getElementById('btn-save').addEventListener('click', () => {
        saveCurrentFile();
    });

    // 主题切换
    document.getElementById('btn-theme').addEventListener('click', () => {
        const html = document.documentElement;
        const isDark = html.classList.toggle('dark');
        document.getElementById('btn-theme').textContent = isDark ? '☀' : '🌙';
    });
}

// ── Keyboard shortcuts ────────────────────────
let contentScale = 1;

function setupKeyboard() {
    document.addEventListener('keydown', (e) => {
        // 字体缩放 Ctrl+ / Ctrl- / Ctrl+0
        if (e.ctrlKey && (e.key === '=' || e.key === '+')) {
            e.preventDefault();
            contentScale = Math.min(2.5, contentScale + 0.1);
            applyContentScale();
        }
        if (e.ctrlKey && e.key === '-') {
            e.preventDefault();
            contentScale = Math.max(0.6, contentScale - 0.1);
            applyContentScale();
        }
        if (e.ctrlKey && e.key === '0') {
            e.preventDefault();
            contentScale = 1;
            applyContentScale();
        }
        if (e.ctrlKey && e.key === 'f') {
            e.preventDefault();
            openSearch();
        }
        if (e.ctrlKey && e.key === 'o') {
            e.preventDefault();
            document.getElementById('btn-open').click();
        }
        if (e.ctrlKey && e.key === 'n') {
            e.preventDefault();
            newFile();
        }
        if (e.ctrlKey && e.key === 'e') {
            e.preventDefault();
            enterEditMode();
        }
        if (e.ctrlKey && e.key === 's') {
            e.preventDefault();
            const tab = tabs.find(t => t.id === activeTabId);
            if (tab && tab.isEditing) saveCurrentFile();
        }
        if (e.key === 'Escape') {
            const tab = tabs.find(t => t.id === activeTabId);
            if (tab && tab.isEditing) exitEditMode(false);
        }
        if (e.ctrlKey && e.key === 'w') {
            e.preventDefault();
            if (activeTabId) closeTab(activeTabId);
        }
        if (e.ctrlKey && e.key === 'Tab') {
            e.preventDefault();
            if (tabs.length < 2) return;
            const idx = tabs.findIndex(t => t.id === activeTabId);
            const next = e.shiftKey
                ? (idx - 1 + tabs.length) % tabs.length
                : (idx + 1) % tabs.length;
            switchTab(tabs[next].id);
        }
        if (e.ctrlKey && (e.key >= '1' && e.key <= '9')) {
            e.preventDefault();
            const n = parseInt(e.key) - 1;
            if (n < tabs.length) switchTab(tabs[n].id);
        }
    });
}

// ── Drag & Drop ───────────────────────────────
function setupDragDrop() {
    const overlay = document.getElementById('drop-overlay');
    let dragCounter = 0;

    document.addEventListener('dragenter', (e) => {
        e.preventDefault();
        dragCounter++;
        if (dragCounter === 1) overlay.classList.add('visible');
    });

    document.addEventListener('dragleave', (e) => {
        dragCounter--;
        if (dragCounter === 0) overlay.classList.remove('visible');
    });

    document.addEventListener('dragover', (e) => { e.preventDefault(); });

    document.addEventListener('drop', (e) => {
        e.preventDefault();
        dragCounter = 0;
        overlay.classList.remove('visible');

        const dt = e.dataTransfer;
        const files = dt ? Array.from(dt.files) : [];
        const mdFiles = files.filter(f =>
            f.name.endsWith('.md') || f.name.endsWith('.markdown'));

        if (mdFiles.length === 0 && files.length > 0) {
            toast('请拖入 .md 文件');
            return;
        }

        // WebView2 安全限制：拖入的文件无法获取完整路径，
        // 但可以通过 FileReader 读取内容直接渲染。
        // 如需刷新功能，请用 Ctrl+O 打开文件。
        for (const file of mdFiles) {
            const reader = new FileReader();
            reader.onload = (ev) => {
                openFileInTab(ev.target.result, '', file.name);
            };
            reader.onerror = () => {
                toast('读取文件失败: ' + file.name);
            };
            reader.readAsText(file, 'UTF-8');
        }
    });
}

// ── Sidebar File List ─────────────────────────
function renderFileList(files) {
    const list = document.getElementById('file-list');
    list.innerHTML = '';

    if (!files || files.length === 0) {
        list.innerHTML = '<div style="padding:16px;color:var(--muted);font-size:13px;">没有找到 .md 文件</div>';
        return;
    }

    files.forEach((f, i) => {
        const item = document.createElement('div');
        item.className = 'file-item';
        item.innerHTML = `<span class="icon">📄</span>${f.name}`;

        // Highlight if file is already open in a tab
        if (tabs.some(t => t.path === f.path)) {
            item.style.color = 'var(--accent)';
        }

        item.addEventListener('click', async () => {
            try {
                const data = await window.pywebview.api.read_file(f.path);
                if (data) {
                    openFileInTab(data.content, data.path, data.filename);
                    document.querySelectorAll('.file-item').forEach(el => el.classList.remove('active'));
                    item.classList.add('active');
                }
            } catch(e) { toast('读取文件失败'); }
        });
        list.appendChild(item);
    });

    document.getElementById('sidebar').classList.remove('collapsed');
}

// ── Toast ─────────────────────────────────────
function toast(msg) {
    const el = document.getElementById('toast');
    el.textContent = msg;
    el.classList.add('visible');
    setTimeout(() => el.classList.remove('visible'), 2500);
}

// ── 页内搜索 ────────────────────────────────
let searchResults = [];
let searchIndex = -1;

function setupSearch() {
    const input = document.getElementById('search-input');
    const bar = document.getElementById('search-bar');

    input.addEventListener('input', () => {
        const query = input.value.trim();
        if (query.length > 0) {
            doSearch(query);
        } else {
            clearHighlights();
            document.getElementById('search-count').textContent = '';
        }
    });

    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            navigateMatch(e.shiftKey ? -1 : 1);
        }
        if (e.key === 'Escape') {
            e.preventDefault();
            closeSearch();
        }
    });

    document.getElementById('search-prev').addEventListener('click', () => navigateMatch(-1));
    document.getElementById('search-next').addEventListener('click', () => navigateMatch(1));
    document.getElementById('search-close').addEventListener('click', () => closeSearch());
}

function openSearch() {
    const bar = document.getElementById('search-bar');
    bar.classList.add('visible');
    const input = document.getElementById('search-input');
    input.value = '';
    input.focus();
    searchResults = [];
    searchIndex = -1;
    document.getElementById('search-count').textContent = '';
    clearHighlights();
}

function closeSearch() {
    document.getElementById('search-bar').classList.remove('visible');
    clearHighlights();
    searchResults = [];
    searchIndex = -1;
}

function doSearch(query) {
    clearHighlights();
    searchResults = [];
    searchIndex = -1;

    if (!activeTabId) return;
    const panel = document.getElementById('panel-' + activeTabId);
    if (!panel) return;

    const contentInner = panel.querySelector('.content-inner');
    if (!contentInner) return;

    const lowerQuery = query.toLowerCase();

    // 遍历所有文本节点，找出匹配位置
    const walker = document.createTreeWalker(
        contentInner,
        NodeFilter.SHOW_TEXT,
        {
            acceptNode: (node) => {
                // 跳过搜索高亮元素、脚本、样式内的文本
                if (node.parentElement.closest('.search-highlight, script, style, .code-copy, .code-lang')) {
                    return NodeFilter.FILTER_REJECT;
                }
                return node.textContent.toLowerCase().includes(lowerQuery)
                    ? NodeFilter.FILTER_ACCEPT
                    : NodeFilter.FILTER_SKIP;
            }
        }
    );

    // 收集所有需要处理的文本节点
    const textNodes = [];
    while (walker.nextNode()) {
        textNodes.push(walker.currentNode);
    }

    // 在每个文本节点中用 <mark> 包裹匹配文本
    textNodes.forEach(node => {
        const text = node.textContent;
        const parent = node.parentElement;
        const fragment = document.createDocumentFragment();
        let lastIdx = 0;

        // 不区分大小写查找所有匹配
        const regex = new RegExp(query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
        let match;
        while ((match = regex.exec(text)) !== null) {
            // 匹配前的文本
            if (match.index > lastIdx) {
                fragment.appendChild(document.createTextNode(text.slice(lastIdx, match.index)));
            }
            // 高亮的匹配文本
            const mark = document.createElement('mark');
            mark.className = 'search-highlight';
            mark.textContent = match[0];
            fragment.appendChild(mark);
            searchResults.push(mark);
            lastIdx = match.index + match[0].length;
        }
        // 剩余文本
        if (lastIdx < text.length) {
            fragment.appendChild(document.createTextNode(text.slice(lastIdx)));
        }

        parent.replaceChild(fragment, node);
    });

    document.getElementById('search-count').textContent = searchResults.length > 0 ? '0/' + searchResults.length : '无结果';

    if (searchResults.length > 0) {
        navigateMatch(1);
    }
}

function navigateMatch(direction) {
    if (searchResults.length === 0) return;

    // 移除当前高亮
    if (searchIndex >= 0 && searchIndex < searchResults.length) {
        searchResults[searchIndex].classList.remove('current');
    }

    // 计算新位置
    if (direction > 0) {
        searchIndex = (searchIndex + 1) % searchResults.length;
    } else {
        searchIndex = (searchIndex - 1 + searchResults.length) % searchResults.length;
    }

    // 应用新高亮并滚动到视图
    const mark = searchResults[searchIndex];
    mark.classList.add('current');
    mark.scrollIntoView({behavior: 'smooth', block: 'center'});

    document.getElementById('search-count').textContent =
        (searchIndex + 1) + '/' + searchResults.length;
}

function clearHighlights() {
    document.querySelectorAll('.search-highlight').forEach(mark => {
        const parent = mark.parentElement;
        if (parent) {
            parent.replaceChild(document.createTextNode(mark.textContent), mark);
            parent.normalize(); // 合并相邻文本节点
        }
    });
    searchResults = [];
    searchIndex = -1;
}

// ── 阅读进度条 ──────────────────────────────
function setupProgressBar() {
    const bar = document.getElementById('progress-bar');
    const fill = document.getElementById('progress-fill');
    const panelsContainer = document.getElementById('panels-container');

    if (!bar || !fill || !panelsContainer) return;

    panelsContainer.addEventListener('scroll', (e) => {
        const panel = e.target;
        if (!panel || !panel.classList.contains('tab-panel')) return;

        const scrollTop = panel.scrollTop;
        const scrollHeight = panel.scrollHeight - panel.clientHeight;

        // 进度条
        if (scrollHeight <= 0) {
            bar.classList.remove('active');
        } else {
            const pct = Math.min(100, Math.round((scrollTop / scrollHeight) * 100));
            fill.style.width = pct + '%';
            bar.classList.toggle('active', scrollTop > 20);
        }

        // 大纲自动高亮
        if (tocHeadings.length > 0) updateTocHighlight(panel);
    }, true);
}

// ── 字体缩放 ────────────────────────────────
function applyContentScale() {
    document.documentElement.style.setProperty('--content-scale', contentScale);
    document.querySelectorAll('.content-inner, .edit-area').forEach(el => {
        el.style.fontSize = (16 * contentScale) + 'px';
    });
}

// ── 编辑模式 ────────────────────────────────
let editDirty = false; // 编辑区内容是否已修改

function enterEditMode() {
    if (!activeTabId) return;
    const tab = tabs.find(t => t.id === activeTabId);
    if (!tab) return;

    if (!tab.path) {
        toast('该文件没有保存路径（可能为拖入打开），无法编辑');
        return;
    }

    tab.isEditing = true;
    editDirty = false;

    const panel = document.getElementById('panel-' + activeTabId);
    if (!panel) return;

    const contentInner = panel.querySelector('.content-inner');
    if (contentInner) contentInner.style.display = 'none';

    let textarea = panel.querySelector('.edit-area');
    if (!textarea) {
        textarea = document.createElement('textarea');
        textarea.className = 'edit-area';
        textarea.value = tab.content;
        textarea.style.fontSize = (16 * contentScale) + 'px';
        panel.insertBefore(textarea, panel.firstChild);
    } else {
        textarea.value = tab.content;
        textarea.style.display = '';
    }

    document.getElementById('btn-edit').style.display = 'none';
    document.getElementById('btn-save').style.display = '';
    document.getElementById('status-stats').textContent = '编辑模式';
    textarea.focus();

    // 行号
    updateLineNumbers(panel, textarea);
    textarea.addEventListener('input', () => {
        updateLineNumbers(panel, textarea);
        editDirty = true;
        // 自动保存草稿（2秒防抖）
        clearTimeout(autoSaveTimer);
        autoSaveTimer = setTimeout(() => autoSaveDraft(tab, textarea.value), 2000);
    });
}

function exitEditMode(force) {
    if (!activeTabId) return;
    const tab = tabs.find(t => t.id === activeTabId);
    if (!tab) return;

    if (!force && editDirty && tab.isEditing) {
        if (confirm('内容已修改，是否保存？')) {
            saveCurrentFile();
            return;
        }
    }

    tab.isEditing = false;
    editDirty = false;
    clearTimeout(autoSaveTimer);

    const panel = document.getElementById('panel-' + activeTabId);
    if (!panel) return;

    const textarea = panel.querySelector('.edit-area');
    if (textarea) textarea.style.display = 'none';

    // 清除行号层
    const linenoLayer = panel.querySelector('.lineno-layer');
    if (linenoLayer) linenoLayer.remove();

    const contentInner = panel.querySelector('.content-inner');
    if (contentInner) contentInner.style.display = '';

    document.getElementById('btn-edit').style.display = '';
    document.getElementById('btn-save').style.display = 'none';
    updateStatusBar();
    updateEditButton();
}

function exitEditMode(force) {
    if (!activeTabId) return;
    const tab = tabs.find(t => t.id === activeTabId);
    if (!tab) return;

    // 未保存提示
    if (!force && editDirty && tab.isEditing) {
        if (confirm('内容已修改，是否保存？')) {
            saveCurrentFile();
            return;
        }
    }

    tab.isEditing = false;
    editDirty = false;

    const panel = document.getElementById('panel-' + activeTabId);
    if (!panel) return;

    const textarea = panel.querySelector('.edit-area');
    if (textarea) textarea.style.display = 'none';

    const contentInner = panel.querySelector('.content-inner');
    if (contentInner) contentInner.style.display = '';

    document.getElementById('btn-edit').style.display = '';
    document.getElementById('btn-save').style.display = 'none';
    updateStatusBar();
    updateEditButton();
}

async function saveCurrentFile() {
    if (!activeTabId) return;
    const tab = tabs.find(t => t.id === activeTabId);
    if (!tab || !tab.isEditing) return;

    const panel = document.getElementById('panel-' + activeTabId);
    const textarea = panel ? panel.querySelector('.edit-area') : null;
    if (!textarea) return;

    const newContent = textarea.value;
    const result = await pywebview.api.save_file(tab.path, newContent);

    if (result && result.success) {
        tab.content = newContent;
        tab.dirty = true;
        tab.renderedHtml = null;
        editDirty = false;
        clearDraft(tab.path);
        clearTimeout(autoSaveTimer);
        exitEditMode(true);
        renderTabContent(activeTabId);
        toast('已保存');
    } else {
        toast('保存失败');
    }
}

// 根据当前标签页是否有路径显示/隐藏编辑按钮
function updateEditButton() {
    const tab = tabs.find(t => t.id === activeTabId);
    const btn = document.getElementById('btn-edit');
    if (!btn) return;
    btn.style.display = (tab && tab.path) ? '' : 'none';
}

// ── 代码块增强（语言标签 + 复制）─────────────
function enhanceCodeBlock(block) {
    const pre = block.parentElement;
    if (!pre || pre.tagName !== 'PRE') return;

    // 提取语言名
    let lang = '';
    const classes = block.className.split(' ');
    for (const cls of classes) {
        if (cls.startsWith('language-')) {
            lang = cls.replace('language-', '');
            break;
        }
    }

    // 添加语言标签
    if (lang) {
        const label = document.createElement('span');
        label.className = 'code-lang';
        label.textContent = lang;
        pre.appendChild(label);
    }

    // 添加复制按钮
    const btn = document.createElement('button');
    btn.className = 'code-copy';
    btn.textContent = '复制';
    btn.addEventListener('click', () => {
        const code = block.textContent || '';
        navigator.clipboard.writeText(code).then(() => {
            btn.textContent = '已复制';
            btn.classList.add('copied');
            setTimeout(() => {
                btn.textContent = '复制';
                btn.classList.remove('copied');
            }, 2000);
        }).catch(() => {
            // fallback
            const ta = document.createElement('textarea');
            ta.value = code;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            document.execCommand('copy');
            document.body.removeChild(ta);
            btn.textContent = '已复制';
            btn.classList.add('copied');
            setTimeout(() => {
                btn.textContent = '复制';
                btn.classList.remove('copied');
            }, 2000);
        });
    });
    pre.appendChild(btn);
}

// ── KaTeX 数学公式 ──────────────────────────
function renderMath(panel) {
    const container = panel.querySelector('.content-inner');
    if (!container) return;

    // 检测是否有数学公式
    if (!container.innerHTML.includes('$$') && !/\$[^$]+\$/.test(container.innerHTML)) return;

    if (typeof katex === 'undefined') return;

    let html = container.innerHTML;

    // 处理 $$...$$ 块级公式（不在 code/pre 内）
    html = html.replace(/<p>\s*\$\$([\s\S]*?)\$\$\s*<\/p>/g, (match, formula) => {
        try {
            return '<div class="math-block">' + katex.renderToString(formula.trim(), {displayMode: true, throwOnError: false}) + '</div>';
        } catch(e) { return match; }
    });

    // 处理行内 $...$（不在 code/pre 内，且不是 $$）
    html = html.replace(/(?<!<[^>]*)\$(?!\$)([^$]+?)\$(?![\d])/g, (match, formula, offset) => {
        // 跳过 code/pre 标签内的
        const before = html.slice(0, offset);
        if ((before.match(/<code[^>]*>/g) || []).length > (before.match(/<\/code>/g) || []).length) return match;
        if ((before.match(/<pre[^>]*>/g) || []).length > (before.match(/<\/pre>/g) || []).length) return match;
        try {
            return katex.renderToString(formula.trim(), {displayMode: false, throwOnError: false});
        } catch(e) { return match; }
    });

    container.innerHTML = html;
}

// ── Mermaid 图表 ──────────────────────────────
let mermaidInit = false;

async function renderMermaid(panel) {
    const mermaidBlocks = panel.querySelectorAll('pre code.language-mermaid');
    if (mermaidBlocks.length === 0) return;

    if (typeof mermaid === 'undefined') return;

    if (!mermaidInit) {
        mermaid.initialize({ startOnLoad: false, theme: document.documentElement.classList.contains('dark') ? 'dark' : 'default' });
        mermaidInit = true;
    }

    for (const block of mermaidBlocks) {
        const pre = block.parentElement;
        const code = block.textContent;
        const id = 'mermaid-' + Math.random().toString(36).slice(2, 8);
        try {
            const result = await mermaid.render(id, code);
            const div = document.createElement('div');
            div.className = 'mermaid-container';
            div.innerHTML = result.svg;
            pre.replaceWith(div);
        } catch(e) {
            console.error('Mermaid error:', e);
        }
    }
}

// ── Util ──────────────────────────────────────
function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}
"""

def _get_base_dir():
    """Get the directory containing bundled assets (works with PyInstaller)."""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def _build_html() -> str:
    """Build self-contained HTML with embedded JS and CSS for offline use."""
    base = _get_base_dir()

    def read_or_empty(filename):
        p = os.path.join(base, filename)
        return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    marked_js = read_or_empty("marked.min.js")
    highlight_js = read_or_empty("highlight.min.js")
    highlight_css = read_or_empty("tokyo-night-dark.min.css")
    katex_js = read_or_empty("katex.min.js")
    katex_css = read_or_empty("katex.min.css")
    mermaid_js = read_or_empty("mermaid.min.js")

    # favicon
    favicon = ""
    try:
        import base64 as _b64
        icon_path = os.path.join(base, "icon.ico")
        if os.path.exists(icon_path):
            with open(icon_path, "rb") as _f:
                favicon = '<link rel="icon" href="data:image/x-icon;base64,' + _b64.b64encode(_f.read()).decode() + '">'
    except Exception:
        pass

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MarkdownViewer</title>
{favicon}
<style>{katex_css}</style>
<style>{CSS}</style>
</head>
<body style="background:{THEME['bg']};margin:0;">
<div id="app">
    <!-- Sidebar -->
    <aside id="sidebar">
        <div id="sidebar-header">
            <div id="sidebar-tabs">
                <button class="sidebar-tab active" data-panel="files">文件</button>
                <button class="sidebar-tab" data-panel="toc">大纲</button>
            </div>
            <button class="btn" id="btn-files" title="打开文件夹" aria-label="打开文件夹" style="font-size:14px;">📂</button>
        </div>
        <div id="file-list"></div>
        <div id="toc-panel" style="display:none;">
            <div id="toc-list"></div>
        </div>
    </aside>

    <!-- Main -->
    <main id="main">
        <!-- Toolbar -->
        <header id="toolbar">
            <button class="btn" id="btn-open" title="打开文件 (Ctrl+O)" aria-label="打开文件">📂</button>
            <button class="btn" id="btn-edit" title="编辑 (Ctrl+E)" aria-label="编辑当前文件">✏️</button>
            <button class="btn" id="btn-save" title="保存 (Ctrl+S)" aria-label="保存文件" style="display:none;">💾</button>
            <button class="btn" id="btn-new" title="新建 Markdown 文件 (Ctrl+N)" aria-label="新建文件">📄</button>
            <button class="btn" id="btn-theme" title="切换亮色/暗色主题" aria-label="切换主题">🌙</button>
            <div class="toolbar-dropdown">
                <button class="btn" id="btn-export" title="导出文件" aria-label="导出">📤</button>
                <div class="dropdown-menu" id="export-menu">
                    <div class="dropdown-item" data-fmt="html">导出为 HTML</div>
                    <div class="dropdown-item" data-fmt="pdf">导出为 PDF</div>
                </div>
            </div>
            <span class="spacer"></span>
            <span class="file-name" id="file-name"></span>
            <div class="toolbar-dropdown">
                <button class="btn" id="btn-more" title="更多" aria-label="更多">⋯</button>
                <div class="dropdown-menu" id="dropdown-menu">
                    <div class="dropdown-item" data-action="shortcuts">快捷键帮助</div>
                    <div class="dropdown-item" data-action="about">关于 MarkdownViewer</div>
                </div>
            </div>
        </header>

        <!-- Tab Bar -->
        <nav id="tab-bar"></nav>

        <!-- Progress Bar -->
        <div id="progress-bar"><div id="progress-fill"></div></div>

        <!-- 搜索栏 -->
        <div id="search-bar">
            <input type="text" id="search-input" placeholder="搜索..." />
            <span id="search-count"></span>
            <button class="search-btn" id="search-prev" title="上一个">&#9650;</button>
            <button class="search-btn" id="search-next" title="下一个">&#9660;</button>
            <button class="search-btn" id="search-close" title="关闭">&#10005;</button>
        </div>

        <!-- Empty State -->
        <div id="empty-state">
            <div class="empty-icon">📝</div>
            <div class="empty-title">MarkdownViewer</div>
            <div class="empty-hint">拖入 .md 文件，Ctrl+O 打开 / Ctrl+N 新建</div>
            <div class="empty-actions">
                <button class="empty-btn" id="empty-open-btn">打开文件</button>
                <button class="empty-btn empty-btn-secondary" id="empty-new-btn">新建文件</button>
            </div>
        </div>

        <!-- Tab Panels Container -->
        <div id="panels-container"></div>

        <!-- 状态栏 -->
        <footer id="status-bar">
            <span id="status-path"></span>
            <span class="status-spacer"></span>
            <span id="status-stats"></span>
        </footer>
    </main>
</div>

<!-- Drop overlay -->
<div class="drop-overlay" id="drop-overlay">
    <span class="drop-text">释放以打开 Markdown 文件</span>
</div>

<!-- Tab Context Menu -->
<div class="context-menu" id="tab-menu">
    <div class="ctx-item" data-action="close">关闭</div>
    <div class="ctx-item" data-action="close-others">关闭其他</div>
    <div class="ctx-item" data-action="close-all">关闭所有</div>
    <div class="ctx-sep"></div>
    <div class="ctx-item" data-action="copy-path">复制文件路径</div>
</div>

<!-- Toast -->
<div class="toast" id="toast"></div>

<script>{marked_js}</script>
<script>{highlight_js}</script>
<script>{katex_js}</script>
<script>{mermaid_js}</script>
<script>{JS}</script>
</body>
</html>
"""


class MarkdownAPI:
    """Python ↔ JS bridge for pywebview."""

    def __init__(self):
        self._window = None

    def set_window(self, window):
        self._window = window

    def open_files(self):
        """打开 .md 文件并返回路径列表（内容由 JS 端通过 API 读取）。"""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        if sys.platform == 'win32':
            root.attributes('-topmost', True)

        paths = filedialog.askopenfilenames(
            title="打开 Markdown 文件",
            filetypes=[("Markdown", "*.md;*.markdown;*.txt"), ("所有文件", "*.*")]
        )
        root.destroy()

        if not paths:
            return None

        return [str(Path(p).absolute()) for p in paths]

    def open_folder(self):
        """Open a folder and scan for .md files."""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        if sys.platform == 'win32':
            root.attributes('-topmost', True)

        folder = filedialog.askdirectory(title="选择包含 Markdown 文件的文件夹")
        root.destroy()

        if not folder:
            return None

        md_files = []
        folder_path = Path(folder)
        for f in sorted(folder_path.rglob("*.md")):
            md_files.append({
                "name": f.name,
                "path": str(f.absolute()),
                "folder": str(f.parent.relative_to(folder_path)) if f.parent != folder_path else "",
            })
        return md_files

    def read_file(self, path):
        """Read a .md file and return its content."""
        try:
            p = Path(path)
            if not p.exists():
                return None
            content = p.read_text(encoding="utf-8")
            return {
                "content": content,
                "path": str(p.absolute()),
                "filename": p.name,
            }
        except Exception:
            return None

    def save_file(self, path, content):
        """保存文件内容。"""
        try:
            p = Path(path)
            p.write_text(content, encoding="utf-8")
            return {"success": True}
        except Exception:
            return {"success": False}

    def save_file_dialog(self, default_name, content):
        """弹出另存为对话框保存文件。"""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        if sys.platform == 'win32':
            root.attributes('-topmost', True)

        path = filedialog.asksaveasfilename(
            title="导出文件",
            initialfile=default_name,
            defaultextension="",
            filetypes=[("所有文件", "*.*")]
        )
        root.destroy()

        if not path:
            return {"success": False, "cancelled": True}

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"success": True, "path": path}
        except Exception:
            return {"success": False}

    def new_file(self):
        """弹出保存对话框，创建空的 .md 文件。"""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        if sys.platform == 'win32':
            root.attributes('-topmost', True)

        path = filedialog.asksaveasfilename(
            title="新建 Markdown 文件",
            initialfile="未命名.md",
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("所有文件", "*.*")]
        )
        root.destroy()

        if not path:
            return {"success": False, "cancelled": True}

        try:
            p = Path(path)
            p.write_text("# 未命名\n\n", encoding="utf-8")  # 写入初始模板
            return {"success": True, "path": str(p.absolute()), "filename": p.name}
        except Exception:
            return {"success": False}

    def convert_markdown(self, text):
        """Convert markdown to HTML (server-side fallback)."""
        md_extensions = [
            "fenced_code",
            "tables",
            "codehilite",
            "toc",
            "nl2br",
            "sane_lists",
        ]
        html = markdown.markdown(text, extensions=md_extensions)
        return html


def _check_webview2():
    """检测 WebView2 运行时是否已安装（Windows 专用）。"""
    if sys.platform != "win32":
        return True
    try:
        import subprocess
        result = subprocess.run(
            ["reg", "query", r"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            result = subprocess.run(
                ["reg", "query", r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"],
                capture_output=True, text=True, timeout=10
            )
        return result.returncode == 0
    except Exception:
        return False


def _set_window_icon():
    """设置 Windows 窗口图标。枚举所有顶层窗口查找并替换。"""
    if sys.platform != 'win32':
        return
    import ctypes
    from ctypes import wintypes

    icon_path = os.path.join(_get_base_dir(), "icon.ico")
    if not os.path.exists(icon_path):
        return

    # 加载图标
    hicon = ctypes.windll.user32.LoadImageW(
        None, icon_path, 1, 0, 0, 0x00000010 | 0x00000020
    )
    if not hicon:
        return

    # 枚举顶层窗口，查找标题为 MarkdownViewer 的窗口
    found = []

    def enum_callback(hwnd, _):
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value
        if title and 'MarkdownViewer' in title:
            found.append(hwnd)
        return True

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    ctypes.windll.user32.EnumWindows(WNDENUMPROC(enum_callback), 0)

    for hwnd in found:
        ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 1, hicon)
        ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 0, hicon)


def _find_bootstrap():
    """查找 WebView2 引导安装程序（兼容 PyInstaller 打包和源码运行）。"""
    base = _get_base_dir()
    # PyInstaller 打包后文件在 sys._MEIPASS
    candidates = [
        os.path.join(base, "MicrosoftEdgeWebview2Setup.exe"),
    ]
    # 也搜索当前目录和 exe 所在目录
    if getattr(sys, 'frozen', False):
        candidates.append(os.path.join(os.path.dirname(sys.executable), "MicrosoftEdgeWebview2Setup.exe"))
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def _install_webview2():
    """尝试运行 WebView2 引导安装程序。"""
    bootstrap = _find_bootstrap()
    if not bootstrap:
        return False
    try:
        import subprocess
        subprocess.Popen([bootstrap, "/silent", "/install"], shell=False)
        return True
    except Exception:
        return False


def main():
    """入口函数——启动 pywebview 桌面窗口。"""
    api = MarkdownAPI()

    # 检测 WebView2 运行时
    if sys.platform == "win32" and not _check_webview2():
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        has_bootstrap = _find_bootstrap() is not None
        if has_bootstrap:
            result = messagebox.askyesno(
                "缺少组件",
                "未检测到 Microsoft Edge WebView2 运行时。\n\n"
                "这是运行此程序的必要组件。\n"
                "是否立即安装？（静默安装，约需 1 分钟）\n\n"
                "点击「否」将退出程序。"
            )
            if result:
                _install_webview2()
                messagebox.showinfo("安装中", "WebView2 正在后台安装，请稍候。\n安装完成后请重新启动本程序。")
            root.destroy()
            sys.exit(0)
        else:
            messagebox.showwarning(
                "缺少组件",
                "未检测到 Microsoft Edge WebView2 运行时。\n\n"
                "请从微软官网下载安装：\n"
                "https://developer.microsoft.com/microsoft-edge/webview2/"
            )
            root.destroy()

    # 构建自包含 HTML（JS/CSS 全部内嵌，离线可用）
    html = _build_html()

    # 写入临时目录（兼容 PyInstaller 打包模式）
    import tempfile
    tmpdir = tempfile.mkdtemp(prefix="mdviewer_")
    html_path = os.path.join(tmpdir, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    window = webview.create_window(
        title="MarkdownViewer",
        url=html_path,
        js_api=api,
        width=1200,
        height=800,
        min_size=(800, 500),
        text_select=True,
    )

    api.set_window(window)

    # 窗口加载完成后设置图标
    def _on_window_ready():
        _set_window_icon()
    window.events.loaded += _on_window_ready

    # 处理命令行传入的文件参数
    if len(sys.argv) > 1:
        file_paths = []
        for filepath in sys.argv[1:]:
            abs_path = os.path.abspath(filepath)
            if os.path.exists(abs_path) and abs_path.lower().endswith(('.md', '.markdown', '.txt')):
                file_paths.append(abs_path)

        if file_paths:
            def on_loaded():
                paths_json = json.dumps(file_paths)
                window.evaluate_js(
                    f"loadFilesFromCLI({paths_json})"
                )
            window.events.loaded += on_loaded

    # 明确指定 Edge Chromium 引擎，避免降级到 IE 内核导致卡顿
    gui_kwargs = {}
    if sys.platform == "win32":
        gui_kwargs["gui"] = "edgechromium"

    webview.start(**gui_kwargs)


if __name__ == "__main__":
    main()

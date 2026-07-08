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
    "bg":             "#1e1e2e",
    "surface":        "#252536",
    "card":           "#2a2a3c",
    "input":          "#1a1a2e",
    "border":         "#3a3a50",
    "text":           "#cdd6f4",
    "secondary":      "#a6adc8",
    "muted":          "#585b70",
    "accent":         "#89b4fa",
    "accent2":        "#74c7ec",
    "green":          "#a6e3a1",
    "orange":         "#fab387",
    "red":            "#f38ba8",
    "purple":         "#cba6f7",
    "yellow":         "#f9e2af",
    "heading":        "#cdd6f4",
    "code_bg":        "#181825",
    "inline_code":    "#313244",
    "blockquote_bg":  "#252536",
    "blockquote_bdr": "#89b4fa",
    "table_bdr":      "#45475a",
    "table_stripe":   "#252536",
    "link":           "#89b4fa",
    "scrollbar":      "#45475a",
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
    padding: 20px 18px 14px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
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

#toolbar .btn {{
    width: 34px;
    height: 34px;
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

#toolbar .btn:hover {{
    background: var(--card);
    color: var(--text);
}}

#toolbar .btn.active {{
    background: var(--card);
    color: var(--accent);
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

.tab.active {{
    color: var(--text);
    background: var(--surface);
    border-bottom-color: var(--accent);
    font-weight: 500;
}}

.tab .tab-name {{
    overflow: hidden;
    text-overflow: ellipsis;
}}

.tab .tab-close {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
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
}}

.tab-panel.active {{
    display: block;
}}

.tab-panel .content-inner {{
    max-width: var(--content-width);
    margin: 0 auto;
    padding: 48px 40px 80px;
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
    color: var(--pink, #f5c2e7);
}}

.content-inner pre {{
    background: var(--code-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 18px 20px;
    margin: 1em 0;
    overflow-x: auto;
    line-height: 1.55;
}}

.content-inner pre code {{
    background: none;
    padding: 0;
    font-size: 0.85em;
    color: var(--text);
    border-radius: 0;
}}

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

/* ── Drop Zone ──────────────────────────────── */
.drop-overlay {{
    position: fixed;
    inset: 0;
    background: rgba(137, 180, 250, 0.08);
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

/* ── Toast ──────────────────────────────────── */
.toast {{
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%);
    background: var(--surface);
    color: var(--text);
    padding: 10px 22px;
    border-radius: 8px;
    font-size: 13px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    z-index: 200;
    opacity: 0;
    transition: opacity 0.3s ease;
    pointer-events: none;
}}

.toast.visible {{
    opacity: 1;
}}
"""

JS = r"""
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
});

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

    // 高亮代码块
    panel.querySelectorAll('pre code').forEach((block) => {
        hljs.highlightElement(block);
    });

    // 外链在新窗口打开
    panel.querySelectorAll('a[href^="http"]').forEach(a => {
        a.setAttribute('target', '_blank');
        a.setAttribute('rel', 'noopener');
    });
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
    } else {
        empty.style.display = 'none';
        panels.style.display = 'flex';  // flex 布局，让 tab-panel 填充剩余空间
        const active = tabs.find(t => t.id === activeTabId);
        if (active) fileName.textContent = active.filename;
    }
}

function openFileInTab(content, path, filename) {
    // Check if file is already open
    const existing = tabs.find(t => t.path === path && path);
    if (existing) {
        switchTab(existing.id);
        return;
    }
    createTab(filename, path, content);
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

// ── Buttons ───────────────────────────────────
function setupButtons() {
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

    document.getElementById('toggle-sidebar').addEventListener('click', () => {
        document.getElementById('sidebar').classList.toggle('collapsed');
    });

    document.getElementById('btn-files').addEventListener('click', async () => {
        try {
            const files = await window.pywebview.api.open_folder();
            renderFileList(files);
        } catch(e) { toast('打开文件夹失败: ' + e); }
    });

    document.getElementById('btn-refresh').addEventListener('click', () => {
        reloadActiveTab();
    });
}

// ── Keyboard shortcuts ────────────────────────
function setupKeyboard() {
    document.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'o') {
            e.preventDefault();
            document.getElementById('btn-open').click();
        }
        if (e.ctrlKey && e.key === 'b') {
            e.preventDefault();
            document.getElementById('toggle-sidebar').click();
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

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MarkdownViewer</title>
<script>{marked_js}</script>
<style>{highlight_css}</style>
<script>{highlight_js}</script>
<style>{CSS}</style>
</head>
<body>
<div id="app">
    <!-- Sidebar -->
    <aside id="sidebar">
        <div id="sidebar-header">
            <h2>文件列表</h2>
            <button class="btn" id="btn-files" title="打开文件夹" style="font-size:14px;">📂</button>
        </div>
        <div id="file-list"></div>
    </aside>

    <!-- Main -->
    <main id="main">
        <!-- Toolbar -->
        <header id="toolbar">
            <button class="btn" id="toggle-sidebar" title="侧边栏 (Ctrl+B)">☰</button>
            <button class="btn" id="btn-open" title="打开文件 (Ctrl+O)">📂</button>
            <button class="btn" id="btn-refresh" title="刷新">🔄</button>
            <span class="spacer"></span>
            <span class="file-name" id="file-name"></span>
        </header>

        <!-- Tab Bar -->
        <nav id="tab-bar"></nav>

        <!-- Empty State -->
        <div id="empty-state">
            <div class="empty-icon">📝</div>
            <div class="empty-title">MarkdownViewer</div>
            <div class="empty-hint">拖入 .md 文件 或 Ctrl+O 打开</div>
        </div>

        <!-- Tab Panels Container -->
        <div id="panels-container"></div>
    </main>
</div>

<!-- Drop overlay -->
<div class="drop-overlay" id="drop-overlay">
    <span class="drop-text">释放以打开 Markdown 文件</span>
</div>

<!-- Toast -->
<div class="toast" id="toast"></div>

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
        return True  # 非 Windows 平台跳过检测
    try:
        import subprocess
        result = subprocess.run(
            ["reg", "query", r"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            # 尝试另一个注册表路径（64位系统）
            result = subprocess.run(
                ["reg", "query", r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"],
                capture_output=True, text=True, timeout=10
            )
        return result.returncode == 0
    except Exception:
        return False  # 检测失败，让 pywebview 自行处理


def main():
    """入口函数——启动 pywebview 桌面窗口。"""
    api = MarkdownAPI()

    # 检测 WebView2 运行时
    if sys.platform == "win32" and not _check_webview2():
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showwarning(
            "缺少组件",
            "未检测到 Microsoft Edge WebView2 运行时。\n\n"
            "这是 Windows 上运行此程序的必要组件。\n"
            "请从微软官网下载安装：\n"
            "https://developer.microsoft.com/microsoft-edge/webview2/\n\n"
            "安装后重启本程序即可流畅运行。"
        )
        root.destroy()
        # 不阻止启动，让 pywebview 尝试自动降级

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

    # 处理命令行传入的文件参数
    # 注意：不能通过 evaluate_js 传递文件内容（长文本会被截断），
    # 改为只传路径，让 JS 端调用 pywebview.api.read_file() 获取完整内容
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

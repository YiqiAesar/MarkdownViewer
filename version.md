# 版本记录

## v2.0.0 (2026-07-08) — UI 全面重构

### 变更内容
- **主题换肤**：暗色 Tokyo Night → 奶油白冷色调
- **代码高亮**：highlight.js 暗色主题 → GitHub 风格亮色
- **框架增强**：侧边栏"文件/大纲"双标签切换，大纲自动解析标题跳转
- **底部状态栏**：文件路径、行数、词数、字数统计
- **更多菜单**：工具栏 ⋯ 下拉（快捷键帮助、关于）
- **编辑功能** ✨：工具栏 ✏️ 进入编辑模式（Ctrl+E），💾 保存（Ctrl+S），Esc 取消
- **交互优化**：空状态"打开文件"按钮、Toast 滑入动画、按钮按压反馈
- **细节打磨**：文字选中色主题化、过渡曲线优化、Ctrl+R 刷新快捷键
- **无障碍**：`:focus-visible` 焦点样式、`aria-label` 标签
- **移除**：侧边栏折叠按钮

### 操作说明
- 在 `ui-v2` 分支，切回原始版：`git checkout master`
- 无需重新打包，直接 `python app.py` 运行

## v1.1.0 (2026-07-07)

### 变更内容
- 修复：pywebview 6.x 兼容性 — `gui="edgechromium"` 参数修正为 `webview.start()` 传参
- 修复：长文件内容截断 — CLI 和文件打开改为路径传递，JS 端通过 API 读取内容
- 修复：内容区域无法滚动 — `#panels-container` 改为 flex + absolute 布局
- 修复：拖入第一个文件不显示 — `createTab` 中 `renderTabContent` 与 `switchTab` 顺序调换
- 新增：WebView2 运行时检测 — 未安装时弹窗提示用户
- 优化：标签页渲染缓存 — 内容未变时复用 `renderedHtml`，不再重复解析
- 优化：拖拽事件监听器去重 — 清理 `setupDragDrop` 中的重复绑定

### 操作说明
- 兼容 pywebview 6.2.1 API 变更
- 修复内容显示和滚动两大核心体验问题
- 无需重新打包，直接 `python app.py` 运行

## v1.0.0 (2026-07-07 前)

### 变更内容
- 初始版本：Typora 风格桌面 Markdown 阅读器
- 核心功能：多标签页、侧边栏文件列表、拖拽打开、代码高亮、深色主题

### 操作说明
- 首次创建，基于 Python + pywebview + marked.js
- 支持 PyInstaller 打包为独立 EXE

# 版本记录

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

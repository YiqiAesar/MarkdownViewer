# MarkdownViewer v4 — macOS 部署包

## 使用方法

### 第一步：把整个 mac_dist 文件夹拷贝到 Mac 上

### 第二步：终端中运行

```bash
cd mac_dist
chmod +x run.sh
./run.sh
```

首次运行会自动：
1. 创建虚拟环境 `.venv`
2. 安装依赖（pywebview、markdown、Pygments）
3. 启动应用

以后每次只需 `./run.sh` 即可启动。

### 打开文件

```bash
./run.sh ~/Documents/笔记.md          # 直接打开指定文件
```

没有命令行参数则打开空白窗口，拖入 .md 文件或 Ctrl+O 选择文件。

## 功能

- 📖 多标签页阅览 + 侧边栏文件/大纲导航
- ✏️ 编辑模式（Ctrl+E）+ 自动保存草稿
- 🎨 亮色/暗色一键切换
- 📊 Mermaid 流程图 + KaTeX 数学公式
- 🔍 Ctrl+F 页内搜索
- 📤 导出 HTML / PDF
- 💻 代码块语言标签 + 复制按钮

## 打包为 Mac App（可选）

```bash
chmod +x build_mac.sh
./build_mac.sh
```

生成 `dist/MarkdownViewer` 可执行文件。

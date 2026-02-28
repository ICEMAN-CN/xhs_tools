# XHS Tools

小红书内容采集、分析、生成工具套件

## 功能特性

- 笔记详情采集
- 关键词搜索采集
- 用户主页采集
- 评论采集
- 无水印资源下载
- 数据导出（JSON/CSV/Excel）
- AI 笔记生成（支持 OpenAI/智谱AI/Ollama）
- 标题优化
- 标签推荐
- 内容改写（伪原创）
- 数据分析看板

## 项目结构

```
xhs_tools/
├── backend/                # FastAPI 后端
│   ├── app/
│   │   ├── api/           # API 路由
│   │   ├── core/          # 核心配置、数据库、异常处理
│   │   ├── models/        # SQLAlchemy 模型
│   │   ├── schemas/       # Pydantic 模式
│   │   ├── services/      # 业务逻辑
│   │   └── utils/         # 工具函数
│   └── tests/             # 测试
├── frontend/              # React 前端
│   └── src/
│       ├── components/    # UI 组件
│       ├── pages/         # 页面
│       ├── hooks/         # React Hooks
│       ├── services/      # API 调用
│       └── utils/         # 工具函数
├── browser-extension/     # 浏览器插件
│   ├── background.js      # Service Worker
│   ├── content.js         # 内容脚本
│   ├── popup.html/js     # 弹窗
│   └── manifest.json      # 插件配置
```

## 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | Python 3.11+ / FastAPI / Playwright / SQLAlchemy / SQLite |
| 前端 | TypeScript / React 18 / Vite / Ant Design |
| 浏览器插件 | Chrome Extension Manifest V3 |
| AI | OpenAI / 智谱AI / Ollama |

## 快速开始

### 緻加环境变量（可选）

```bash
cp backend/.env.example backend/.env
```

编辑 `.env` 文件配置你的设置：

### 安装依赖（后端）

```bash
cd backend

# 创建虚拟环境
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 创建数据目录
mkdir -p data/notes data/exports

# 启动后端
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000/docs 查看 API 文档

### 安装依赖（前端）

```bash
cd frontend
npm install
npm run dev
```

### 安装浏览器插件

1. 打开 Chrome 浏览器
2. 访问 `chrome://extensions/`
3. 启用"开发者模式"
4. 点击"加载已解解的扩展程序"
5. 选择 `browser-extension` 目录

## 配置说明

### AI 配置

支持三种 AI 提供商：

| 提供商 | 配置项 |
|--------|--------|
| OpenAI | `OPENAI_API_KEY` |
| 智谱AI | `ZHIPUAI_API_KEY` |
| Ollama | 无需配置（本地运行） |

在 `.env` 中设置：

```env
AI_PROVIDER=openai  # 可选: openai, zhipuai, ollama
OPENAI_API_KEY=your-api-key
OPENAI_MODEL=gpt-4o-mini
```

### 小红书 Cookie

获取小红书 Cookie：

1. 使用浏览器插件访问小红书网站
2. 打开浏览器开发者工具 (F12)
3. 在 Application > Cookies 中找到小红书的 Cookie
4. 复制 Cookie 字符串
5. 緻加到 `.env` 的 `XHS_WEB_COOKIE` 中

## API 禂览

| 稡块 | 热点 | 说明 |
|------|------|------|
| 认证 | `/api/v1/auth/*` | 登录状态、Cookie 管理 |
| 笔记 | `/api/v1/notes/*` | 笔记 CRUD |
| 爬虫 | `/api/v1/crawler/*` | 数据采集 |
| 导出 | `/api/v1/export/*` | 数据导出 |
| AI | `/api/v1/generator/*` | AI 内容生成 |
| 分析 | `/api/v1/analytics/*` | 数据分析 |

## 测试

```bash
cd backend
source .venv/bin/activate
pytest tests/ -v --cov=app --cov-report=html
```

## 许可证

MIT License

---

## 免责声明

本项目仅供学习交流，严禁用于任何商业和非法用途。

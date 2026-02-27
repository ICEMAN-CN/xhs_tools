# XHS Tools

小红书内容采集、分析、生成工具

## 项目结构

```
xhs_tools/
├── backend/                # FastAPI 后端
│   ├── app/
│   │   ├── api/           # API 路由
│   │   ├── core/          # 核心配置
│   │   ├── models/        # 数据模型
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
│       ├── utils/         # 工具函数
│       └── types/         # TypeScript 类型
├── browser-extension/     # 浏览器插件
└── docs/                  # 文档
```

## 功能模块

### Phase 1 - 数据采集基础
- 笔记详情采集
- 关键词搜索采集
- 用户主页采集
- 评论采集
- 无水印资源下载
- 数据导出

### Phase 2 - AI内容生成
- AI笔记生成
- 标题优化
- 标签推荐
- 内容改写

### Phase 3 - 数据分析
- 数据看板
- 爆款分析
- 热点追踪

## 技术栈

- **后端**: Python 3.11+ / FastAPI / Playwright / SQLite
- **前端**: TypeScript / React / Vite
- **浏览器插件**: Chrome Extension Manifest V3

## 开发指南

### 后端开发

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 前端开发

```bash
cd frontend
npm install
npm run dev
```

## 免责声明

本项目仅供学习交流，严禁用于任何商业和非法用途。

## License

MIT

# 安心保——智能保险商城

面向个人和家庭的在线保险商城，覆盖产品浏览、保费测算、保险方案、投保、保单管理与理赔指引，并接入智能保险顾问：通过自然语言完成需求沟通、条款解释、方案推荐与售后咨询。

## 目录结构

| 目录 | 说明 |
|---|---|
| `agent-service/` | Python 后端，FastAPI 模块化单体；包含智能顾问 Agent、条款 RAG、会话与产品接口 |
| `frontend/` | React + Ant Design + Vite 前端，含商城页面与客服窗口 |
| `deploy/` | Docker Compose：PostgreSQL（业务库 + 初始化脚本）、Milvus、etcd、MinIO、Attu |

## 技术栈

- 后端：Python、FastAPI、SQLAlchemy、PostgreSQL、LangChain、LangGraph、PostgreSQL Checkpointer、SSE
- RAG：MinerU、Milvus、稠密向量 + BM25 混合检索、模型重排、父子块
- 前端：React 18、TypeScript、Ant Design、Vite

## 本地启动

1. 启动基础设施

   ```bash
   cd deploy
   docker compose up -d
   ```

2. 启动后端

   ```bash
   cd agent-service
   # 复制 .env.example 为 .env，填写数据库密码与 DEEPSEEK_API_KEY
   uv sync
   uv run uvicorn app.main:app --host 0.0.0.0 --port 8001
   ```

3. 导入条款知识库（可选，需先启动 Milvus 与 PostgreSQL）

   ```bash
   cd agent-service
   uv run python scripts/ingest_rag.py
   ```

4. 启动前端

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## 智能顾问链路

- 主图路由：按意图分发到闲聊、保险咨询推荐、理赔、转人工、兜底等工作流，结合上一轮工作流处理多轮延续与切换。
- 保险顾问：基于 LangChain `create_agent`，按需调用候选产品查询、条款检索和方案保存工具。
- 条款 RAG：MinerU 解析条款 PDF 并优化 Markdown 层级；按章节建父块存 PostgreSQL，递归切分子块存 Milvus；按 `product_id` 过滤后混合召回、重排，再回查完整父块，返回带引用的回答。
- 人工确认：方案保存前通过 LangGraph `interrupt` 暂停并展示确认卡片，用户确认后用 `Command(resume=...)` 恢复写库。
- 会话持久化：PostgreSQL Checkpointer 保存会话与中断状态，引用信息按 AI 消息 ID 关联保存。
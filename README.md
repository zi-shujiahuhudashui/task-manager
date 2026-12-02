# Task Manager (任务管理器)

一个基于 Python 生态开发的任务管理系统，通过完整的项目迭代（v1 CLI -> v2 Web API），实战检验后端开发的核心技术栈，并为后续接入大模型（AI 应用方向）打下基础。

## 项目演进路线

- **v1.0 (已完成)**：纯 Python 标准库实现，CLI 命令行交互，JSON 文件持久化，包含核心的快照式撤销栈。
- **v2.0 (当前版本)**：全面升级为 Web API，引入 FastAPI 框架、SQLAlchemy ORM、Pydantic 数据校验与 SQLite 数据库。
- **v3.0 (规划中)**：接入 LLM 大模型（自然语言建任务），引入 Docker 部署与 CI/CD。

## 技术栈 (v2.0)

- **Web 框架**：FastAPI (处理 HTTP 路由、依赖注入)
- **ORM 框架**：SQLAlchemy (对象关系映射，操作数据库)
- **数据校验**：Pydantic (定义请求/响应模型，自动校验数据)
- **数据库**：SQLite (轻量级单文件关系型数据库)
- **服务器**：Uvicorn (ASGI Web 服务器)

## 核心功能

- [x] **RESTful API**：提供完整的任务增、删、改、查（CRUD）接口。
- [x] **自动生成接口文档**：基于 FastAPI 和 Pydantic，自动渲染 Swagger UI。
- [x] **全局撤销栈 (Undo)**：利用内存栈结构（Stack），支持对“新增”、“修改”、“删除”操作的一步撤销，完美复刻 v1 的时光机功能。
- [x] **工程化分层**：按职责将代码拆分至 `database.py`, `models.py`, `schemas.py`, `app.py`，实现关注点分离。

## 项目结构

```text
task-manager/
├── app/                    # 核心应用包
│   ├── __init__.py         # 标记 app 为 Python 包
│   ├── database.py         # 数据库连接配置 (Engine, Session)
│   ├── models.py           # SQLAlchemy 数据库表模型
│   ├── schemas.py          # Pydantic 数据校验模型
│   └── app.py              # FastAPI 路由与核心业务逻辑
├── docs/                   # 项目设计文档
├── .gitignore              # 忽略 tasks.db 等运行时产物
└── README.md
```

## 快速开始

### 1. 安装依赖

建议使用虚拟环境（venv）以隔离项目依赖：

bash

```
# 创建并激活虚拟环境
python -m venv venv
# Windows 激活: .\venv\Scripts\activate
# Mac/Linux 激活: source venv/bin/activate

# 安装核心依赖
pip install fastapi uvicorn sqlalchemy
```

### 2. 启动服务

在项目根目录下运行：

bash

```
uvicorn app.app:app --reload
```

### 3. 访问接口文档

服务启动后，打开浏览器访问：
**`http://127.0.0.1:8000/docs`**

在这里你可以直接对所有接口（POST, GET, PUT, DELETE, Undo）进行可视化测试

## 个人总结


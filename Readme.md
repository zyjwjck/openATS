# openATS

一个 **AI 原生的企业招聘系统**开源项目。它将智能能力嵌入求职、简历筛选、面试的完整流程——覆盖招聘官网、求职者中心、HR 工作台与管理员后台，让求职者和招聘方在同一个平台内高效完成招聘协作。

[![语言切换](https://img.shields.io/badge/README-%E4%B8%AD%E6%96%87%20%F0%9F%87%A8%F0%9F%87%B3-blueviolet.svg)](#语言切换) [English](README_en.md)

![Version](https://img.shields.io/badge/version-0.01-green.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![AI Recruitment](https://img.shields.io/badge/AI-recruitment-blueviolet.svg)
![Stack](https://img.shields.io/badge/stack-Django%20%2B%20Vue%203-blue.svg)
![Database](https://img.shields.io/badge/database-SQLite-green.svg)
![Workflow](https://img.shields.io/badge/AI-LangGraph%20%2B%20Embedding%20%2B%20Rerank-blue.svg)

---

## 项目简介

openATS 面向企业招聘场景，提供从**招聘官网**到**HR 工作台**再到**管理员后台**的一体化解决方案。求职者可以在官网浏览岗位、投递简历、使用 AI 求职智能推荐；HR 可以在工作台查看收到的简历与 AI 人岗匹配分析；管理员则可以在后台统一配置业务数据与 AI 模型、提示词。

与在招聘系统之外再挂一个通用聊天机器人不同，openATS 的 AI 能力直接落在真实招聘环节中：**AI 求职推荐**、**人岗匹配分析（简历筛选）**、**AI简历质量评估**三个场景均可在后台可视化配置提示词与模型，属于可管控、可落地的企业级 AI 能力。

**适用场景：** 企业招聘官网、集团/多公司招聘门户、HR 批量简历筛选、求职者智能找岗与简历优化等。

## 界面与入口

| 端 | 入口路由 | 说明 |
| :---: | :---: | :--- |
| 招聘官网 | `/zhaopin` | 首页、岗位列表/详情、搜索、公司详情、登录注册 |
| 求职者中心 | `/zhaopin/usercenter` | 简历中心、投递管理、收藏/屏蔽岗位、**AI 求职**、消息沟通 |
| HR 工作台 | `/zhaopin/hrcenter` | 收到的简历（含 AI 人岗匹配分析）、我的岗位/公司、沟通 |
| 管理后台 | `/admin` | 总览、岗位/公司/用户管理、日志、**提示词与模型配置** |

> 界面截图待补充（当前仓库暂无截图资源）。

## AI 能力集成（核心亮点）

AI 引擎位于独立的 `agent/` 包中，既可由 Django 后端直接导入调用，也可作为命令行工具独立运行。三个 AI 场景均已在后端与前端完成接线。

### 1. AI 求职智能推荐

- 面向求职者：官网顶部「AI 求职」入口，触发后异步执行管线，前端轮询进度并展示结果。
- 管线为 **粗召回 → 过滤 → 多信号匹配排序**：结合关键词/意向/BM25/向量召回，过滤屏蔽、下架、已结束面试的岗位，再综合 **LLM、Embedding、Rerank、规则** 四类信号打分排序。
- 默认权重：LLM `0.35`、Rerank `0.20`、规则 `0.22`、向量 `0.08`，可通过提示词配置调整。
- 每位求职者仅保留最近一次任务（`b_ai_job_latest`），避免历史数据堆积。

### 2. 人岗匹配分析（AI 简历筛选）

- 求职者投递简历后，后台守护线程自动触发分析，结果写入 `b_match_result`，已分析过的投递不重复分析。
- 基于 **LangGraph StateGraph + ChatOpenAI**，从 **匹配度、优势、劣势、风险点、汇总分析** 五个维度评分并给出结论。
- HR 在「收到的简历」列表中直接查看分析结果，并支持重新分析（`rematch`）。

### 3. AI简历质量评估

- 按 AI 原则（情境/任务/行动/结果）从五个维度打分（1–5 分），输出等级（高/中/低）与具体优化建议。
- 采用**独立子进程**执行，避免阻塞简历保存接口；结果写入 `b_resume_quality_result`。

### 4. 可视化 AI 配置

- **模型配置**：支持 LLM、OCR、文生图、Embedding、Rerank 五类模型，可设置服务商、`base_url`、模型名、API Key（脱敏展示）、超时与温度，并指定同类默认项。
- **提示词配置**：按场景（人岗匹配 / 简历质量评估 / AI 岗位搜索）与维度分别维护提示词，支持启停。
- 数据库中无配置时自动回退到项目根目录 `.env` 中的环境变量，开箱即用。

**架构示意：**

```
┌───────────────────────────────────────────────────────────────┐
│  openATS Web (Vue 3 + Vite :5178)                            │
│  ┌───────────────┬───────────────┬────────────────────────┐   │
│  │ 招聘官网       │ HR 工作台      │ 管理员后台              │   │
│  │ /zhaopin      │ /zhaopin/     │ /admin                 │   │
│  │               │ hrcenter      │ 提示词 / 模型配置        │   │
│  │ 求职者中心     │ 收到的简历     │ 岗位 / 公司 / 用户       │   │
│  │ AI 求职入口    │ AI 人岗匹配    │ 日志 / 系统信息          │   │
│  └───────────────┴───────────────┴────────────────────────┘   │
└────────────────────────────┬──────────────────────────────────┘
                             │ REST API（BASE_URL → :9003）
┌────────────────────────────▼──────────────────────────────────┐
│  Django Backend (:9003) + SQLite                              │
│  • /ats/index/*  前台接口   • /ats/admin/*  后台接口        │
│  • 操作日志中间件  • AI 任务触发服务（异步 / 子进程）           │
└────────────────────────────┬──────────────────────────────────┘
                             │ 导入调用 / 子进程
┌────────────────────────────▼──────────────────────────────────┐
│  agent/  AI 引擎                                               │
│  ai_search_jd_engine.py          AI 求职：召回 → 过滤 → 多信号排序     │
│  resume_jd_matcher.py     人岗匹配（LangGraph）                │
│  resume_quality_evaluator.py AI 简历质量评估                  │
│  ai_model_config.py        LLM / Embedding / Rerank / OCR 配置  │
└──────────────────────────────────────────────────────────────┘
```

## 功能特性

### 招聘官网与求职者中心

- 官网首页、岗位列表与详情、岗位搜索、公司详情、登录/注册
- 简历中心（简历编辑、AI 质量评估）、投递记录管理
- 岗位收藏与屏蔽、消息沟通、个人设置
- **AI 求职**：一键触发智能岗位推荐，实时查看进度与推荐结果

### HR 工作台

- 收到的简历列表（含 **AI 人岗匹配** 五维度分析，支持重新分析）
- 我的岗位、我的公司、招聘沟通管理
- 求职者/招聘方身份可切换（顶部导航「我要招人」）

### 管理员后台

- 总览看板、岗位管理、公司管理、分类与标签管理
- 简历管理、用户管理、海报与公告管理
- 操作日志、系统信息
- **AI 配置**：模型配置、提示词配置

## 技术栈

### 后端

- **Python 3.12**、**Django**、Django REST Framework、django-cors-headers
- **SQLite** 数据库（零配置启动）
- Pillow（图片处理）、psutil（系统信息）
- **LangGraph / LangChain**（OpenAI、Anthropic）、langgraph-checkpoint-sqlite
- python-dotenv（环境变量配置）

### 前端

- **Vue 3**、Vue Router 4、Pinia（含持久化）
- **Vite 4**、TypeScript 4.9、Less
- **Ant Design Vue 3**、@vueuse/core
- Axios（统一请求封装）、ESLint / Prettier / Stylelint

### AI 引擎

- `agent/` 独立 Python 包，后端直接导入 + 命令行双模式
- OpenAI 兼容接口，支持 LLM / Embedding / Rerank / OCR 多类型模型
- 提示词与模型配置存库，后台可视化维护

## 快速开始

### 环境要求

- Python 3.12+
- Node.js 20+ 与 npm

### 1. 安装 Python 依赖

在项目根目录执行：

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

项目使用 SQLite，已提供初始迁移文件：

```bash
cd backend
python manage.py migrate
```

### 3. 启动后端

```bash
# 仍在 backend 目录下，监听 9003 端口
python manage.py runserver 0.0.0.0:9003 --noreload
```

### 4. 启动前端

新开一个终端：

```bash
cd frontend
npm install
npm run dev -- --port 5178 --host 0.0.0.0
```

> 前端 `frontend/src/store/constants/api.ts` 中的 `BASE_URL` 默认指向 `http://127.0.0.1:9003`，请保持后端端口一致。

### 5. 访问系统

- **招聘官网**：http://127.0.0.1:5178/zhaopin
- **前台登录**：http://127.0.0.1:5178/zhaopin/login
- **HR 工作台**：http://127.0.0.1:5178/zhaopin/hrcenter
- **管理后台登录**：http://127.0.0.1:5178/adminLogin

### 后端说明

Django 后端位于 `backend/`，业务代码在 `backend/ats/`（Django app 名为 `ats`），项目配置在 `backend/config/`。

- **数据库**：SQLite，文件为 `backend/data/db.sqlite3`（若本地仓库无 `data/` 目录，以 `settings.py` 中 `DATABASES` 配置为准），无需单独安装数据库服务。
- **业务表**：统一使用 `b_` 前缀（如 `b_user`、`b_jd`、`b_resume`），表名由模型的 `db_table` 显式指定，与 Django app 名无关。
- **上传文件**：保存在 `backend/data/upload/`，通过 `MEDIA_URL = /upload/` 对外提供，前端请求路径无需调整。
- **接口前缀**：前台 `/ats/index/*`、后台 `/ats/admin/*`、Django 管理后台 `/admin/`；前端 `frontend/src/api/` 下的路径与此一致。页面路由（`/zhaopin`、`/admin` 等）由 Vue Router 管理，不受接口前缀影响。
- **跨域**：开发期使用 `django-cors-headers` 允许所有来源携带凭证访问；生产环境应收紧 `CORS_ALLOWED_ORIGINS`。
- **常用命令**：在 `backend/` 下执行 `python manage.py check`、`python manage.py migrate`（迁移文件已入库，无需 makemigrations）。
- **演示数据**：`backend/data/` 下提供 `insert_*.py` 种子脚本，可按 README「演示账号」章节用 `hr123` / `admin123` 测试。
- **注意事项**：登录接口 `POST /ats/index/user/login` 成功返回 token，后续请求按认证中间件要求携带；模型含多对多字段时，更新请求需设置 `explode`；多对多查询可通过 `related_name` 设置别名，外键字段自动带 `_id` 后缀。

<details>
<summary>从旧版本升级（app 曾名为 myapp）</summary>

若数据库来自 app 名为 `myapp` 的旧版本，需先同步 Django 内部记录，否则会误判为未迁移：

```sql
update django_migrations set app='ats' where app='myapp';
update django_content_type set app_label='ats' where app_label='myapp';
```

业务表名不依赖 app 名，无需改名。

</details>

### 演示账号

| 角色 | 用户名 | 密码 |
| :---: | :---: | :---: |
| 求职者 / 招聘方 | `hr123` | `hr123` |
| 平台管理员 | `admin123` | `admin123` |

> `hr123` 已设为招聘方身份，登录后顶部显示「我要招人」，可进入 HR 工作台。

## AI 配置说明

进入管理后台 `/admin`：

- **模型配置**（`/admin/modelConfig`）：新增 LLM / Embedding / Rerank 等模型，填写 `base_url`、模型名与 API Key，并设为默认项。
- **提示词配置**（`/admin/promptConfig`）：按场景与维度维护 AI 岗位匹配、人岗匹配、AI 简历评估所使用的提示词。

也可在项目根目录创建 `.env`，提供 `LLM_API_KEY` 等环境变量；数据库中没有配置时引擎会自动回退读取这些变量。

## 项目结构

```
openATS/
├── agent/                          # AI 引擎（可被 Django 与命令行调用）
│   ├── ai_search_jd_engine.py              # AI 求职：召回 / 过滤 / 多信号排序
│   ├── resume_jd_matcher.py         # 人岗匹配（LangGraph）
│   ├── resume_quality_evaluator.py   # AI 简历质量评估
│   ├── ai_model_config.py            # 模型配置读取（数据库 / .env）
│   └── log/                          # AI 引擎日志（agent.log）
├── backend/                         # Django 后端
│   ├── manage.py
│   ├── config/settings.py            # SQLite、CORS、中间件、日志配置
│   ├── log/                          # 后端运行日志（backend.log）
│   ├── ats/
│   │   ├── models.py                 # 业务与 AI 数据表
│   │   ├── urls.py                   # /ats/index/* 与 /ats/admin/*
│   │   ├── views/                    # 前台与后台视图
│   │   ├── middlewares/              # 操作日志中间件
│   │   ├── *_service.py              # AI 任务触发服务
│   │   └── migrations/               # 初始迁移（开箱即 migrate）
│   └── data/                         # 运行时数据（db.sqlite3 / upload/，不入库）
├── frontend/                            # Vue 3 前端
│   ├── src/
│   │   ├── api/                      # 接口封装（shared.ts 工厂函数）
│   │   ├── router/                   # 三端路由定义
│   │   ├── store/                    # Pinia 状态管理
│   │   ├── utils/http/axios/         # 请求与响应封装
│   │   └── views/                    # index / index/user / admin 页面
│   ├── tooling/vite/                 # Vite 插件与构建配置
│   └── log/                          # 前端日志（frontend.log）
├── requirements.txt                # Python 依赖
└── Readme.md / README_en.md        # 中英文文档
```

## 开发命令

```bash
# 后端
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 0.0.0.0:9003 --noreload

# 前端
cd frontend
npm install
npm run dev
npm run build

# 需要把日志写入文件时（日志落在本端 log/ 目录）
npm run dev:log      # frontend/log/frontend.log
npm run build:log    # frontend/log/frontend.log
```

## 日志目录

运行日志按端分类存放，均被 `.gitignore` 中的 `*.log` 忽略：

| 目录 | 内容 | 产生方式 |
| :--- | :--- | :--- |
| `backend/log/` | `backend.log`（Django 请求/异常日志）、`job-server.log`（历史 runserver 日志） | `settings.py` 的 `LOGGING` 配置自动写入 |
| `frontend/log/` | `frontend.log` | `npm run dev:log` / `build:log` 写入 |
| `agent/log/` | `agent.log` | 导入 `agent` 包时由 `agent/log_config.py` 自动挂载 |

后端业务日志（操作记录、错误记录）仍写入数据库，与上表文件日志互为补充。

## 路线图

- [ ] AI 求职结果的解释与用户反馈闭环
- [ ] 简历批量筛选与排序看板
- [ ] 接入更多模型服务商与本地模型
- [ ] AI 辅助生成与优化岗位 JD
- [ ] 面试安排与提醒自动化
- [ ] 招聘官网多语言支持

## 语言切换

- [English README](README_en.md)
- [中文 README](Readme.md)

---

<p align="center">
  <em>openATS：AI 驱动的企业招聘系统 —— 招聘官网 · HR 工作台 · 管理后台</em>
</p>

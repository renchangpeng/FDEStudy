# AI 电商竞品分析助手

## 1. 项目介绍

AI 电商竞品分析助手是一个基于 Python 和 FastAPI 开发的智能业务分析系统。

项目主要用于管理商品及商品评论数据，并逐步引入大语言模型，实现商品评论分析、用户情感识别、竞品分析等功能。

本项目作为个人 AI FDE 学习项目，通过模拟企业真实业务场景，实践 AI 应用开发、Agent、RAG 和企业系统集成。

## 2. 项目目标

- 掌握 Python AI 后端开发。
- 掌握大语言模型 API 集成。
- 掌握 Agent 和 RAG 技术。
- 实现 AI 与企业业务系统的集成。
- 具备独立部署和交付 AI 应用的能力。

## 3. 技术栈

| 技术       | 用途         |
| -------- | ---------- |
| Python   | 后端开发语言     |
| FastAPI  | Web API 框架 |
| Pydantic | 数据校验       |
| MySQL    | 业务数据存储     |
| Git      | 版本管理       |

## 4. 项目功能

### V0.1 基础功能

- [ ] 商品信息管理
- [ ] 商品评论管理
- [ ] 商品查询接口
- [ ] 统一异常处理
- [ ] 请求日志记录

### 后续规划

- [ ] 大语言模型接入
- [ ] AI 商品评论分析
- [ ] RAG 知识库
- [ ] Agent 工具调用
- [ ] MCP 服务集成
- [ ] 自动生成竞品分析报告

## 5. 项目目录

```text
ai-fde-ecommerce/
├── app/
│   ├── main.py
│   ├── api/
│   ├── models/
│   └── schemas/
├── README.md
├── pyproject.toml
└── .gitignore
```

## 6. 环境要求

- Python 3.11+
- uv
- Git

## 7. 安装与运行

### 克隆项目

```bash
git clone <项目仓库地址>
cd ai-fde-ecommerce
```

### 创建虚拟环境

```bash
uv venv
```

### 安装依赖

```bash
uv sync
```

### 启动服务

```bash
uv run uvicorn app.main:app --reload
```

### 访问接口文档

启动成功后访问：

```text
http://127.0.0.1:8000/docs
```

## 8. 开发计划

- 第一阶段：基础 API 开发
- 第二阶段：大模型 API 集成
- 第三阶段：RAG 知识库开发
- 第四阶段：Agent 与 MCP 集成
- 第五阶段：企业级部署与交付

## 9. 项目说明

本项目为个人学习及技术实践项目，后续将持续迭代完善。

## 10. API 接口说明

### 商品列表接口
- 请求方式：GET
- 请求地址：/products
- 返回内容：商品基础信息列表

### 商品查询接口

- 请求方式：GET
- 请求地址：/products/{product_id}
- 请求参赛： product_id
- 返回内容： 商品详细信息

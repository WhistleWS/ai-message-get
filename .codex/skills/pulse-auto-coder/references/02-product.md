# Product Requirements

# AI & GitHub Pulse 产品需求文档 (PRD) v3.0

## 1. 产品概述
### 1.1 产品定义
一个高信息密度的 AI 技术情报站，每日自动聚合 AI 领域全球热门资讯与 GitHub 周榜，支持深度技术追溯与个人知识沉淀。

### 1.2 核心价值
- **去噪：** 只有高热度或高技术价值的内容才会被收录。
- **高效：** 针对硬核内容提供 AI 摘要，普通内容“粗暴”展示，降低认知负担。
- **可追溯：** 支持按日期翻页查看历史，支持关键词全站检索。

---

## 2. 数据采集矩阵 (Data Sources)

| 分类 | 核心来源 | 频率 |
| :--- | :--- | :--- |
| **学术/架构** | arXiv (cs.AI/LG/CL), Hugging Face Daily Papers, Paper with Code | 每日 |
| **工程/项目** | GitHub Trending (Weekly/Daily), OSS Insight | 每日 |
| **社区/讨论** | Reddit (r/LocalLLaMA, r/AI_Agents), Hacker News, Twitter (AI Circle) | 6h/次 |
| **行业/快讯** | OpenAI/Anthropic/Kimi 官方博客, 机器之心, 量子位, TLDR AI | 每日 |

---

## 3. 核心功能与逻辑设计

### 3.1 “粗暴式”数据处理逻辑 (Efficiency First)
为了平衡成本与效率，系统根据内容来源执行不同的预处理：

1.  **普通资讯 (Reddit/X/新闻):** - **标题：** 直接使用原始标题；若无标题则截取正文前 50 字符。
    - **摘要：** 不生成 AI 摘要，直接展示原始截断文本。
2.  **硬核内容 (GitHub 周榜/深度论文):**
    - **标题：** 原始标题。
    - **摘要：** **触发 LLM 生成**。要求：30 字以内，直击核心价值（如：解决了什么架构问题、技术栈是什么）。
3.  **去重：** 基于 URL 唯一索引入库，相同内容的跨平台报道进行语义聚合（可选）。

### 3.2 UI 展示与交互
- **分级卡片样式：**
    - **精选卡片 (GitHub/Paper):** 宽卡片，包含 AI 摘要、Star 数、技术标签。
    - **普通卡片 (News/Social):** 紧凑列表，仅标题和来源图标。
- **来源筛选器：** 顶部提供 Tab 或下拉菜单，支持按来源（GitHub, Arxiv, Reddit 等）一键过滤展示。
- **翻页与归档：** 提供日历组件，支持跳转到过去任意一天的信息流（URL 路由：`/archive/YYYY-MM-DD`）。
- **收藏系统：** - 支持点击“收藏”图标。
    - 支持创建多级“收藏文件夹”（如：Agent, RAG, 架构演进）。
- **全站搜索：** 关键词检索，覆盖标题、内容及 GitHub 项目描述。

---

## 4. 技术架构建议

### 4.1 技术栈 (Tech Stack)(待确定)


### 4.2 数据库表设计简述 (Items Table)
- `id`: UUID (Primary Key)
- `title`: String (Processed Title)
- `content`: Text (Raw Description)
- `summary`: Text (LLM Summary, nullable)
- `source`: String (e.g., 'github', 'arxiv', 'reddit')
- `category`: Enum (e.g., 'Weekly', 'Paper', 'General')
- `url`: String (Unique Index)
- `created_at`: DateTime

---

## 5. 待补充与后续迭代
1.  **Paper-to-Code 自动关联：** 检测论文条目并自动抓取其对应的 GitHub 链接。
2.  **订阅推送：** 每日 Top 3 热点通过 Webhook 推送至飞书/钉钉。
3.  **本地模型摘要：** 若流量增大，考虑在本地服务器部署 Ollama 运行摘要任务以完全节省 Token 费。

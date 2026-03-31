# UX 设计稿：AI & GitHub Pulse (Daily.dev 启发版)

## 1. 设计目标 (Design Goals)
* **高密度与低噪音**：在单屏内展示尽可能多的有效信息，同时通过留白和一致性消除视觉杂乱。
* **多维聚合**：将 AI 新闻、学术论文、GitHub 项目统一在同一种视觉语言下。
* **极致阅读效率**：支持 30 字摘要的快速扫视，提供“一键收藏”到自定义目录的功能。

---

## 2. 信息架构 (Information Architecture)

### A. 侧边导航栏 (Global Sidebar)
* **核心视图**：My Feed (综合流), Trending (热门), Recent (最近更新)。
* **来源筛选**：AI News, ArXiv Papers, GitHub Trending。
* **个人空间 (My Space)**：
    * Bookmarks (所有收藏)
    * Custom Folders (用户自定义文件夹，如：LLM, Frontend, Career)。
* **状态统计**：今日消耗 (API Cost), 已读数量。

### B. 顶部控制栏 (Header)
* **全局搜索**：支持标题与摘要检索。
* **视图切换**：Grid (网格，类似 Daily.dev) / List (列表，类似 Hacker News)。
* **排序规则**：Newest (最新), Popular (最热), AI Score (AI 推荐分)。

---

## 3. 核心组件：标准化卡片 (The Unified Card)

为了解决“杂乱感”，所有来源的内容必须套用以下标准化结构：

| 区域 | 元素 | 视觉表现 |
| :--- | :--- | :--- |
| **顶部 (Header)** | 来源图标 + 名称 | 极小 Favicon + 12px 浅灰色文字 |
| **主体 (Body)** | 标题 (Title) | 16px Semibold, 深色 (#111827), 最多 2 行 |
| **摘要 (Summary)** | AI 30字简报 | 14px Regular, 中灰 (#4A5563), Line-clamp: 3 |
| **底部 (Footer)** | 元数据 + 交互 | 标签 (Tag), Star数/引用数, 时间戳, 收藏按钮 |

---

## 4. 最终版低保真线框图 (Final Lo-Fi Wireframe)

```text
________________________________________________________________________________________________
|  [PULSE AI]        |  [ 🔍 Search topics, papers, or repos... (/) ]            [ ⚙️ ] [ 👤 ] |
|____________________|________________________________________________________________________|
|                    |                                                                        |
|  [🏠] My Feed      |  [ Filter: All Sources ▾ ] [ Sort: Trending ▾ ] [ View: Grid / List ]  |
|  [🔥] Popular      |  --------------------------------------------------------------------  |
|                    |                                                                        |
|  SOURCE            |  [ CARD: PAPER ]              [ CARD: AI NEWS ]         [ CARD: GITHUB ] |
|  [📄] Papers       |  --------------------------   -----------------------   -------------- |
|  [🐙] GitHub       |  | [Icon] ArXiv           |   | [Icon] TechCrunch     |   | [Icon] GH    |
|  [🌐] AI News      |  | **Scaling Laws for..** |   | **OpenAI GPT-5 Leak** |   | **FluxTrace**|
|                    |  | ---------------------- |   | --------------------- |   | ------------ |
|  FOLDERS        [+]|  | AI 摘要：研究了模型在 |   | AI 摘要：传闻 GPT-5  |   | [★ 1.2k]     |
|  [📁] LLM Tech     |  | 极小参数下的表现...   |   | 将于夏季发布，支持... |   | [TypeScript] |
|  [📁] Career       |  | [#DeepLearning]    [❤] |   | [#LLM] [#OpenAI]   [❤] |   | [#Tool]   [❤] |
|  [📁] Frontend     |  --------------------------   -----------------------   -------------- |
|                    |                                                                        |
|  STATS             |  [ CARD: AI NEWS ]            [ CARD: GITHUB ]          [ CARD: PAPER ]  |
|  API: $0.05/day    |  --------------------------   -----------------------   -------------- |
|  Read: 12/45       |  | [Icon] DeepSeek        |   | [Icon] GH             |   | [Icon] ArXiv |
|                    |  | **DeepSeek-V3 Open..** |   | **shadcn/ui update** |   | **LoRA Pro..**|
|                    |  | ---------------------- |   | --------------------- |   | ------------ |
|                    |  | AI 摘要：V3 模型正式开 |   | AI 摘要：新增了 5 个  |   | [PDF] [Code] |
|                    |  | 源，性能比肩 GPT-4o.. |   | 核心组件，优化了...   |   |              |
|                    |  | [#OpenSource]      [❤] |   | [#React] [#UI]     [❤] |   | [#Tuning] [❤] |
|____________________|  --------------------------   -----------------------   -------------- |
# AI Hotspot Aggregator Expansion Design

## Goal

在现有 AI & GitHub Pulse 项目上，升级为一个混合型 AI 热点资讯网站：同时覆盖新闻热度与开发者信号，支持中英文 UI 与内容切换，来源显著扩容，摘要默认可输出中文，并保持现有深色高密度信息板风格。

## Product Direction

这版产品不是单纯的新闻聚合页，也不是只面向开发者的工具榜单。它是一个混合型热点站，首页既要看到模型发布、行业新闻、官方博客，也要看到 GitHub、论文、Hacker News、Reddit 和 X 上的高信号讨论。

核心体验目标：

- 一屏快速扫到今天最重要的 AI 热点
- 新闻热度和开发者信号都能看，但不会混成噪音
- 用户可以在中文和英文之间切换，UI 和内容同步变化
- 收藏、文件夹、来源筛选和搜索都保持真实可用

## Constraints

- 延续当前前端风格和 `ux.md`，不重做视觉语言
- 前端仍然只通过后端 API 读取聚合后的数据
- 采集实现必须以可持续、可降级为原则
- `X/Twitter` 作为核心源，但实现上不能把系统绑定到某一个脆弱客户端；需要能力探测和降级
- 测试必须覆盖新增聚合层、双语层、来源扩展和前端关键交互

## Architecture

### 1. Unified Aggregation Pipeline

新增统一聚合管道：

`SourceAdapter -> RawSignal -> NormalizedSignal -> Enrichment -> Summary -> Persistence -> API Projection`

其中：

- `SourceAdapter` 负责来源抓取与来源特定字段提取
- `RawSignal` 保留每个来源的原始标题、正文、互动量、作者、URL、时间戳
- `NormalizedSignal` 统一到站内内容模型
- `Enrichment` 负责标签、去重、热度分、语言识别、跨源聚合
- `Summary` 负责生成双语标题与双语摘要
- `Persistence` 负责写入数据库
- `API Projection` 负责按首页分区、搜索、归档、收藏视图投影

这样前端永远只面对统一的信号模型，不直接感知各来源差异。

### 2. Source Adapter Model

按来源建立独立 adapter，首批目标：

- GitHub Trending
- Hacker News
- arXiv
- OpenAI Blog
- Anthropic Blog
- Hugging Face Papers
- Reddit
- X/Twitter

每个 adapter 实现统一接口：

- `source_name`
- `fetch_raw_items()`
- `supports_auth()`
- `is_enabled(settings)`

对有认证依赖的来源：

- 没有配置时不会中断全站
- adapter 自己报告 `disabled` 或 `degraded`
- 聚合层只处理可用来源

### 3. Data Model

现有 `Item` 模型升级为聚合信号模型，新增这些字段：

- `title_en`
- `title_zh`
- `summary_en`
- `summary_zh`
- `content`
- `source`
- `source_kind`
- `language`
- `author`
- `engagement_score`
- `heat_score`
- `canonical_url`
- `external_id`
- `section`
- `tags`
- `dedupe_key`

收藏、文件夹与归档仍基于聚合后的统一 item。

### 4. Scoring And Dedupe

第一版热度排序不追求复杂机器学习，而是明确、可解释：

- 来源权重：官方博客、GitHub、论文、HN、Reddit、X 各自不同
- 时间衰减：越近权重越高
- 互动量归一化：stars、points、comments、upvotes、likes 等映射到统一互动分
- 相关性加权：如果命中高优先级 AI 主题词，额外加权
- 跨源聚合加权：同一热点被多个来源提及则提高排序

去重规则：

- 首先按 canonical URL
- 其次按 normalized title 相似度
- 最后按来源特定 ID

### 5. Language Layer

系统支持两层语言切换：

- UI 语言：导航、按钮、筛选器、分区标题、空态文案等
- 内容语言：标题与摘要跟随 UI 语言同步切换

内容语言规则：

- 存原文标题和原文内容
- 对热点信号生成双语标题和双语摘要
- 默认首页优先展示中文内容
- 切换到英文时使用英文标题和英文摘要

第一版摘要策略：

- 论文、GitHub、官方博客、HN 高热帖子生成双语摘要
- 普通快讯、低价值帖子优先保留截断原文

### 6. Homepage Structure

首页采用混合型热点站结构，但仍延续当前深色高密度板式：

- Top Signals：全站最重要的热点
- News：新闻与官方博客
- Papers：论文与 Hugging Face Papers
- GitHub：仓库与工具链
- Community：HN、Reddit、X

这不是完全独立的多页，而是聚合首页中的分区块。顶部导航仍保留：

- My Feed
- Trending
- Recent
- Bookmarks

来源筛选与区块分层可以同时存在。

### 7. Frontend UX

前端沿用当前风格和 `ux.md`，不推倒重来。

本轮新增 UX 能力：

- 明确可见、始终存在的收藏按钮
- 中英文切换开关
- 分区首页
- 社区信号模块
- 收藏夹在侧栏真实可交互
- 标题、区块名、筛选器和内容随语言切换

视觉约束：

- 保持当前深色、克制、高密度的 Daily.dev 风格
- 不新增营销式 hero
- 不引入另一套品牌色或大面积新布局

### 8. API Surface

现有 API 扩展为：

- `GET /api/feed`
- `POST /api/feed/refresh`
- `GET /api/feed/sections`
- `GET /api/search`
- `GET /api/archive`
- `GET /api/stats`
- `GET /api/folders`
- `POST /api/bookmarks/{item_id}`
- `GET /api/sources/status`

查询参数增加：

- `lang`
- `view`
- `section`
- `source`
- `sort`
- `window`
- `bookmarked`
- `folder`

### 9. X/Twitter Strategy

`X/Twitter` 本轮作为核心源，但采用“能力层 + 降级策略”：

- 支持通过配置启用增强抓取
- 支持高信号账号池和 AI 热门关键词扩展
- 支持对返回结果做统一评分
- 若凭证缺失或能力不可用，该来源自动降级，不影响其余来源

实现会参考 `last30days-skill` 的思想：

- 多信号抓取
- 关键词扩展
- 高信号账号
- 统一相关性排序

但不会强绑定到那套仓库中的特定第三方实现细节。

## Testing Strategy

必须覆盖：

- source adapter 单测
- 聚合/去重/热度打分单测
- 双语摘要与语言切换单测
- feed sections API 集成测试
- 收藏与文件夹过滤测试
- 前端语言切换和收藏按钮测试
- e2e 验证首页分区、语言切换、收藏、来源过滤

## Delivery Scope For This Iteration

本轮必须完成：

- 聚合管道第一版
- 新来源接入
- 双语内容模型与中英文切换
- 中文摘要默认可用
- 首页分区
- 收藏按钮与收藏夹真实可用
- 全量测试通过

本轮不做：

- 登录和多用户
- 推送订阅
- 推荐系统
- 管理后台

## Risks

- `X/Twitter` 的可持续抓取能力最不稳定
- 双语摘要会提高处理成本
- 来源一多后，热度分算法如果不做规范会变成黑盒
- 首页分区和全局混排之间需要保持一致规则，避免用户困惑

## Recommended Execution Order

1. 扩展聚合数据模型
2. 接入新来源 adapter
3. 接入双语摘要层
4. 建立统一 sections/feed projection
5. 改造前端为双语 + 分区首页
6. 回归测试与 e2e
7. 做产品复盘，补最值的后续能力

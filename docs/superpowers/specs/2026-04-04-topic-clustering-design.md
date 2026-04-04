# Topic Clustering Projection Design

## Goal

在不破坏现有 `Item` 存储、搜索、归档和收藏接口的前提下，把首页从“原始条目列表”升级成“热点故事视图”。

## Decision

本轮不在数据库层引入新的 `story` 表，也不改后端现有 `/api/feed` 契约。聚类逻辑收在首页投影层：

- 后端继续返回标准化后的 `items`
- 前端 `buildFeedSections()` 在构建首页分区时，把相近条目收成一个 topic card
- topic card 仍复用现有 `FeedItem` 渲染协议，只增加可选聚合字段

这样可以避免：

- 搜索、归档和收藏 API 回归风险
- 本地旧数据库 schema 再次扩容
- 现有测试矩阵大面积重写

## Clustering Rules

聚类使用启发式规则，而不是重型 NLP：

1. 先按 URL 去重
2. 再按英文标题 token 相似度聚合
3. 只有在至少命中两个高价值 token 时才合并

聚类后的卡片保留：

- 主条目标题与摘要
- 相关来源列表
- 关联信号数量
- 上榜原因

## Ranking Reasons

每个 topic card 最多显示 3 条理由：

- `Cross-source momentum` / `多源共振`
- `Official signal` / `官方信号`
- `High engagement` / `社区热度高`
- `Breaking in 24h` / `24 小时内爆发`

## UX Scope

只升级首页与分区卡片：

- `Top Signals` 优先显示聚类后的 topic
- `News / Papers / GitHub / Community` 分区也显示聚类后的卡片
- 归档页继续展示原始 item，避免用户失去细节入口

## Verification

必须验证：

- 聚类不会错误吞掉完全不同的内容
- 多来源同题材内容会合并成单个 card
- 卡片能显示来源 chips 与上榜原因
- 单测和 e2e 继续通过

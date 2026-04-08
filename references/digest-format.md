# Clip Digest Format

The digest is a local Markdown report written to `05-素材收集/clip-digest-YYYYMMDD.md`.

## Required Sections

Always render these sections in this order:

1. `## 1. 今日创作建议`
2. `### 1.1 必须要学习的`
3. `### 1.2 必须去实践的`
4. `## 2. 📊 当天收藏总览`
5. `## 3. 全量收藏清单`

## Header

Start with:

```markdown
# 剪藏日报 · YYYY-MM-DD
```

Then include a short overview block with:

- total clip count
- archived item count
- duplicate count
- anomaly count

## Creative Recommendation Format

The recommendation section is for creation decisions, not general reading suggestions.

- `必须要学习的`
  Use for new concepts, frameworks, methodology, official material, and judgment-building content.
- `必须去实践的`
  Use for tools, workflows, tutorials, and hands-on case studies worth reproducing.

Suggested shape:

```markdown
#### 1. 标题 [[剪藏文件/某个文件|↗]]
- ⭐ 星级：⭐️⭐️⭐️⭐️
- 🧾 摘要：frontmatter 中的 summary；缺失则留空
- 🧠 值得学：一句面向当天创作决策的短理由
```

## Overview Format

If there are 3 or more items, render a Mermaid pie chart for category distribution.
If there are fewer than 3 items, render a short bullet list with category counts.

## Full List Format

Group by top-level category in this order:

1. `💡 产品想法`
2. `🛠️ 实战案例`
3. `🔧 工具推荐`
4. `📖 技术教程`
5. `💭 行业观点`
6. `📌 其他`

Each item should keep the historical high-density style:

```markdown
#### 1. 标题 [[剪藏文件/某个文件|↗]]
- ⭐ 星级：⭐️⭐️⭐️⭐️
- 🧾 摘要：frontmatter 中的 summary；缺失则留空
- 🛠️ 值得做：一句下一步动作建议
```

Every full-list item must retain:

- title
- jump link
- star rating
- summary
- creative value assessment

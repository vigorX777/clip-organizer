# Clip Taxonomy

`clip-organizer` keeps the current top-level taxonomy under `剪藏文件/` and only adds a small number of subfolders.

## Top-Level Categories

- `📖 技术教程`
  Tutorial, architecture, explainer, official technical deep dive, methodology.
- `🔧 工具推荐`
  Product, tool, plugin, CLI, Skill, platform, resource recommendation.
- `🛠️ 实战案例`
  Hands-on build log, case study, workflow retrospective, business example.
- `💡 产品想法`
  Commentary, sparks, framing, personal/product insight, topic idea.
- `💭 行业观点`
  Industry trend, market judgment, company move, ecosystem commentary.
- `📌 其他`
  Promotion packs, malformed captures, exceptional artifacts, event material.

## Allowed Subfolders

- `📖 技术教程/知识管理与记忆`
- `🔧 工具推荐/开发环境与编程工具`
- `📌 其他/待复核异常抓取`

No other new subfolders should be introduced by this skill unless the taxonomy is explicitly revised.

## Classification Priority

Apply these rules in order. Earlier rules win ties.

1. `📌 其他`
   Use for malformed clips, README-like artifacts, obvious promotion packs, event bundles, or files missing enough metadata that routing is unreliable.
2. `🛠️ 实战案例`
   Use for build logs, teardown posts, workflow retrospectives, practical case studies, or "how I built/used/deployed" material.
3. `📖 技术教程`
   Use for explainers, guides, architecture or methodology pieces, official deep dives, and posts whose main value is understanding.
4. `🔧 工具推荐`
   Use for tools, skills, CLIs, plugins, products, open source launches, or resource roundups whose main value is adoption.
5. `💭 行业观点`
   Use for trends, industry commentary, company strategy, ecosystem direction, and market judgment.
6. `💡 产品想法`
   Use for everything else that reads as commentary, framing, ideas, or sparks rather than a direct tutorial/tool/case/trend piece.

## Subfolder Signals

- Route to `📖 技术教程/知识管理与记忆` when the clip is mainly about memory systems, Obsidian, personal knowledge management, wiki design, note organization, or memory architecture.
- Route to `🔧 工具推荐/开发环境与编程工具` when the clip is mainly about coding environments, Claude Code, Codex, Cursor, Bun, editors, developer CLI tools, or programming toolchains.
- Route to `📌 其他/待复核异常抓取` when the file is malformed, almost empty, obviously generic, or missing enough metadata that the result should be reviewed manually.

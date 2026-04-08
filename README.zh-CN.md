# clip-organizer

[English](./README.md) | [简体中文](./README.zh-CN.md)

`clip-organizer` 是一个面向本地内容创作系统的剪藏整理 skill。

它的目标是把按日期落盘的收藏收件箱，整理成可长期维护的内容资料库，并输出一份适合内容创作判断的日报。

## 它解决什么问题

当 Web Collector 把内容保存到 `剪藏文件/YYYY-MM-DD/` 后，这个 skill 可以帮你：

- 按你的内容系统分类归档
- 生成创作导向的日报
- 折叠重复收藏，避免同一内容反复出现
- 在你确认预览没问题之前，不移动文件

## 核心能力

这个 skill 主要做四件事：

1. 读取某一天的剪藏收件箱，例如 `剪藏文件/2026-04-05/`
2. 按当前内容系统分类规则判断归属
3. 在 `05-素材收集/` 里生成日报
4. 在正式执行时再归档并清理日期目录

这套日报不是通用书签整理，而是为内容创作服务，重点看：

- 今天哪些内容值得学
- 今天哪些内容值得做
- 当天全部收藏在你的系统里分别属于哪一类

## 目录结构

```text
clip-organizer/
├── README.md
├── README.zh-CN.md
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── digest-format.md
│   └── taxonomy.md
└── scripts/
    ├── build_digest.py
    ├── classify_clip.py
    ├── common.py
    └── organize_clips.py
```

## 默认工作区约定

当前默认面向的工作区是：

`/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目`

约定路径：

- 输入收件箱：`剪藏文件/YYYY-MM-DD/*.md`
- 正式日报：`05-素材收集/clip-digest-YYYYMMDD.md`
- 预览日报：`05-素材收集/clip-digest-YYYYMMDD-preview.md`
- 清单缓存：`剪藏文件/.clip-staging/YYYY-MM-DD-manifest.json`

## 常用命令

预览最新日期目录：

```bash
python3 scripts/organize_clips.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --latest --dry-run
```

预览指定日期目录：

```bash
python3 scripts/organize_clips.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --date 2026-04-05 --dry-run
```

处理全部待整理日期目录：

```bash
python3 scripts/organize_clips.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --all-pending
```

单文件分类检查：

```bash
python3 scripts/classify_clip.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --file "/abs/path/to/file.md"
```

按 manifest 重建日报：

```bash
python3 scripts/build_digest.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --manifest "/abs/path/to/2026-04-05-manifest.json"
```

## 日报输出

当前日报是紧凑型、创作导向格式。

推荐区分两块：

- `值得学`
- `值得做`

推荐区每条目前保留：

- 标题
- 星级
- frontmatter 中的摘要
- 创作价值判断
- 一条短的行动说明

全量区也保持精简字段：

- 标题
- 星级
- frontmatter 中的摘要
- 创作价值判断

如果 frontmatter 字段缺失，就留空，不从正文猜。

## 分类模型

顶层分类：

- `💡 产品想法`
- `🛠️ 实战案例`
- `🔧 工具推荐`
- `📖 技术教程`
- `💭 行业观点`
- `📌 其他`

当前支持的子类：

- `📖 技术教程/知识管理与记忆`
- `🔧 工具推荐/开发环境与编程工具`
- `📌 其他/待复核异常抓取`

详细规则见 [taxonomy.md](./references/taxonomy.md)。

## 当前创作判断口径

这个 skill 不只是判断“有趣不有趣”，而是判断它是否适合进入内容创作系统。

当前价值标签：

- `适合立项写作`
- `适合复现实践`
- `适合补知识`
- `仅作素材储备`

判断时会综合这些信号：

- 是否像实战案例
- 是否包含工具 / 工作流 / 教程信号
- 是否更像框架解释 / 方法论 / 判断类内容
- 是否贴近当前写作系统的选题偏好

## Dry-run 行为

`--dry-run` 是安全模式：

- 不移动任何文件
- 不删除任何日期目录
- 预览中的链接会指向当前真实存在的源文件，而不是未来的归档路径

所以它适合先看日报效果，再决定是否执行正式归档。

## 说明

- 全量日报会折叠重复收藏，只保留一个主展示条目。
- 展示字段优先使用 frontmatter。
- 如果你希望日报里有更完整的摘要或作者信息，建议上游采集阶段就把 `summary` 和 `author` 写进 frontmatter。

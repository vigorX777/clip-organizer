# clip-organizer

[English](./README.md) | [简体中文](./README.zh-CN.md)

`clip-organizer` is a local skill for turning date-based clip inbox folders into a maintained content archive.

It is designed for a workflow where Web Collector saves Markdown clips into `剪藏文件/YYYY-MM-DD/`, and you want a tool that can:

- classify those clips into long-term topic folders
- generate a creator-oriented daily digest
- keep duplicates from polluting the digest
- move files only after you are satisfied with the preview

## What It Does

The skill handles four jobs:

1. Read a date inbox such as `剪藏文件/2026-04-05/`
2. Classify clips into the current content-system taxonomy
3. Generate a daily digest in `05-素材收集/`
4. Optionally archive and clean up the processed date folder

The digest is built for a content creation workflow rather than generic bookmarking. It highlights:

- what is worth learning today
- what is worth trying today
- a categorized view of the full batch

## Folder Structure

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

## Default Workspace Contract

The current default target workspace is:

`/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目`

Expected paths inside that workspace:

- input inbox: `剪藏文件/YYYY-MM-DD/*.md`
- digest output: `05-素材收集/clip-digest-YYYYMMDD.md`
- preview output: `05-素材收集/clip-digest-YYYYMMDD-preview.md`
- manifest cache: `剪藏文件/.clip-staging/YYYY-MM-DD-manifest.json`

## Commands

Preview the newest date folder:

```bash
python3 scripts/organize_clips.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --latest --dry-run
```

Preview a specific date folder:

```bash
python3 scripts/organize_clips.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --date 2026-04-05 --dry-run
```

Process all pending date folders:

```bash
python3 scripts/organize_clips.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --all-pending
```

Classify one file:

```bash
python3 scripts/classify_clip.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --file "/abs/path/to/file.md"
```

Rebuild a digest from a manifest:

```bash
python3 scripts/build_digest.py --workspace "/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目" --manifest "/abs/path/to/2026-04-05-manifest.json"
```

## Digest Output

The current digest format is compact and creator-oriented.

Recommendation sections:

- `值得学`
- `值得做`

Each recommended item currently shows:

- title
- star rating
- summary from frontmatter
- creator-value judgment
- one short action-oriented explanation

The full list keeps the same minimal field set:

- title
- star rating
- summary from frontmatter
- creator-value judgment

If a frontmatter field is missing, the digest leaves it blank rather than guessing from body content.

## Classification Model

Top-level categories:

- `💡 产品想法`
- `🛠️ 实战案例`
- `🔧 工具推荐`
- `📖 技术教程`
- `💭 行业观点`
- `📌 其他`

Subfolders currently supported:

- `📖 技术教程/知识管理与记忆`
- `🔧 工具推荐/开发环境与编程工具`
- `📌 其他/待复核异常抓取`

See [taxonomy.md](./references/taxonomy.md) for the routing rules.

## Current Creator-Oriented Judgments

The skill does not just score clips as "interesting." It tries to judge whether they fit a working content system.

Current value labels:

- `适合立项写作`
- `适合复现实践`
- `适合补知识`
- `仅作素材储备`

These judgments are based on signals such as:

- whether the clip looks like a hands-on case study
- whether it contains workflow/tool/tutorial language
- whether it resembles a framework/explainer/judgment piece
- whether it fits the current topic preferences of the writing system

## Dry-Run Behavior

`--dry-run` is safe:

- no files are moved
- no date folders are deleted
- links in the preview point to the current real source files instead of future archive targets

This is the recommended way to validate digest quality before any archive action.

## Notes

- Duplicate clips are collapsed in the full digest so only one main display remains.
- The skill prefers frontmatter metadata for display fields.
- If you want richer digest summaries, the upstream collector should start writing `summary` and optionally `author` into frontmatter.

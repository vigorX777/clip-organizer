#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from common import (
    ClipRecord,
    DIGEST_CATEGORY_ORDER,
    build_creative_brief,
    display_title,
    display_summary,
    digest_root,
    load_manifest,
    selection_count,
    sort_for_creative_digest,
    workspace_root,
)


def digest_markdown(day: str, records: list[ClipRecord]) -> str:
    total = len(records)
    duplicates = sum(1 for record in records if record.status == "重复收藏")
    anomalies = sum(1 for record in records if record.status == "待复核")
    archived = total - duplicates

    learning_candidates = [
        record
        for record in sort_for_creative_digest(records, "learning")
        if record.status not in {"待复核", "重复收藏"} and record.creative_value_label == "知识摄入"
    ]
    if not learning_candidates:
        learning_candidates = [
            record
            for record in sort_for_creative_digest(records, "learning")
            if record.status not in {"待复核", "重复收藏"}
        ]
    learning_pick = learning_candidates[: selection_count(len(records))]
    chosen_paths = {record.source_path for record in learning_pick}

    execution_candidates = [
        record
        for record in sort_for_creative_digest(records, "execution")
        if record.source_path not in chosen_paths
        and record.status not in {"待复核", "重复收藏"}
        and record.creative_value_label == "实践执行"
    ]
    if not execution_candidates:
        execution_candidates = []
    execution_pick = execution_candidates[: selection_count(len(records))]

    lines: list[str] = []
    lines.append(f"# 剪藏日报 · {day}")
    lines.append("")
    lines.append("## 1. 今日创作建议")
    lines.append("")
    lines.append(f"- 总条目：{total}")
    lines.append(f"- 新归档：{archived}")
    lines.append(f"- 重复收藏：{duplicates}")
    lines.append(f"- 待复核：{anomalies}")
    lines.append("")
    lines.append("### 1.1 必须要学习的")
    lines.append("")
    if learning_pick:
        for index, record in enumerate(learning_pick, start=1):
            lines.extend(render_selected_record(record, "learning", index))
    else:
        lines.append("- 今天没有优先级足够高的知识摄入条目。")
        lines.append("")
    lines.append("### 1.2 必须去实践的")
    lines.append("")
    if execution_pick:
        for index, record in enumerate(execution_pick, start=1):
            lines.extend(render_selected_record(record, "execution", index))
    else:
        lines.append("- 今天没有优先级足够高的实践执行条目。")
        lines.append("")
    lines.append("## 2. 📊 当天收藏总览")
    lines.append("")
    lines.extend(render_overview(records))
    lines.append("## 3. 全量收藏清单")
    lines.append("")
    lines.extend(render_full_list(records))
    return "\n".join(lines).rstrip() + "\n"


def render_selected_record(record: ClipRecord, kind: str, index: int) -> list[str]:
    title = display_title(record)
    summary = display_summary(record) or " "
    lines = [
        f"#### {index}. {render_title_with_jump(record, title)}",
        f"- ⭐ 星级：{record.star_rating}",
        f"- 🧾 摘要：{summary}",
    ]
    if kind == "learning":
        lines.append(f"- 🧠 值得学：{why_today_to_learn(record)}")
    else:
        lines.append(f"- 🛠️ 值得做：{suggested_action(record)}")
    lines.append("")
    return lines


def render_overview(records: list[ClipRecord]) -> list[str]:
    category_counts = Counter(record.category for record in records)
    if len(records) < 3:
        lines = []
        for category in DIGEST_CATEGORY_ORDER:
            count = category_counts.get(category, 0)
            if count:
                lines.append(f"- {category}：{count}")
        lines.append("")
        return lines

    lines = ["```mermaid", "pie showData", '    title "分类分布"']
    for category in DIGEST_CATEGORY_ORDER:
        count = category_counts.get(category, 0)
        if count:
            lines.append(f'    "{category.replace("📖 ", "").replace("🔧 ", "").replace("🛠️ ", "").replace("💡 ", "").replace("💭 ", "").replace("📌 ", "")}" : {count}')
    lines.extend(["```", ""])
    return lines


def render_full_list(records: list[ClipRecord]) -> list[str]:
    records = dedupe_full_list_items([record for record in records if record.status != "重复收藏"])
    grouped: dict[str, dict[str, list[ClipRecord]]] = defaultdict(lambda: defaultdict(list))
    for record in records:
        grouped[record.category][record.subcategory].append(record)

    lines: list[str] = []
    for category in DIGEST_CATEGORY_ORDER:
        subgroups = grouped.get(category)
        if not subgroups:
            continue
        lines.append(f"### {category}")
        lines.append("")
        for subcategory in sorted(subgroups.keys()):
            items = sorted(subgroups[subcategory], key=lambda item: (-max(item.learning_score, item.execution_score), item.title))
            if subcategory:
                lines.append(f"#### {subcategory}")
                lines.append("")
            for index, record in enumerate(items, start=1):
                lines.extend(render_full_record(record, index))
            lines.append("")
    return lines


def dedupe_full_list_items(records: list[ClipRecord]) -> list[ClipRecord]:
    buckets: dict[str, list[ClipRecord]] = defaultdict(list)
    for record in records:
        buckets[dedupe_key(record)].append(record)
    picked: list[ClipRecord] = []
    for bucket in buckets.values():
        best = max(bucket, key=display_completeness)
        picked.append(best)
    return sorted(picked, key=lambda item: (-max(item.learning_score, item.execution_score), item.title))


def dedupe_key(record: ClipRecord) -> str:
    if record.normalized_url:
        return f"url::{record.normalized_url}"
    return f"title::{record.source.strip().lower()}::{record.title.strip().lower()}"


def display_completeness(record: ClipRecord) -> tuple[int, int, int]:
    return (
        len(record.summary),
        len(record.key_points),
        max(record.learning_score, record.execution_score),
    )


def render_full_record(record: ClipRecord, index: int) -> list[str]:
    title = display_title(record)
    summary = display_summary(record) or " "
    lines = [
        f"#### {index}. {render_title_with_jump(record, title)}",
        f"- ⭐ 星级：{record.star_rating}",
        f"- 🧾 摘要：{summary}",
        f"- 💎 价值：{build_creative_brief(record)}",
    ]
    lines.append("")
    return lines


def why_today_to_learn(record: ClipRecord) -> str:
    if record.creative_value_label == "适合立项写作":
        return "它已经接近可立项范围，先补齐背景和判断会更省后续写作成本。"
    if record.category == "📖 技术教程":
        return "这类内容能直接补方法论、框架和概念，不学会影响后续选题判断。"
    if record.category == "💭 行业观点":
        return "这类内容能补赛道判断，帮你决定哪些题值得继续追。"
    return "这条内容对当前创作主题有信息增量，先学能提高后续选题质量。"


def suggested_action(record: ClipRecord) -> str:
    if record.category == "🛠️ 实战案例":
        return "拆流程，按步骤复现一轮，再判断是否值得沉淀成选题。"
    if record.category == "🔧 工具推荐":
        return "先试用核心功能，再记录门槛、成本和适用场景。"
    if record.creative_value_label == "适合立项写作":
        return "补一轮事实链和对照组，评估能否直接进入选题管道。"
    return "先快速浏览并补一条使用判断，决定是继续实践还是转素材储备。"


def render_title_with_jump(record: ClipRecord, title: str) -> str:
    return f"{title} {render_wikilink(record)}"


def render_wikilink(record: ClipRecord) -> str:
    relpath = link_relpath(record)
    vault_path = relpath.replace("\\", "/")
    if vault_path.endswith(".md"):
        vault_path = vault_path[:-3]
    return f"[[{vault_path}|↗]]"


def link_relpath(record: ClipRecord) -> str:
    target_path = Path(record.target_path) if record.target_path else None
    if target_path and target_path.exists() and record.target_relpath:
        return record.target_relpath
    return record.source_relpath


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a clip digest from a manifest file.")
    parser.add_argument("--workspace", help="Workspace root", default=None)
    parser.add_argument("--manifest", required=True, help="Path to manifest JSON")
    parser.add_argument("--output", help="Optional explicit output path")
    args = parser.parse_args()

    workspace = workspace_root(args.workspace)
    manifest_path = Path(args.manifest).expanduser().resolve()
    records = load_manifest(manifest_path)
    day = manifest_path.stem.replace("-manifest", "")
    markdown = digest_markdown(day, records)
    output_path = Path(args.output).expanduser().resolve() if args.output else digest_root(workspace) / f"clip-digest-{day.replace('-', '')}.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable


DEFAULT_WORKSPACE = Path("/Users/vigor/Library/CloudStorage/OneDrive-个人/✒️ 文稿项目")
DATE_DIR_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
TOP_LEVEL_CATEGORIES = [
    "📖 技术教程",
    "🔧 工具推荐",
    "🛠️ 实战案例",
    "💡 产品想法",
    "💭 行业观点",
    "📌 其他",
]
DIGEST_CATEGORY_ORDER = [
    "💡 产品想法",
    "🛠️ 实战案例",
    "🔧 工具推荐",
    "📖 技术教程",
    "💭 行业观点",
    "📌 其他",
]
ALLOWED_SUBCATEGORIES = {
    ("📖 技术教程", "知识管理与记忆"),
    ("🔧 工具推荐", "开发环境与编程工具"),
    ("📌 其他", "待复核异常抓取"),
}


CATEGORY_RULES = {
    "📌 其他": [
        "推广",
        "素材包",
        "活动",
        "发布会",
        "泄露",
        "泄漏",
        "readme",
        "example domain",
        "异常抓取",
        "待复核",
    ],
    "🛠️ 实战案例": [
        "实战",
        "案例",
        "复盘",
        "工作流",
        "搭建",
        "部署",
        "开箱",
        "项目",
        "我开发了",
        "我做了",
        "我的",
        "一键",
    ],
    "📖 技术教程": [
        "教程",
        "指南",
        "原理",
        "详解",
        "方法论",
        "设计模式",
        "architecture",
        "effective",
        "harness",
        "agent",
        "deep dive",
        "文档",
        "技术",
        "engineering",
    ],
    "🔧 工具推荐": [
        "工具",
        "skill",
        "skills",
        "插件",
        "cli",
        "browser",
        "平台",
        "导航",
        "开源",
        "产品",
        "github",
        "tool",
        "prompt",
    ],
    "💭 行业观点": [
        "趋势",
        "行业",
        "生态",
        "ipo",
        "危机",
        "大厂",
        "未来",
        "公司",
        "收缩",
        "战略",
    ],
    "💡 产品想法": [
        "想法",
        "评论",
        "判断",
        "门槛",
        "为什么",
        "思考",
        "洞察",
        "别扭",
        "产品想法",
    ],
}

KNOWLEDGE_MEMORY_KEYWORDS = [
    "obsidian",
    "知识库",
    "知识管理",
    "wiki",
    "记忆",
    "memory",
    "mempalace",
    "大脑",
]
DEVTOOLS_KEYWORDS = [
    "claude code",
    "codex",
    "cursor",
    "bun",
    "cli",
    "vscode",
    "ide",
    "编辑器",
    "开发环境",
    "编程",
]
OFFICIAL_SOURCES = {
    "www.anthropic.com",
    "anthropic engineering",
    "openai",
    "github",
    "docs.github.com",
}
HIGH_VALUE_SOURCES = OFFICIAL_SOURCES | {
    "微信公众平台",
    "新智元",
    "机器之心",
    "量子位",
}
TOPIC_FIT_KEYWORDS = [
    "实战",
    "案例",
    "工作流",
    "拆解",
    "图鉴",
    "路线",
    "对比",
    "选型",
    "成本",
    "判断",
    "翻译",
    "解读",
    "教程",
    "官方",
    "评论",
]
LOW_SIGNAL_SOURCES = {
    "example.com",
}


@dataclass
class ClipRecord:
    frontmatter_title: str
    frontmatter_source: str
    frontmatter_tags: list[str]
    frontmatter_summary: str
    source_path: str
    source_relpath: str
    title: str
    source: str
    source_url: str
    normalized_url: str
    collected_at: str
    tags: list[str]
    generated_title: str
    body_excerpt: str
    has_frontmatter: bool
    category: str = ""
    subcategory: str = ""
    summary: str = ""
    status: str = "pending"
    study_score: int = 0
    practice_score: int = 0
    learning_score: int = 0
    execution_score: int = 0
    topic_fit_score: int = 0
    creative_priority_score: int = 0
    star_rating: str = ""
    classification_reason: str = ""
    study_reason: str = ""
    practice_reason: str = ""
    key_points: list[str] = field(default_factory=list)
    creative_value_label: str = ""
    creative_value_reason: str = ""
    duplicate_of: str = ""
    target_path: str = ""
    target_relpath: str = ""
    notes: list[str] = field(default_factory=list)

    def to_manifest_dict(self) -> dict:
        return asdict(self)


def workspace_root(path: str | None) -> Path:
    return Path(path).expanduser().resolve() if path else DEFAULT_WORKSPACE


def clips_root(workspace: Path) -> Path:
    return workspace / "剪藏文件"


def digest_root(workspace: Path) -> Path:
    return workspace / "05-素材收集"


def staging_root(workspace: Path) -> Path:
    return clips_root(workspace) / ".clip-staging"


def date_dirs(workspace: Path) -> list[Path]:
    root = clips_root(workspace)
    return sorted(
        child for child in root.iterdir() if child.is_dir() and DATE_DIR_RE.fullmatch(child.name)
    )


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    frontmatter_raw = text[4:end]
    body = text[end + 5 :]
    data: dict[str, object] = {}
    current_key: str | None = None
    for raw_line in frontmatter_raw.splitlines():
        line = raw_line.rstrip()
        if not line:
            continue
        if line.startswith("  - ") or line.startswith("- "):
            item = line.split("- ", 1)[1].strip().strip("'\"")
            if current_key == "tags":
                data.setdefault("tags", [])
                cast = data["tags"]
                if isinstance(cast, list):
                    cast.append(item)
            continue
        current_key = None
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        current_key = key
        if not value:
            if key == "tags":
                data[key] = []
            else:
                data[key] = ""
            continue
        clean = value.strip().strip("'\"")
        data[key] = clean
    return data, body


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()
    return text


def make_excerpt(body: str, limit: int = 280) -> str:
    lines = []
    for raw in body.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            continue
        if stripped.startswith("![]("):
            continue
        if stripped.startswith("<"):
            continue
        if stripped.lower().startswith("来源:") or stripped.lower().startswith("原始链接:"):
            continue
        stripped = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", stripped)
        stripped = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", stripped)
        stripped = re.sub(r"<[^>]+>", "", stripped)
        lines.append(stripped)
        if len(" ".join(lines)) >= limit * 2:
            break
    excerpt = clean_text(" ".join(lines))
    if len(excerpt) <= limit:
        return excerpt
    return excerpt[: limit - 1].rstrip() + "…"


def extract_body_title(body: str) -> str:
    for raw in body.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        if stripped == "# 原文":
            continue
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return ""


def title_chars(text: str) -> set[str]:
    cleaned = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "", text.lower())
    return set(cleaned)


def titles_are_consistent(frontmatter_title: str, body_title: str) -> bool:
    if not frontmatter_title or not body_title:
        return True
    front_chars = title_chars(frontmatter_title)
    body_chars = title_chars(body_title)
    if not front_chars or not body_chars:
        return True
    overlap = len(front_chars & body_chars) / max(1, min(len(front_chars), len(body_chars)))
    if frontmatter_title in body_title or body_title in frontmatter_title:
        return True
    return overlap >= 0.35


def load_clip(path: Path, workspace: Path) -> ClipRecord:
    text = path.read_text(encoding="utf-8", errors="ignore")
    frontmatter, body = parse_frontmatter(text)
    frontmatter_title = str(frontmatter.get("title") or path.stem).strip()
    body_title = extract_body_title(body)
    title = frontmatter_title
    if body_title and not titles_are_consistent(frontmatter_title, body_title):
        title = body_title
    source = str(frontmatter.get("source") or "").strip()
    source_url = str(frontmatter.get("source_url") or "").strip()
    normalized_url = str(frontmatter.get("normalized_url") or source_url).strip()
    collected_at = str(frontmatter.get("collected_at") or "").strip()
    frontmatter_summary = str(frontmatter.get("summary") or "").strip()
    tags_value = frontmatter.get("tags") or []
    tags = [str(tag).strip() for tag in tags_value if str(tag).strip()] if isinstance(tags_value, list) else []
    generated_title = str(frontmatter.get("generated_title") or "").strip()
    excerpt = make_excerpt(body)
    return ClipRecord(
        frontmatter_title=frontmatter_title,
        frontmatter_source=source,
        frontmatter_tags=tags,
        frontmatter_summary=frontmatter_summary,
        source_path=str(path.resolve()),
        source_relpath=str(path.resolve().relative_to(workspace)),
        title=title,
        source=source,
        source_url=source_url,
        normalized_url=normalized_url,
        collected_at=collected_at,
        tags=tags,
        generated_title=generated_title,
        body_excerpt=excerpt,
        has_frontmatter=bool(frontmatter),
        notes=(
            [f"标题已从 frontmatter 修正为正文主标题：{body_title}"]
            if body_title and title == body_title and body_title != frontmatter_title
            else []
        ),
    )


def load_date_dir(day_dir: Path, workspace: Path) -> list[ClipRecord]:
    return [load_clip(path, workspace) for path in sorted(day_dir.glob("*.md"))]


def gather_existing_keys(workspace: Path, exclude_dirs: Iterable[Path]) -> tuple[dict[str, str], dict[str, str]]:
    excluded = {str(path.resolve()) for path in exclude_dirs}
    url_index: dict[str, str] = {}
    title_source_index: dict[str, str] = {}
    for path in clips_root(workspace).rglob("*.md"):
        if any(str(path.resolve()).startswith(prefix) for prefix in excluded):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        frontmatter, _ = parse_frontmatter(text)
        normalized_url = str(frontmatter.get("normalized_url") or frontmatter.get("source_url") or "").strip()
        if normalized_url and normalized_url not in url_index:
            url_index[normalized_url] = str(path.resolve())
        title = str(frontmatter.get("title") or path.stem).strip()
        source = str(frontmatter.get("source") or "").strip()
        key = dedupe_title_source(title, source)
        if key and key not in title_source_index:
            title_source_index[key] = str(path.resolve())
    return url_index, title_source_index


def dedupe_title_source(title: str, source: str) -> str:
    compact_title = clean_text(title).lower()
    compact_source = clean_text(source).lower()
    if not compact_title:
        return ""
    return f"{compact_title}::{compact_source}"


def combined_signal_text(record: ClipRecord) -> str:
    pieces = [
        record.title,
        record.generated_title,
        record.source,
        " ".join(record.tags),
        record.body_excerpt,
    ]
    return clean_text(" ".join(pieces)).lower()


def keyword_hits(text: str, keywords: Iterable[str]) -> int:
    return sum(1 for keyword in keywords if keyword.lower() in text)


def classify_record(record: ClipRecord) -> ClipRecord:
    signal_text = combined_signal_text(record)
    low_source = record.source.lower()
    missing_core = not record.title or not record.source or (not record.has_frontmatter and len(record.body_excerpt) < 80)
    anomalous_title = record.title.lower() in {"readme", "example domain"} or "tweet by @" in record.title.lower()
    anomaly_hits = 0
    if missing_core:
        anomaly_hits += 3
    if low_source in LOW_SIGNAL_SOURCES:
        anomaly_hits += 3
    if anomalous_title and not record.tags:
        anomaly_hits += 2
    anomaly_hits += keyword_hits(signal_text, CATEGORY_RULES["📌 其他"])

    scores = {category: keyword_hits(signal_text, keywords) for category, keywords in CATEGORY_RULES.items()}
    if record.source.lower() in OFFICIAL_SOURCES or "anthropic" in record.source.lower():
        scores["📖 技术教程"] += 2
    if "x/twitter" in low_source or "x (formerly twitter)" in low_source:
        scores["🔧 工具推荐"] += 1 if any(tag.lower() in {"skill", "github", "claudecode", "harnessengineering"} for tag in record.tags) else 0
        scores["💡 产品想法"] += 1
    if anomaly_hits >= 3:
        scores["📌 其他"] += anomaly_hits
    if "实战" in record.source_relpath:
        scores["🛠️ 实战案例"] += 3
    if "技术教程" in record.source_relpath:
        scores["📖 技术教程"] += 3
    if "工具推荐" in record.source_relpath:
        scores["🔧 工具推荐"] += 3
    if "产品想法" in record.source_relpath:
        scores["💡 产品想法"] += 3
    if "行业观点" in record.source_relpath:
        scores["💭 行业观点"] += 3
    if "其他" in record.source_relpath:
        scores["📌 其他"] += 3

    priority = TOP_LEVEL_CATEGORIES[::-1]
    category = max(scores, key=lambda key: (scores[key], -priority.index(key)))
    if scores[category] <= 0:
        category = "💡 产品想法"
    subcategory = ""
    if category == "📌 其他" and anomaly_hits >= 2:
        subcategory = "待复核异常抓取"
    elif category == "📖 技术教程" and keyword_hits(signal_text, KNOWLEDGE_MEMORY_KEYWORDS) >= 2:
        subcategory = "知识管理与记忆"
    elif category == "🔧 工具推荐" and keyword_hits(signal_text, DEVTOOLS_KEYWORDS) >= 2:
        subcategory = "开发环境与编程工具"

    record.category = category
    record.subcategory = subcategory
    if subcategory == "待复核异常抓取":
        record.status = "待复核"
    record.summary = summarize_record(record)
    record.classification_reason = classification_reason(record, scores, anomaly_hits)
    record.study_score = score_for_study(record)
    record.practice_score = score_for_practice(record)
    record.learning_score = score_for_learning(record)
    record.execution_score = score_for_execution(record)
    record.star_rating = star_rating_from_scores(record.learning_score, record.execution_score)
    record.study_reason = build_selection_reason(record, kind="study")
    record.practice_reason = build_selection_reason(record, kind="practice")
    return ensure_creative_fields(record)


def summarize_record(record: ClipRecord) -> str:
    if record.body_excerpt:
        return record.body_excerpt
    tag_part = "、".join(record.tags[:3]) if record.tags else "待补充标签"
    return f"{record.title}，标签集中在 {tag_part}。"


def split_summary_points(text: str, limit: int = 5) -> list[str]:
    if not text:
        return []
    normalized = text.replace("：", "。").replace("；", "。").replace("•", "。")
    chunks = re.split(r"[。！？!?\n]", normalized)
    points: list[str] = []
    for chunk in chunks:
        clean = clean_text(chunk)
        if len(clean) < 10:
            continue
        if len(clean) > 60:
            clean = clean[:59].rstrip() + "…"
        points.append(clean)
        if len(points) >= limit:
            break
    return points


def build_key_points(record: ClipRecord) -> list[str]:
    points: list[str] = []
    for tag in record.tags[:2]:
        if tag and tag not in {"--", "by"}:
            points.append(tag)
    for point in split_summary_points(record.summary, limit=3):
        if point not in points:
            points.append(point)
        if len(points) >= 3:
            break
    if not points and record.summary:
        points.append(record.summary)
    return points[:3]


def classification_reason(record: ClipRecord, scores: dict[str, int], anomaly_hits: int) -> str:
    reason = f"命中 {record.category} 规则。"
    if record.subcategory:
        reason += f" 子类为 {record.subcategory}。"
    if anomaly_hits >= 2:
        reason += " 存在异常抓取信号。"
    top_score = scores.get(record.category, 0)
    if top_score:
        reason += f" 主要信号分值 {top_score}。"
    return reason


def score_for_study(record: ClipRecord) -> int:
    base = {
        "📖 技术教程": 7,
        "💭 行业观点": 6,
        "💡 产品想法": 5,
        "🛠️ 实战案例": 5,
        "🔧 工具推荐": 4,
        "📌 其他": 2,
    }.get(record.category, 4)
    text = combined_signal_text(record)
    if record.source.lower() in OFFICIAL_SOURCES or "anthropic" in record.source.lower():
        base += 2
    base += min(2, keyword_hits(text, ["方法论", "原理", "design", "architecture", "harness", "memory"]))
    if record.subcategory == "知识管理与记忆":
        base += 1
    if record.status == "待复核":
        base -= 2
    return max(1, min(base, 10))


def score_for_practice(record: ClipRecord) -> int:
    base = {
        "🔧 工具推荐": 7,
        "🛠️ 实战案例": 7,
        "📖 技术教程": 5,
        "💡 产品想法": 3,
        "💭 行业观点": 2,
        "📌 其他": 1,
    }.get(record.category, 3)
    text = combined_signal_text(record)
    base += min(2, keyword_hits(text, ["搭建", "部署", "一键", "workflow", "开源", "tool", "cli", "skill"]))
    if record.subcategory == "开发环境与编程工具":
        base += 1
    if record.status == "待复核":
        base -= 2
    return max(1, min(base, 10))


def score_for_learning(record: ClipRecord) -> int:
    base = {
        "📖 技术教程": 8,
        "💭 行业观点": 7,
        "🛠️ 实战案例": 6,
        "💡 产品想法": 5,
        "🔧 工具推荐": 4,
        "📌 其他": 2,
    }.get(record.category, 4)
    text = combined_signal_text(record)
    if record.source.lower() in {item.lower() for item in HIGH_VALUE_SOURCES} or "anthropic" in record.source.lower():
        base += 1
    base += min(2, keyword_hits(text, ["方法论", "框架", "原理", "解释", "设计模式", "architecture", "research"]))
    if keyword_hits(text, ["新概念", "为什么", "趋势", "判断", "框架"]) >= 2:
        base += 1
    if record.subcategory == "知识管理与记忆":
        base += 1
    if record.status == "待复核":
        base -= 3
    return max(1, min(base, 10))


def score_for_execution(record: ClipRecord) -> int:
    base = {
        "🛠️ 实战案例": 8,
        "🔧 工具推荐": 7,
        "📖 技术教程": 5,
        "💡 产品想法": 3,
        "💭 行业观点": 2,
        "📌 其他": 1,
    }.get(record.category, 3)
    text = combined_signal_text(record)
    base += min(2, keyword_hits(text, ["搭建", "部署", "实战", "教程", "工作流", "工具", "开源", "skill", "cli"]))
    if keyword_hits(text, ["复现", "操作", "步骤", "模板", "prompt"]) >= 2:
        base += 1
    if record.subcategory == "开发环境与编程工具":
        base += 1
    if record.status == "待复核":
        base -= 3
    return max(1, min(base, 10))


def score_for_topic_fit(record: ClipRecord) -> int:
    base = {
        "🛠️ 实战案例": 8,
        "📖 技术教程": 7,
        "🔧 工具推荐": 7,
        "💭 行业观点": 6,
        "💡 产品想法": 5,
        "📌 其他": 2,
    }.get(record.category, 4)
    text = combined_signal_text(record)
    base += min(2, keyword_hits(text, TOPIC_FIT_KEYWORDS))
    if keyword_hits(text, ["图解", "可视化", "路线图", "对比"]) >= 1:
        base += 1
    if keyword_hits(text, ["第一手", "亲手做", "复盘", "踩坑"]) >= 1:
        base += 1
    if record.source.lower() in {item.lower() for item in HIGH_VALUE_SOURCES}:
        base += 1
    if record.status == "待复核":
        base -= 3
    return max(1, min(base, 10))


def score_for_creative_priority(record: ClipRecord) -> int:
    score = max(record.learning_score, record.execution_score)
    score += record.topic_fit_score // 3
    if record.status == "待复核":
        score -= 2
    return max(1, min(score, 10))


def star_rating_from_scores(learning_score: int, execution_score: int) -> str:
    score = max(learning_score, execution_score)
    if score >= 9:
        return "⭐️⭐️⭐️⭐️⭐️"
    if score >= 7:
        return "⭐️⭐️⭐️⭐️"
    if score >= 5:
        return "⭐️⭐️⭐️"
    if score >= 3:
        return "⭐️⭐️"
    return "⭐️"


def determine_creative_value(record: ClipRecord) -> tuple[str, str]:
    if record.status == "待复核":
        return "仅作素材储备", "信息不完整，先保留为备查素材。"
    if record.topic_fit_score >= 8 and (record.learning_score >= 6 or record.execution_score >= 6):
        if record.category == "🛠️ 实战案例":
            return "适合立项写作", "贴近你偏好的“亲手做 + 写教程”题型。"
        if record.category == "💭 行业观点":
            return "适合立项写作", "贴近你偏好的“热点快评 + 事实链路”题型。"
        if record.category == "📖 技术教程":
            return "适合立项写作", "贴近你偏好的“翻译解读 / 路线解释”题型。"
        if record.category == "🔧 工具推荐":
            return "适合立项写作", "贴近你偏好的“场景选型 / 成本判断”题型。"
        return "适合立项写作", "整体上更适合推进成正式选题。"
    if record.execution_score >= 7 and record.execution_score >= record.learning_score:
        if record.category == "🛠️ 实战案例":
            return "适合复现实践", "案例里有可拆可复现的流程，适合照着做一轮。"
        if record.category == "🔧 工具推荐":
            return "适合复现实践", "工具可直接试用，适合接入当前内容系统验证。"
        return "适合复现实践", "内容里有明确动作路径，适合今天动手验证。"
    if record.learning_score >= 7:
        if record.category == "📖 技术教程":
            return "适合补知识", "适合补新概念、框架和方法论。"
        if record.category == "💭 行业观点":
            return "适合补知识", "适合补判断，帮助你筛选后续选题方向。"
        return "适合补知识", "对理解当前创作主题有明显增量。"
    return "仅作素材储备", "暂时更适合作为后续选题、对比或补充素材。"


def build_selection_reason(record: ClipRecord, kind: str) -> str:
    if kind == "study":
        if record.category == "📖 技术教程":
            return "信息密度高，适合当日补概念和方法论。"
        if record.category == "💭 行业观点":
            return "对判断赛道和趋势有直接帮助。"
        if record.category == "🛠️ 实战案例":
            return "带实战上下文，适合拆做法和流程。"
        return "对当前主题判断有补充价值。"
    if record.category == "🔧 工具推荐":
        return "可直接转成试用或落地动作。"
    if record.category == "🛠️ 实战案例":
        return "包含可模仿的落地路径，适合跟做。"
    if record.category == "📖 技术教程":
        return "理解后能转成具体实践动作。"
    return "可作为后续试验或选题储备。"


def build_creative_brief(record: ClipRecord) -> str:
    label = record.creative_value_label or "选题储备"
    reason = record.creative_value_reason or "适合作为后续创作储备。"
    return f"{label}：{reason}"


def ensure_creative_fields(record: ClipRecord) -> ClipRecord:
    if record.subcategory == "待复核异常抓取" and record.status != "重复收藏":
        record.status = "待复核"
    if not record.summary:
        record.summary = summarize_record(record)
    if not record.learning_score:
        record.learning_score = score_for_learning(record)
    if not record.execution_score:
        record.execution_score = score_for_execution(record)
    if not record.topic_fit_score:
        record.topic_fit_score = score_for_topic_fit(record)
    if not record.creative_priority_score:
        record.creative_priority_score = score_for_creative_priority(record)
    if not record.star_rating:
        record.star_rating = star_rating_from_scores(record.creative_priority_score, record.creative_priority_score)
    if not record.key_points:
        record.key_points = build_key_points(record)
    if not record.creative_value_label or not record.creative_value_reason:
        record.creative_value_label, record.creative_value_reason = determine_creative_value(record)
    return record


def display_title(record: ClipRecord) -> str:
    return record.frontmatter_title or ""


def display_source(record: ClipRecord) -> str:
    return record.frontmatter_source or ""


def display_tags(record: ClipRecord) -> list[str]:
    return record.frontmatter_tags or []


def display_summary(record: ClipRecord) -> str:
    return record.frontmatter_summary or ""


def selection_count(total: int) -> int:
    if total <= 0:
        return 0
    if total <= 2:
        return total
    if total <= 8:
        return 3
    if total <= 15:
        return 4
    return 5


def safe_filename(name: str) -> str:
    name = name.strip().replace("/", "／")
    return re.sub(r"\s+", " ", name).strip()


def ensure_unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    index = 2
    while True:
        candidate = path.with_name(f"{stem} ({index}){suffix}")
        if not candidate.exists():
            return candidate
        index += 1


def archive_destination(workspace: Path, record: ClipRecord) -> Path:
    base = clips_root(workspace) / record.category
    if record.subcategory:
        base = base / record.subcategory
    candidate = base / f"{safe_filename(record.title)}.md"
    return ensure_unique_path(candidate)


def sort_for_digest(records: list[ClipRecord], kind: str) -> list[ClipRecord]:
    if kind == "study":
        return sorted(records, key=lambda item: (-item.study_score, -item.practice_score, item.title))
    return sorted(records, key=lambda item: (-item.practice_score, -item.study_score, item.title))


def sort_for_creative_digest(records: list[ClipRecord], kind: str) -> list[ClipRecord]:
    if kind == "learning":
        return sorted(records, key=lambda item: (-item.learning_score, -item.execution_score, item.title))
    return sorted(records, key=lambda item: (-item.execution_score, -item.learning_score, item.title))


def mark_duplicates(records: list[ClipRecord], existing_urls: dict[str, str], existing_title_source: dict[str, str]) -> None:
    seen_urls = existing_urls
    seen_keys = existing_title_source
    seen_records: dict[str, ClipRecord] = {record.source_path: record for record in records}
    for record in records:
        duplicate_path = ""
        if record.normalized_url and record.normalized_url in seen_urls:
            duplicate_path = seen_urls[record.normalized_url]
        else:
            key = dedupe_title_source(record.title, record.source)
            if key and key in seen_keys:
                duplicate_path = seen_keys[key]
        if duplicate_path:
            record.status = "重复收藏"
            record.duplicate_of = duplicate_path
            record.notes.append("命中重复检测，不再二次归档。")
            canonical = seen_records.get(duplicate_path)
            if canonical and canonical.title and canonical.title != record.title:
                record.title = canonical.title
                record.notes.append(f"重复项标题已对齐为规范标题：{canonical.title}")
        else:
            if record.normalized_url:
                seen_urls[record.normalized_url] = record.source_path
            key = dedupe_title_source(record.title, record.source)
            if key:
                seen_keys[key] = record.source_path


def render_file_link(path: str) -> str:
    resolved = Path(path).resolve()
    return f"[{resolved.name}]({resolved})"


def dump_manifest(records: list[ClipRecord], path: Path) -> None:
    payload = {"clips": [record.to_manifest_dict() for record in records]}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_manifest(path: Path) -> list[ClipRecord]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [ensure_creative_fields(ClipRecord(**item)) for item in data["clips"]]

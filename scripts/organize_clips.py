#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from build_digest import digest_markdown
from common import (
    ClipRecord,
    archive_destination,
    classify_record,
    clips_root,
    date_dirs,
    digest_root,
    dump_manifest,
    gather_existing_keys,
    load_date_dir,
    mark_duplicates,
    staging_root,
    workspace_root,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Organize dated clip folders into category folders.")
    parser.add_argument("--workspace", help="Workspace root", default=None)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--date", help="Specific YYYY-MM-DD folder to process")
    group.add_argument("--latest", action="store_true", help="Process the latest dated folder")
    group.add_argument("--all-pending", action="store_true", help="Process all dated folders")
    parser.add_argument("--dry-run", action="store_true", help="Print the planned digest and moves without changing files")
    return parser.parse_args()


def resolve_target_days(workspace: Path, args: argparse.Namespace) -> list[Path]:
    pending = date_dirs(workspace)
    if args.date:
        target = clips_root(workspace) / args.date
        if not target.is_dir():
            raise SystemExit(f"Missing date folder: {target}")
        return [target]
    if args.latest:
        if not pending:
            raise SystemExit("No dated clip folders found.")
        return [pending[-1]]
    if args.all_pending:
        if not pending:
            raise SystemExit("No dated clip folders found.")
        return pending
    raise SystemExit("No target date folder selected.")


def process_day(
    workspace: Path,
    day_dir: Path,
    dry_run: bool,
    existing_urls: dict[str, str],
    existing_title_source: dict[str, str],
) -> dict[str, object]:
    records = [classify_record(record) for record in load_date_dir(day_dir, workspace)]
    mark_duplicates(records, existing_urls, existing_title_source)

    for record in records:
        if record.status == "重复收藏":
            record.target_path = record.duplicate_of
            try:
                record.target_relpath = str(Path(record.duplicate_of).resolve().relative_to(workspace))
            except ValueError:
                record.target_relpath = record.duplicate_of
            continue
        destination = archive_destination(workspace, record)
        record.target_path = str(destination)
        record.target_relpath = str(destination.relative_to(workspace))
        if record.status != "待复核":
            record.status = "已归档"

    digest_text = digest_markdown(day_dir.name, records)
    digest_path = digest_root(workspace) / f"clip-digest-{day_dir.name.replace('-', '')}.md"
    manifest_path = staging_root(workspace) / f"{day_dir.name}-manifest.json"

    if dry_run:
        return {
            "day": day_dir.name,
            "records": records,
            "digest_path": str(digest_path),
            "manifest_path": str(manifest_path),
            "digest_text": digest_text,
            "dry_run": True,
        }

    digest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    moved: list[tuple[Path, Path]] = []
    try:
        for record in records:
            if record.status == "重复收藏":
                continue
            source = Path(record.source_path)
            target = Path(record.target_path)
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                raise RuntimeError(f"Refusing to overwrite existing file: {target}")
            shutil.move(str(source), str(target))
            moved.append((source, target))
        dump_manifest(records, manifest_path)
        digest_path.write_text(digest_text, encoding="utf-8")
        cleanup_date_dir(day_dir)
    except Exception:
        for source, target in reversed(moved):
            if target.exists():
                shutil.move(str(target), str(source))
        raise

    return {
        "day": day_dir.name,
        "records": records,
        "digest_path": str(digest_path),
        "manifest_path": str(manifest_path),
        "digest_text": digest_text,
        "dry_run": False,
    }


def cleanup_date_dir(day_dir: Path) -> None:
    leftovers = []
    for child in day_dir.iterdir():
        if child.name == ".DS_Store":
            child.unlink()
            continue
        leftovers.append(child)
    if leftovers:
        raise RuntimeError(f"Date folder still has leftover files: {leftovers}")
    day_dir.rmdir()


def print_report(result: dict[str, object]) -> None:
    day = result["day"]
    records: list[ClipRecord] = result["records"]  # type: ignore[assignment]
    summary = {
        "day": day,
        "total": len(records),
        "duplicates": sum(1 for record in records if record.status == "重复收藏"),
        "anomalies": sum(1 for record in records if record.status == "待复核"),
        "digest_path": result["digest_path"],
        "manifest_path": result["manifest_path"],
        "dry_run": result["dry_run"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if result["dry_run"]:
        print("\n--- DIGEST PREVIEW ---\n")
        print(result["digest_text"])


def main() -> int:
    args = parse_args()
    workspace = workspace_root(args.workspace)
    target_days = resolve_target_days(workspace, args)
    excluded_dirs = date_dirs(workspace) + [staging_root(workspace)]
    url_index, title_source_index = gather_existing_keys(workspace, exclude_dirs=excluded_dirs)
    results = []
    for day_dir in target_days:
        result = process_day(workspace, day_dir, args.dry_run, dict(url_index), dict(title_source_index))
        print_report(result)
        results.append(result)
        for record in result["records"]:
            if record.status == "重复收藏":
                continue
            if record.normalized_url:
                url_index[record.normalized_url] = record.target_path or record.source_path
            key = f"{record.title.strip().lower()}::{record.source.strip().lower()}"
            if record.title.strip():
                title_source_index[key] = record.target_path or record.source_path
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

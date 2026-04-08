#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import classify_record, load_clip, workspace_root


def main() -> int:
    parser = argparse.ArgumentParser(description="Classify one collected clip file.")
    parser.add_argument("--workspace", help="Workspace root", default=None)
    parser.add_argument("--file", required=True, help="Path to the Markdown clip")
    args = parser.parse_args()

    workspace = workspace_root(args.workspace)
    clip_path = Path(args.file).expanduser().resolve()
    record = classify_record(load_clip(clip_path, workspace))
    print(json.dumps(record.to_manifest_dict(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""
Rule Engine - Evaluates files against configured rules and determines actions.
"""

import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml


class RuleEngine:
    def __init__(self, config_path: Path, dry_run: bool = False, verbose: bool = False):
        self.dry_run = dry_run
        self.verbose = verbose
        self.seen_hashes = set()

        with open(config_path) as f:
            cfg = yaml.safe_load(f)

        self.settings = cfg.get("settings", {})
        self.rules = sorted(cfg.get("rules", []), key=lambda r: r.get("priority", 99))

    def _hash_file(self, path: Path) -> str:
        algo = self.settings.get("hash_algorithm", "sha256")
        h = hashlib.new(algo)
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    def _is_duplicate(self, path: Path) -> bool:
        if not self.settings.get("check_duplicates", True):
            return False
        fhash = self._hash_file(path)
        if fhash in self.seen_hashes:
            return True
        self.seen_hashes.add(fhash)
        return False

    def _resolve_destination(self, action: dict, source: Path) -> Path:
        now = datetime.now()
        move_to = action.get("move_to", "~/Organized/Other")
        move_to = move_to.format(
            year=now.strftime("%Y"),
            month=now.strftime("%m"),
            ext_clean=source.suffix.lstrip("."),
        )
        dest_dir = Path(move_to).expanduser()

        rename_pattern = action.get("rename")
        if rename_pattern:
            new_name = rename_pattern.format(
                stem=source.stem,
                ext=source.suffix,
                timestamp=now.strftime("%Y%m%d_%H%M%S"),
                original_name=source.name,
            )
        else:
            new_name = source.name

        return dest_dir / new_name

    def _matches(self, rule: dict, file: Path) -> bool:
        match = rule.get("match", {})

        # Extension check
        exts = match.get("extensions", [])
        if exts and file.suffix.lower() not in [e.lower() for e in exts]:
            return False

        # Min size check
        min_kb = match.get("min_size_kb")
        if min_kb and file.stat().st_size < min_kb * 1024:
            return False

        return True

    def process(self, file: Path) -> Optional[dict]:
        if self._is_duplicate(file):
            return {"file": str(file), "action": "skipped_duplicate", "destination": None}

        for rule in self.rules:
            if self._matches(rule, file):
                dest = self._resolve_destination(rule["action"], file)

                if not self.dry_run:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    # Handle name collisions
                    if dest.exists():
                        dest = dest.with_stem(f"{dest.stem}_{datetime.now().strftime('%H%M%S%f')}")
                    shutil.move(str(file), str(dest))

                return {
                    "file": str(file),
                    "rule": rule["name"],
                    "action": "moved" if not self.dry_run else "dry_run",
                    "destination": str(dest),
                    "timestamp": datetime.now().isoformat(),
                }

        return None

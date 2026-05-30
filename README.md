# 🗂️ Smart File Organizer

An intelligent, rule-based file organization system that watches directories and automatically classifies, renames, and moves files based on configurable rules — with MIME detection, deduplication, and detailed audit logging.

## Features

- 📁 **Real-time folder watching** using `watchdog`
- 🧠 **Rule engine** — define custom classification rules via YAML config
- 🔍 **MIME-type detection** (not just extension-based)
- 🔁 **Deduplication** via MD5/SHA256 hashing
- 📋 **Audit log** — every action recorded with timestamp
- 🔄 **Dry-run mode** — preview changes before applying
- ⚙️ **Pluggable handlers** — add custom post-processing hooks

## Quick Start

```bash
pip install -r requirements.txt
python src/main.py --watch ~/Downloads --config config/rules.yaml
```

## Config Example

```yaml
rules:
  - name: "Images to Photos"
    match:
      extensions: [.jpg, .jpeg, .png, .gif, .webp]
    action:
      move_to: ~/Organized/Photos/{year}/{month}
      rename: "{original_name}_{timestamp}"

  - name: "PDFs to Documents"
    match:
      extensions: [.pdf]
      min_size_kb: 10
    action:
      move_to: ~/Organized/Documents
```

## Architecture

```
smart-file-organizer/
├── src/
│   ├── main.py           # Entry point & CLI
│   ├── watcher.py        # Watchdog-based FS monitor
│   ├── rule_engine.py    # Rule evaluation & matching
│   ├── file_handler.py   # Move/copy/rename operations
│   ├── deduplicator.py   # Hash-based duplicate detection
│   └── logger.py         # Structured audit logger
├── config/
│   └── rules.yaml        # Default rule definitions
├── tests/
│   └── test_rule_engine.py
└── requirements.txt
```

## Usage

```bash
# Watch a directory
python src/main.py --watch /path/to/folder --config config/rules.yaml

# Dry run (no changes made)
python src/main.py --watch /path/to/folder --dry-run

# Organize once (no watching)
python src/main.py --scan /path/to/folder --config config/rules.yaml
```

## Requirements

- Python 3.9+
- See `requirements.txt`

## License

MIT

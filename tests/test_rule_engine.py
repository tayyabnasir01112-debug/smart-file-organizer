"""
Tests for the Rule Engine
"""

import tempfile
from pathlib import Path
import pytest
import yaml

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rule_engine import RuleEngine


@pytest.fixture
def config_file(tmp_path):
    cfg = {
        "settings": {"dry_run": True, "check_duplicates": True, "hash_algorithm": "sha256"},
        "rules": [
            {
                "name": "Images",
                "priority": 1,
                "match": {"extensions": [".jpg", ".png"]},
                "action": {"move_to": str(tmp_path / "Photos")},
            },
            {
                "name": "PDFs",
                "priority": 2,
                "match": {"extensions": [".pdf"]},
                "action": {"move_to": str(tmp_path / "Docs")},
            },
        ],
    }
    cfg_path = tmp_path / "rules.yaml"
    cfg_path.write_text(yaml.dump(cfg))
    return cfg_path


def test_image_rule_matches(config_file, tmp_path):
    engine = RuleEngine(config_file, dry_run=True)
    img = tmp_path / "photo.jpg"
    img.write_bytes(b"fake image data")
    result = engine.process(img)
    assert result is not None
    assert result["rule"] == "Images"
    assert result["action"] == "dry_run"


def test_pdf_rule_matches(config_file, tmp_path):
    engine = RuleEngine(config_file, dry_run=True)
    pdf = tmp_path / "doc.pdf"
    pdf.write_bytes(b"%PDF fake content")
    result = engine.process(pdf)
    assert result is not None
    assert result["rule"] == "PDFs"


def test_unknown_extension_returns_none(config_file, tmp_path):
    engine = RuleEngine(config_file, dry_run=True)
    f = tmp_path / "unknown.xyz"
    f.write_bytes(b"some content")
    result = engine.process(f)
    assert result is None


def test_duplicate_detection(config_file, tmp_path):
    engine = RuleEngine(config_file, dry_run=True)
    img1 = tmp_path / "photo1.jpg"
    img2 = tmp_path / "photo2.jpg"
    content = b"identical content"
    img1.write_bytes(content)
    img2.write_bytes(content)

    result1 = engine.process(img1)
    result2 = engine.process(img2)

    assert result1["action"] == "dry_run"
    assert result2["action"] == "skipped_duplicate"

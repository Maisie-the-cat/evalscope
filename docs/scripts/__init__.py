"""Docs scripts package for benchmark documentation generation.

This module provides utilities for managing benchmark data persistence and
documentation generation including:
- Unified benchmark_data.json for all benchmark metadata
- Content hash for detecting changes and translation updates
- Translation support for full README content
"""

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Optional

PACKAGE_DIR = Path(__file__).parent

# Unified benchmark data file (replaces description.json and statistics.json)
BENCHMARK_DATA_JSON_PATH = str(PACKAGE_DIR / 'benchmark_data.json')

# Legacy paths (for backward compatibility during migration)
DESCRIPTION_JSON_PATH = str(PACKAGE_DIR / 'description.json')
STATISTICS_JSON_PATH = str(PACKAGE_DIR / 'statistics.json')


def compute_content_hash(content: str) -> str:
    """Compute MD5 hash of content for change detection."""
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def load_benchmark_data(path: str = BENCHMARK_DATA_JSON_PATH) -> Dict[str, Any]:
    """
    Load unified benchmark data from JSON file.
    
    The benchmark data structure is:
    {
        "benchmark_name": {
            "meta": {  # Basic metadata
                "pretty_name": str,
                "dataset_id": str,
                "paper_url": str,
                "tags": List[str],
                "metrics": List[str],
                "few_shot_num": int,
                "eval_split": str,
                "subset_list": List[str],
            },
            "statistics": {  # Data statistics
                "total_samples": int,
                "subset_stats": List[...],
                "prompt_length": {...},
            },
            "sample_example": {  # Representative sample
                "data": {...},
                "subset": str,
                "truncated": bool,
            },
            "readme": {  # README content
                "en": str,  # English README content
                "zh": str,  # Chinese README content (translated)
                "content_hash": str,  # Hash of English content for change detection
            },
            "updated_at": str,  # ISO timestamp
        }
    }
    """
    if not Path(path).exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_benchmark_data(data: Dict[str, Any], path: str = BENCHMARK_DATA_JSON_PATH):
    """Save unified benchmark data to JSON file."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_benchmark_entry(benchmark_name: str, data: Optional[Dict] = None) -> Dict[str, Any]:
    """Get entry for a specific benchmark, creating empty structure if not exists."""
    if data is None:
        data = load_benchmark_data()
    
    if benchmark_name not in data:
        data[benchmark_name] = {
            'meta': {},
            'statistics': {},
            'sample_example': {},
            'readme': {
                'en': '',
                'zh': '',
                'content_hash': '',
            },
            'updated_at': '',
        }
    return data[benchmark_name]


def needs_translation_update(benchmark_name: str, current_en_content: str, data: Optional[Dict] = None) -> bool:
    """
    Check if translation needs update by comparing content hash.
    
    Args:
        benchmark_name: Name of the benchmark
        current_en_content: Current English README content
        data: Optional pre-loaded benchmark data
        
    Returns:
        True if translation needs update (content changed or no translation exists)
    """
    if data is None:
        data = load_benchmark_data()
    
    entry = data.get(benchmark_name, {})
    readme = entry.get('readme', {})
    
    stored_hash = readme.get('content_hash', '')
    current_hash = compute_content_hash(current_en_content)
    
    # Needs update if:
    # 1. No stored hash (new benchmark)
    # 2. Hash changed (content updated)
    # 3. No Chinese translation exists
    if not stored_hash or stored_hash != current_hash:
        return True
    if not readme.get('zh', '').strip():
        return True
    
    return False


# Legacy functions for backward compatibility
def load_description_json(path: str = DESCRIPTION_JSON_PATH) -> Dict[str, Any]:
    """[Deprecated] Load description translations. Use load_benchmark_data() instead."""
    if not Path(path).exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_description_json(data: Dict[str, Any], path: str = DESCRIPTION_JSON_PATH):
    """[Deprecated] Save description translations. Use save_benchmark_data() instead."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_statistics_json(path: str = STATISTICS_JSON_PATH) -> Dict[str, Any]:
    """[Deprecated] Load statistics. Use load_benchmark_data() instead."""
    if not Path(path).exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_statistics_json(data: Dict[str, Any], path: str = STATISTICS_JSON_PATH):
    """[Deprecated] Save statistics. Use save_benchmark_data() instead."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

"""
test_config.py
Tests that the config file loads correctly.
Run with: pytest tests/ -v
"""

import pytest
from config import BASE_DIR, CLIENTS_DIR, OUTPUTS_DIR

def test_base_dir_exists():
    """Project root directory should exist"""
    import os
    assert os.path.exists(BASE_DIR)

def test_clients_dir_exists():
    """Clients folder should exist"""
    import os
    assert os.path.exists(CLIENTS_DIR)

def test_dave_dits_config_exists():
    """dave_dits.json should exist"""
    import os
    config_path = os.path.join(CLIENTS_DIR, "dave_dits.json")
    assert os.path.exists(config_path), "dave_dits.json is missing from clients/"

def test_dave_dits_config_valid():
    """dave_dits.json should be valid JSON with required fields"""
    import json, os
    config_path = os.path.join(CLIENTS_DIR, "dave_dits.json")
    with open(config_path) as f:
        config = json.load(f)
    assert "client_info" in config
    assert "content_settings" in config
    assert "posting_schedule" in config

import pytest
import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock

from src.utils.config_loader import ConfigLoader

@pytest.fixture
def mock_config():
    """Provides a mocked AppConfig for testing."""
    config_loader = ConfigLoader()
    # Replace attributes or return the default loaded config (which usually requires a file).
    # Since we don't have a file necessarily, we can mock it.
    config_loader.config.email.imap_host = "imap.test.com"
    config_loader.config.email.account_email = "test@test.com"
    config_loader.config.email.password = "password"
    config_loader.config.chroma.persist_directory = tempfile.mkdtemp()
    config_loader.config.output.reports_dir = tempfile.mkdtemp()
    return config_loader.config

@pytest.fixture
def temp_db_path():
    """Provides a temporary SQLite DB path."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    os.remove(path)

import pytest
from src.utils.config_loader import ConfigLoader

def test_config_loader(mock_config):
    assert mock_config is not None
    assert mock_config.app.name == "AI Support Email Analysis System"
    assert mock_config.email.provider == "gmail"

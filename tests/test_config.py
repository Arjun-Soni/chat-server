"""Tests for configuration module."""

import pytest
from chat_server.config import settings


def test_settings_loaded():
    """Test that settings are loaded correctly."""
    assert settings.app_name == "ChatServer"
    assert settings.app_version == "1.0.0"
    assert settings.host == "0.0.0.0"
    assert settings.port == 8000


def test_settings_debug_mode():
    """Test debug mode setting."""
    assert isinstance(settings.debug, bool)


def test_settings_database_url():
    """Test database URL is configured."""
    assert settings.database_url is not None
    assert len(settings.database_url) > 0


def test_settings_log_level():
    """Test log level setting."""
    assert settings.log_level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

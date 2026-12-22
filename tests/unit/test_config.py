"""Unit tests for application configuration."""

from app.config import DevelopmentConfig, ProductionConfig, TestingConfig, get_config


def test_get_config_environments():
    assert get_config("development") is DevelopmentConfig
    assert get_config("testing") is TestingConfig
    assert get_config("production") is ProductionConfig
    assert get_config("unknown") is DevelopmentConfig

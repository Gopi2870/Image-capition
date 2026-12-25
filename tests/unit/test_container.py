"""Unit tests for the Dependency Injection container."""

import pytest

from app.container import ServiceContainer, create_default_container


def test_container_singleton_and_transient():
    """Singleton registrations return the same instance; transient return new ones."""
    container = ServiceContainer()
    container.register("singleton_obj", lambda _: object(), singleton=True)
    container.register("transient_obj", lambda _: object(), singleton=False)

    assert container.resolve("singleton_obj") is container.resolve("singleton_obj")
    assert container.resolve("transient_obj") is not container.resolve("transient_obj")


def test_container_override_and_reset():
    """Overrides replace resolved instances until reset."""
    container = ServiceContainer()
    container.register("service", lambda _: "real", singleton=True)
    assert container.resolve("service") == "real"

    container.override("service", "mock")
    assert container.resolve("service") == "mock"

    container.reset("service")
    assert container.resolve("service") == "real"


def test_container_missing_dependency_raises():
    """Resolving an unregistered dependency raises KeyError."""
    container = ServiceContainer()
    with pytest.raises(KeyError):
        container.resolve("unknown_dep")


def test_default_container_registers_repositories():
    """Default container registers all core repositories."""
    container = create_default_container()
    for key in ("user_repo", "image_repo", "caption_repo", "collection_repo"):
        assert container.has(key)
        assert container.resolve(key) is not None

"""Lightweight Dependency Injection container for services and repositories."""

from typing import Any, Callable, Dict, Optional, TypeVar

T = TypeVar("T")


class ServiceContainer:
    """Thread-safe-friendly DI container supporting factories, singletons, and overrides."""

    def __init__(self) -> None:
        self._factories: Dict[str, Callable[["ServiceContainer"], Any]] = {}
        self._singletons: Dict[str, Any] = {}
        self._singleton_keys: set[str] = set()

    def register(
        self,
        name: str,
        factory: Callable[["ServiceContainer"], Any],
        singleton: bool = True,
    ) -> None:
        """Register a factory for a service or repository."""
        self._factories[name] = factory
        if singleton:
            self._singleton_keys.add(name)
        else:
            self._singleton_keys.discard(name)
        self._singletons.pop(name, None)

    def resolve(self, name: str) -> Any:
        """Resolve a registered dependency by name."""
        if name in self._singletons:
            return self._singletons[name]
        if name not in self._factories:
            raise KeyError(f"Dependency '{name}' is not registered in container.")
        instance = self._factories[name](self)
        if name in self._singleton_keys:
            self._singletons[name] = instance
        return instance

    def override(self, name: str, instance: Any) -> None:
        """Override a dependency with a specific instance (useful for testing)."""
        self._singletons[name] = instance

    def reset(self, name: Optional[str] = None) -> None:
        """Clear cached singleton instances."""
        if name is not None:
            self._singletons.pop(name, None)
        else:
            self._singletons.clear()

    def has(self, name: str) -> bool:
        """Check whether a dependency is registered or overridden."""
        return name in self._factories or name in self._singletons


def create_default_container() -> ServiceContainer:
    """Build the default application ServiceContainer."""
    from app.repositories import (
        CaptionRepository,
        CollectionRepository,
        ImageRepository,
        UserRepository,
    )

    container = ServiceContainer()
    container.register("user_repo", lambda _: UserRepository(), singleton=True)
    container.register("image_repo", lambda _: ImageRepository(), singleton=True)
    container.register("caption_repo", lambda _: CaptionRepository(), singleton=True)
    container.register("collection_repo", lambda _: CollectionRepository(), singleton=True)
    return container

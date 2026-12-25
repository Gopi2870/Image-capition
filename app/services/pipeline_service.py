"""Reusable image processing workflow builder and preset pipeline service."""

import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


@dataclass
class PipelineStep:
    """Single step in an image processing pipeline."""

    step_type: str
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineResult:
    """Aggregated output from executing a processing pipeline."""

    preset_name: str
    step_outputs: List[Dict[str, Any]] = field(default_factory=list)
    total_duration_ms: float = 0.0


class PipelineService:
    """Manages reusable processing presets and executes multi-step image workflows."""

    def __init__(self) -> None:
        self._handlers: Dict[str, Callable[[str, Dict[str, Any]], Dict[str, Any]]] = {}
        self._presets: Dict[str, List[PipelineStep]] = {}

    def register_handler(
        self,
        step_type: str,
        handler: Callable[[str, Dict[str, Any]], Dict[str, Any]],
    ) -> None:
        """Register an execution handler for a pipeline step type."""
        self._handlers[step_type] = handler

    def save_preset(self, name: str, steps: List[PipelineStep]) -> None:
        """Save a reusable named pipeline preset."""
        if not steps:
            raise ValueError("Pipeline must contain at least one step.")
        self._presets[name.strip().lower()] = list(steps)

    def list_presets(self) -> List[str]:
        """Return all saved preset names."""
        return sorted(self._presets.keys())

    def run_preset(self, name: str, image_path: str) -> PipelineResult:
        """Execute a saved preset pipeline on an image."""
        key = name.strip().lower()
        if key not in self._presets:
            raise KeyError(f"Pipeline preset '{name}' not found.")
        return self.run_steps(key, self._presets[key], image_path)

    def run_steps(
        self,
        preset_name: str,
        steps: List[PipelineStep],
        image_path: str,
    ) -> PipelineResult:
        """Execute an arbitrary list of pipeline steps on an image."""
        start = time.perf_counter()
        outputs: List[Dict[str, Any]] = []
        for step in steps:
            if step.step_type not in self._handlers:
                raise KeyError(f"No handler registered for step '{step.step_type}'.")
            res = self._handlers[step.step_type](image_path, step.params)
            outputs.append({"step": step.step_type, "output": res})
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        return PipelineResult(
            preset_name=preset_name,
            step_outputs=outputs,
            total_duration_ms=elapsed_ms,
        )

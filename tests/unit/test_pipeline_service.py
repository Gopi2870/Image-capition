"""Unit tests for PipelineService."""

import pytest

from app.services.pipeline_service import PipelineService, PipelineStep


def test_pipeline_preset_execution():
    """PipelineService should save presets and execute registered step handlers."""
    svc = PipelineService()
    svc.register_handler("quality", lambda path, params: {"score": 90.0})
    svc.register_handler("caption", lambda path, params: {"text": f"Caption ({params.get('mode')})"})

    svc.save_preset(
        "ecommerce-ready",
        [
            PipelineStep("quality"),
            PipelineStep("caption", {"mode": "ecommerce"}),
        ],
    )
    assert "ecommerce-ready" in svc.list_presets()

    res = svc.run_preset("ecommerce-ready", "shoe.jpg")
    assert len(res.step_outputs) == 2
    assert res.step_outputs[0]["output"]["score"] == 90.0
    assert res.step_outputs[1]["output"]["text"] == "Caption (ecommerce)"


def test_pipeline_validation_errors():
    """PipelineService should reject empty presets and unknown steps."""
    svc = PipelineService()
    with pytest.raises(ValueError):
        svc.save_preset("empty", [])
    with pytest.raises(KeyError):
        svc.run_preset("missing", "img.jpg")

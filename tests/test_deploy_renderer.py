import runpy
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
render = runpy.run_path(str(ROOT / "scripts/render_zimaos.py"))["render"]


def test_rendered_import_is_self_contained_and_digest_pinned():
    image = "ghcr.io/arod7533/ai-terrarium@sha256:" + "a" * 64
    source = (ROOT / "deploy/zimaos/compose.template.yaml").read_text()
    result = render(image, source)
    assert f"image: {image}" in result
    assert "TERRARIUM_IMAGE_REFERENCE" not in result
    assert "${" not in result


@pytest.mark.parametrize("image", ["ghcr.io/arod7533/ai-terrarium:latest", "attacker.example/image@sha256:" + "a" * 64])
def test_mutable_or_unexpected_registry_is_not_a_deployment_artifact(image):
    with pytest.raises(ValueError, match="immutable"):
        render(image, "image: TERRARIUM_IMAGE_REFERENCE")

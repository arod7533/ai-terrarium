"""Render a self-contained ZimaOS import with an immutable image digest."""
import argparse
import re
from pathlib import Path


def render(image, template):
    if not re.fullmatch(r"ghcr\.io/[a-z0-9_.-]+/[a-z0-9_.-]+@sha256:[0-9a-f]{64}", image):
        raise ValueError("An immutable GHCR image digest is required")
    if template.count("TERRARIUM_IMAGE_REFERENCE") != 1:
        raise ValueError("Template must contain exactly one image placeholder")
    return template.replace("TERRARIUM_IMAGE_REFERENCE", image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / "deploy/zimaos/compose.template.yaml"
    Path(args.output).write_text(render(args.image, source.read_text()))

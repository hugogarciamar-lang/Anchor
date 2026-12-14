import importlib

PACKAGES = (
    "anchor.browser",
    "anchor.browser.cdp",
    "anchor.desktop",
    "anchor.perception",
    "anchor.trajectory",
    "anchor.models",
    "anchor.agent",
    "anchor.primitives",
    "anchor.grounding",
    "anchor.policy",
    "anchor.nspi",
    "anchor.variants",
    "anchor.verifier",
    "anchor.eval",
)


def test_every_package_imports() -> None:
    for name in PACKAGES:
        importlib.import_module(name)

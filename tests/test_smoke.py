import importlib


def test_ingestion_package_is_importable() -> None:
    module = importlib.import_module("ingestion")
    assert module is not None

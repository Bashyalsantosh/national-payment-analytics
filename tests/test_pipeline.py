
import pandas as pd

from src import pipeline


def test_pipeline_success(monkeypatch):
    calls = []

    def mock_generate():
        calls.append("generate")

    def mock_extract():
        calls.append("extract")
        return pd.DataFrame({"transaction_id": ["TX001"]})

    def mock_transform():
        calls.append("transform")
        return {
            "raw_records": 50100,
            "clean_records": 50000,
        }

    def mock_load():
        calls.append("load")
        return {
            "inserted_records": 50000,
            "fact_records": 250000,
        }

    monkeypatch.setattr(pipeline, "generate_data", mock_generate)
    monkeypatch.setattr(pipeline, "extract_data", mock_extract)
    monkeypatch.setattr(pipeline, "transform", mock_transform)
    monkeypatch.setattr(pipeline, "load_data", mock_load)

    result = pipeline.run_pipeline()

    assert result == 0
    assert calls == [
        "generate",
        "extract",
        "transform",
        "load",
    ]


def test_pipeline_generator_failure(monkeypatch):
    def mock_generate():
        raise RuntimeError("Generator failed")

    monkeypatch.setattr(pipeline, "generate_data", mock_generate)

    result = pipeline.run_pipeline()

    assert result == 1


def test_pipeline_transform_failure(monkeypatch):
    monkeypatch.setattr(
        pipeline,
        "generate_data",
        lambda: None
    )

    monkeypatch.setattr(
        pipeline,
        "extract_data",
        lambda: pd.DataFrame({"transaction_id": ["TX001"]})
    )

    def mock_transform():
        raise ValueError("Transformation failed")

    monkeypatch.setattr(
        pipeline,
        "transform",
        mock_transform
    )

    result = pipeline.run_pipeline()

    assert result == 1


def test_pipeline_load_failure(monkeypatch):
    monkeypatch.setattr(
        pipeline,
        "generate_data",
        lambda: None
    )

    monkeypatch.setattr(
        pipeline,
        "extract_data",
        lambda: pd.DataFrame({"transaction_id": ["TX001"]})
    )

    monkeypatch.setattr(
        pipeline,
        "transform",
        lambda: {
            "raw_records": 50100,
            "clean_records": 50000,
        }
    )

    def mock_load():
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        pipeline,
        "load_data",
        mock_load
    )

    result = pipeline.run_pipeline()

    assert result == 1

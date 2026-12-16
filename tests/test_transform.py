import importlib

import pandas as pd
import pytest

transform_module = importlib.import_module("src.transform")


def make_record(transaction_id="TXN-001", **overrides):
    record = {
        "transaction_id": transaction_id,
        "transaction_time": "2026-01-01 10:00:00",
        "payment_channel": "QR",
        "sender_bank": "BANK_A",
        "receiver_bank": "BANK_B",
        "amount_npr": 1000,
        "currency": "NPR",
        "status": "SUCCESS",
        "merchant_category": "Retail",
        "province": "Bagmati",
        "response_code": "00",
    }
    record.update(overrides)
    return record


def run_transform(tmp_path, monkeypatch, records):
    raw_file = tmp_path / "raw.csv"
    silver_file = tmp_path / "silver" / "cleaned.csv"

    pd.DataFrame(records).to_csv(raw_file, index=False)

    monkeypatch.setattr(transform_module, "RAW_FILE", raw_file)
    monkeypatch.setattr(transform_module, "SILVER_FILE", silver_file)

    transform_module.transform()
    return pd.read_csv(silver_file)


def test_removes_duplicate_transaction_ids(tmp_path, monkeypatch):
    records = [
        make_record("TXN-001", amount_npr=1000),
        make_record("TXN-001", amount_npr=2000),
        make_record("TXN-002", amount_npr=3000),
    ]

    result = run_transform(tmp_path, monkeypatch, records)

    assert len(result) == 2
    assert result["transaction_id"].is_unique
    assert result.loc[
        result["transaction_id"] == "TXN-001", "amount_npr"
    ].iloc[0] == 1000


def test_removes_invalid_business_records(tmp_path, monkeypatch):
    records = [
        make_record("VALID"),
        make_record("ZERO", amount_npr=0),
        make_record("NEGATIVE", amount_npr=-100),
        make_record("USD", currency="USD"),
        make_record("BAD_STATUS", status="UNKNOWN"),
        make_record("BAD_CHANNEL", payment_channel="UNKNOWN"),
        make_record("BAD_AMOUNT", amount_npr="invalid"),
        make_record("BAD_DATE", transaction_time="not-a-date"),
    ]

    result = run_transform(tmp_path, monkeypatch, records)

    assert len(result) == 1
    assert result.iloc[0]["transaction_id"] == "VALID"


def test_removes_records_with_missing_required_values(
    tmp_path, monkeypatch
):
    records = [
        make_record("VALID"),
        make_record("MISSING_BANK", sender_bank=None),
        make_record("MISSING_AMOUNT", amount_npr=None),
        make_record("MISSING_STATUS", status=None),
    ]

    result = run_transform(tmp_path, monkeypatch, records)

    assert len(result) == 1
    assert result.iloc[0]["transaction_id"] == "VALID"


def test_raises_error_when_required_columns_are_missing(
    tmp_path, monkeypatch
):
    raw_file = tmp_path / "raw.csv"
    pd.DataFrame([
        {"transaction_id": "TXN-001", "amount_npr": 1000}
    ]).to_csv(raw_file, index=False)

    monkeypatch.setattr(transform_module, "RAW_FILE", raw_file)
    monkeypatch.setattr(
        transform_module,
        "SILVER_FILE",
        tmp_path / "silver" / "cleaned.csv",
    )

    with pytest.raises(ValueError, match="Missing columns"):
        transform_module.transform()


def test_raises_error_when_raw_file_is_missing(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        transform_module,
        "RAW_FILE",
        tmp_path / "missing.csv",
    )

    with pytest.raises(FileNotFoundError):
        transform_module.transform()

from ingestion.extractors.common import _is_negative


def test_negative_number_detection():
    assert _is_negative("-1")
    assert not _is_negative("0")
    assert not _is_negative("not-a-number")

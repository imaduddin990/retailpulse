import pytest
from ingestion.schema_check import SchemaDriftError, validate_api, validate_csv_headers

def test_api_payload_contract():
    validate_api({"data": [], "next_cursor": None})
    with pytest.raises(SchemaDriftError): validate_api({"records": []})

def test_csv_missing_required_column_is_blocking(tmp_path):
    f = tmp_path / "bad.csv"; f.write_text("sku,name\nP1,Test\n")
    with pytest.raises(SchemaDriftError, match="product_id"):
        validate_csv_headers("test", f, {"product_id", "name"})

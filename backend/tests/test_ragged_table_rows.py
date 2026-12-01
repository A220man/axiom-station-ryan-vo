from app.services.document_parser import parse_document
from app.services.contradiction_engine import analyze_document
from app.models.schemas import SectionType


class TestRaggedTableRows:
    def test_short_row_still_produces_claim_with_empty_cells(self):
        content = """# Test

## Comparison Table
| Model | Params | Notes |
|-------|--------|-------|
| A     | 1.3B   |
| B     | 4.4B   | ok |
"""
        result = parse_document(content, "phase-12", "ragged-table")
        table_claims = [c for c in result.claims if c.section_type == SectionType.TABLE]

        assert len(table_claims) == 2, f"Expected 2 table claims, got {len(table_claims)}"
        row_a = table_claims[0].metadata["row_data"]
        assert row_a == {"Model": "A", "Params": "1.3B", "Notes": ""}
        assert table_claims[1].metadata["row_data"]["Notes"] == "ok"

    def test_short_row_numeric_value_reaches_contradiction_detection(self):
        content = """# Test

## Comparison Table
| Model | Params | Notes |
|-------|--------|-------|
| A     | 1.3B   |

## Body
Model A actually has 9.9B params.
"""
        document = parse_document(content, "phase-12", "ragged-table-detect")
        contradictions = analyze_document(document)

        assert any("1.3b" in c.description.lower() and "9.9b" in c.description.lower()
                   for c in contradictions), \
            "Short table row value 1.3B must be compared against body value 9.9B"

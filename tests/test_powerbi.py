"""Static checks of the Power BI project (PBIP): JSON is valid and every visual field exists in the model."""
import json
import re
from pathlib import Path

PBI = Path(__file__).resolve().parent.parent / "powerbi"
MODEL = PBI / "SalesDashboard.SemanticModel" / "definition" / "tables"
REPORT = PBI / "SalesDashboard.Report" / "definition"


def model_fields():
    fields = set()
    for tmdl in MODEL.glob("*.tmdl"):
        text = tmdl.read_text(encoding="utf-8")
        table = re.search(r"^table (.+)$", text, re.M).group(1).strip("'")
        for name in re.findall(r"^\t(?:column|measure) ('[^']+'|[^\s=]+)", text, re.M):
            fields.add((table, name.strip("'")))
    return fields


def visual_fields(node):
    if isinstance(node, dict):
        for kind in ("Column", "Measure"):
            if kind in node and "Property" in node[kind]:
                yield node[kind]["Expression"]["SourceRef"]["Entity"], node[kind]["Property"]
        for value in node.values():
            yield from visual_fields(value)
    elif isinstance(node, list):
        for value in node:
            yield from visual_fields(value)


def test_all_json_files_parse():
    files = [p for p in PBI.rglob("*.json") if ".pbi" not in p.parts] + list(PBI.glob("*.pbip"))
    assert files
    for path in files:
        json.loads(path.read_text(encoding="utf-8-sig"))


def test_pages_exist_and_visuals_use_model_fields():
    pages = json.loads((REPORT / "pages" / "pages.json").read_text(encoding="utf-8-sig"))
    assert pages["pageOrder"] == ["overview", "products", "profit"]
    known = model_fields()
    assert ("Sales", "Total Sales") in known and ("Date", "Month Start") in known
    for page in pages["pageOrder"]:
        visuals = list((REPORT / "pages" / page / "visuals").glob("*/visual.json"))
        assert len(visuals) >= 5, page
        for path in visuals:
            for field in visual_fields(json.loads(path.read_text(encoding="utf-8-sig"))):
                assert field in known, f"{path.parent.name}: unknown field {field}"

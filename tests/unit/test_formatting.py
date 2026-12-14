from fatabayyanu.channels.formatting import percent, report_to_html
from fatabayyanu.core.tabayyun_engine import TabayyunEngine
from fatabayyanu.schemas import ModuleResult


def test_report_html_escapes_and_contains_nudge():
    mods = [ModuleResult(name="Metadata Forensik", score=None, explanation="<script>",
                         details={"sha256": "a" * 64, "software": None, "c2pa_manifest_present": False}),
            ModuleResult(name="Detektor", score=0.9, explanation="x")]
    tab = TabayyunEngine().evaluate(mods)
    report = {"tabayyun": tab.model_dump(), "modules": [m.model_dump() for m in mods], "factcheck_claims": [],
              "disclaimer": "d", "analysis_id": "abcdef1234567890", "processing_ms": 5}
    html = report_to_html(report)
    assert "&lt;script&gt;" in html and "<script>" not in html
    assert tab.nudge.split()[1] in html
    assert percent(None) == "—" and percent(0.5) == "50%"

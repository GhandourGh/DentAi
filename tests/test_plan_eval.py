"""eval/plan_eval.py: the clinic plan evaluation runs offline (mock mode) and catches a plan that is not the case's."""
import json
import os

os.environ["DENTAI_MOCK"] = "1"

from eval import plan_eval  # noqa: E402


def test_cases_load_with_their_metadata():
    cases = {c["id"]: c for c in plan_eval.load_cases(None)}
    assert {"dentai", "bikeshop", "vet_clinic"} <= set(cases)
    assert cases["dentai"]["text"] is None                         # DentAi's own case comes from the corpus
    assert cases["vet_clinic"]["text"].startswith("# Business case") and "<!--" not in cases["vet_clinic"]["text"]
    assert "dental" in cases["bikeshop"]["leak_terms"]


def test_leaks_ignore_the_critique_and_sources():
    md = "# Plan\nA dental clinic plan for DentAi.\n## Critique\nUnlike DentAi...\n## Sources\n- dental paper"
    assert plan_eval.leaks(md, ["DentAi", "dental", "bakery"]) == {"DentAi": 1, "dental": 1}


def test_mock_run_is_flagged_and_the_wrong_organisation_is_caught(tmp_path):
    rows = plan_eval.main(["--mode", "cloud", "--cases", "bikeshop"], out_dir=tmp_path)
    r = rows[0]
    assert r["mock_mode"] and r["organisation_ok"] is False      # mock mode = the reference clinic, not the Bikeshop
    assert r["leaks"].get("DentAi", 0) > 0
    assert r["critique_status"] == "mock" and r["checks_total"] == 6
    assert r["model_stages_from_model"] == 0                    # mock answers are not a model's work
    report = (tmp_path / "plan_eval_cloud.md").read_text()
    assert "Mock mode" in report and "| bikeshop | 1 | **no**" in report
    saved = json.loads((tmp_path / "plan_eval_cloud.json").read_text())
    assert saved[0]["case"] == "bikeshop" and "markdown" not in saved[0]
    assert (tmp_path / "plans" / "bikeshop_cloud_1.md").read_text().startswith("# Digital transformation plan")

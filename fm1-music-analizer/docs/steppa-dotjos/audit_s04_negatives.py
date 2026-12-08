"""Reproduce S04-R1 consistency negatives with the public synthetic fixture only."""
import json
import unittest
from unittest.mock import patch

import test_contract as fixture
from corpus import project
from evaluation import score_corpus
from fixture import DELAY, RATE
from manifest import measure_package, seal


def alignment_case(change):
    control = fixture.ContractTests()
    control.setUp()
    try:
        recipe, spec, roles = control.configure_simulated_session()
        tech = measure_package(control.root)
        digest = seal(control.root)
        trace = control.trace(recipe, spec, roles, tech)
        change(trace)
        _, registry = control.trust(digest, trace)
        doc, _ = project(control.root, digest, registry)
        return {"admission": doc["admission"], "reasons": doc["reasons"],
                "pcm_match": tech["buses"]["mix"]["audio"]["same_pcm"],
                "measured_sync_frames": [r["offset_frames"] for r in tech["buses"]["mix"]["calibration"]],
                "attested_latency_frames": [r["captures"]["mix"]["latency_frames"] for r in trace["runs"]],
                "attested_pdc_frames": [r["captures"]["mix"]["pdc_frames"] for r in trace["runs"]]}
    finally:
        control.doCleanups()


def drift(trace):
    for run, delta in zip(trace["runs"], (-80, 80), strict=True):
        for cap in run["captures"].values():
            cap["latency_frames"] = DELAY + delta


def pdc(trace):
    trace["runs"][1]["captures"]["mix"]["pdc_frames"] = 1024


def empty_pitch():
    control = fixture.ContractTests("test_case_launch_receipt_and_scoring_with_stock_and_simulated_inference")
    control.setUp()
    saved = {}
    def record(*args, **kw):
        result = score_corpus(*args, **kw)
        saved["metrics"] = [row["metrics"] for row in result["views"]]
        return result
    try:
        # Keep the 3 references and real ZIP writer; only the mocked inference is empty.
        with patch.object(fixture, "COMMANDS", []), patch.object(fixture, "score_corpus", record):
            try:
                control.test_case_launch_receipt_and_scoring_with_stock_and_simulated_inference()
            except AssertionError:
                if not saved:
                    raise
        return [{k: row[k] for k in ("view", "coverage", "tp", "fp", "fn", "recall")} for row in saved["metrics"]]
    finally:
        control.doCleanups()


if __name__ == "__main__":
    results = {"kind": "synthetic software repro only", "sample_rate_hz": RATE,
               "stable_control": alignment_case(lambda trace: None),
               "attested_drift_between_runs": alignment_case(drift),
               "pdc_changes_between_runs": alignment_case(pdc),
               "empty_pitch_predictions": empty_pitch()}
    print(json.dumps(results, indent=2, sort_keys=True))
    assert results["stable_control"]["admission"] == "ready"
    assert results["attested_drift_between_runs"]["admission"] == "ready"
    assert results["pdc_changes_between_runs"]["admission"] == "ready"
    assert results["empty_pitch_predictions"][0]["fn"] == 3
    assert results["empty_pitch_predictions"][2]["fn"] is None

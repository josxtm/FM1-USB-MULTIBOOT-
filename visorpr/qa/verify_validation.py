"""Fail closed on missing, incomplete or failing Gradle validation reports."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def summarize(test_dir, lint_file):
    paths = sorted(test_dir.glob("TEST-*.xml"))
    if not paths:
        raise ValueError("No Gradle test XML reports")
    totals = dict(tests=0, failures=0, errors=0, skipped=0)
    for path in paths:
        suite = ET.parse(path).getroot()
        if suite.tag != "testsuite":
            raise ValueError(f"Unexpected test report: {path.name}")
        counts = {key: int(suite.attrib[key]) for key in totals}
        if any(value < 0 for value in counts.values()):
            raise ValueError(f"Invalid test counts: {path.name}")
        cases = suite.findall("testcase")
        if len(cases) != counts["tests"]:
            raise ValueError(f"Incomplete test report: {path.name}")
        for key, tag in (("failures", "failure"), ("errors", "error"), ("skipped", "skipped")):
            if sum(case.find(tag) is not None for case in cases) != counts[key]:
                raise ValueError(f"Inconsistent test report: {path.name}")
        for key in totals:
            totals[key] += counts[key]
    if totals["tests"] == 0 or any(totals[key] for key in ("failures", "errors", "skipped")):
        raise ValueError(f"Unit test gate failed: {totals}")
    lint = ET.parse(lint_file).getroot()
    if lint.tag != "issues":
        raise ValueError("Unexpected lint report")
    severity = {}
    for issue in lint.findall("issue"):
        value = issue.get("severity", "").lower()
        if value not in {"fatal", "error", "warning", "information", "ignore", "hint"}:
            raise ValueError(f"Unknown lint severity: {value!r}")
        severity[value] = severity.get(value, 0) + 1
    if severity.get("fatal", 0) or severity.get("error", 0):
        raise ValueError("Lint gate failed")
    return {"unit": totals, "suites": len(paths), "lint": severity}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test_dir", type=Path)
    parser.add_argument("lint_file", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    summary = summarize(args.test_dir, args.lint_file)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))

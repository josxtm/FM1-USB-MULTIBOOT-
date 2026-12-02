"""Require evidence of the exact instrumented capture test, not just Gradle exit 0."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CLASS = 'com.josxtm.visorpr.features.feedback.FeedbackCapturePixelsTest'
METHOD = 'capturedPngContainsCurrentViewerPixelsUnderTheFloatingPanel'


def verify(directory):
    matches = []
    for path in sorted(Path(directory).rglob('TEST-*.xml')):
        for case in ET.parse(path).getroot().iter('testcase'):
            if case.get('classname') == CLASS and case.get('name') == METHOD:
                matches.append((path, case))
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one instrumented capture test, found {len(matches)}')
    path, case = matches[0]
    if any(case.find(tag) is not None for tag in ('failure', 'error', 'skipped')):
        raise ValueError('Instrumented capture test did not pass')
    return {'status': 'passed', 'class': CLASS, 'method': METHOD,
            'xml': str(path), 'environment': 'android instrumentation',
            'physical_device_validated': False}


if __name__ == '__main__':
    report = verify(sys.argv[1])
    output = Path(sys.argv[2])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))

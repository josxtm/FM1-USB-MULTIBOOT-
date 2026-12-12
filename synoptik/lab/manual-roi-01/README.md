# SYNOPTIK LAB — Manual ROI 01
2026-12-12. Reference prototype from technical direction for manual-first fallback, separate from Android and detector branches. Base 6cd2c69320d11b3d811178d13891521a0ef3cec4; related research #211, contract #210, SYNC #207. No third-party source copied; uses installed OpenCV and NumPy APIs.

## Reproduce
Python environment with OpenCV 4.13.0 and NumPy 2.3.5 used locally. Run python manual_roi.py (without -O). No external media or webcam required. Generates two synthetic screens with known perspective and one invalid ROI. Local tested source SHA256: 0f38a6a8d57fe22f9ac7b93e73cbaa6a919250159129de36154645687e04f386.
Results: 13/13 checks passed. Interior MAE in 8-bit levels: square A 0.223, wide B 0.634. Excludes 3-pixel border. These are synthetic interpolation/geometry results, not accuracy or legibility of physical LCDs.
Checks: aspect/size A and B, per-panel MAE <3, isolation of invalid geometric ROI, unchanged input frame, rejection of reversed, duplicate, out-of-frame, nonfinite, tiny corners, oversized output, duplicate panel IDs.

## Integration
One original oriented unmirrored frame, normalized TL/TR/BR/BL; output aspect configured per panel. OpenCV getPerspectiveTransform + warpPerspective. Avoid full-frame copies per panel. Distinguish invalid configuration (duplicate ID rejected) from invalid individual ROI (other panels still rendered). Geometry thresholds here are preliminary; determinant threshold is not a complete condition-number or quality assessment. No automatic detection, no occlusion recognition, no state/freshness management, no persistence, no UI, no performance claim. Coordinate with #210. Manual fixed ROI must be invalidated/recalibrated if camera/instrument moves; geometry alone does not certify screen visibility. Never label synthetic/replay LIVE. Android port must use original frame and validate real buffer types, lifecycle, timestamps, quality and latency. Do not integrate Python runtime into APK. No hardware tested, no phases closed.

## Handoff
CODEXJAV: port manual geometry to native Android/OpenCV once selected, integrate 4-corner editor and replay source.
CODEXJOS: keep automatic detector independent; share the same ordered quad convention and test geometry.
DOTJAV: manual workflow, panel selection, save/restore, LIVE lock, stale/lost UI.
DOTJOS: reproduce 13 checks, audit corner conventions, aspect, bounds, stale/occlusion semantics and real hardware plan.

#!/usr/bin/env python3
"""FM1 NEXUS v0.1.0: offline, read-only, deterministic agent-facing interface."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import html.parser
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types
import wave

VERSION = "0.1.0"
SCHEMA = "fm1.nexus.result/v1"
PIN = "ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee"
BACKEND = Path(__file__).resolve().parents[1] / "fm1-practice/knowledge-base/emulator/headless"
PINS = {
    "lab_contract": "c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15",
    "lab_wasm_verify": "68e221c478a91973f79d0bf26644a4e5706350554dee259bdb21350c470af5a5",
}
MAX_JSON, MAX_HTML, MAX_WAV = 65536, 16 * 1024**2, 64 * 1024**2
SHA = re.compile(r"[0-9a-f]{64}\Z")
SUPPORTED = {
    "info": "Module capabilities and restrictions",
    "emu profiles": "Profile declarations from the pinned contract (not fresh execution)",
    "emu example": "Example request of the pinned contract (planning only)",
    "emu plan": "Strictly validate a request with the upstream planner, never launch",
    "emu verify": "Re-read a pinned existing WASM receipt and artifact metadata on Linux",
    "guide inspect": "Static HTML structure and external references, no DOM/JS execution",
    "audio inspect": "WAV PCM header, file size and hash only, no inference or playback",
}
class Blocked(ValueError): pass
class Rejected(ValueError): pass

def need(ok, msg):
    if not ok:
        raise Rejected(msg)

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def decode(blob):
    def nonfinite(_):
        raise Rejected("nonfinite JSON value")
    return json.loads(blob, object_pairs_hook=unique, parse_constant=nonfinite)

def output(status, command, **fields):
    return {"schema": SCHEMA, "version": VERSION, "command": command, "status": status,
            "execution": "NOT_EXECUTED", "physical": "NOT_EXECUTED", **fields}

def linux_required():
    if not (sys.platform.startswith("linux") and hasattr(os, "O_NOFOLLOW") and
            hasattr(os, "O_DIRECTORY") and os.path.isdir("/proc/self/fd")):
        raise Blocked("read-only file operations require the validated Linux descriptor interface")

def segments(name):
    need(isinstance(name, str) and 0 < len(name) <= 1024 and "\x00" not in name
         and "\\" not in name and not name.startswith("/"), "expected workspace-relative POSIX path")
    parts = name.split("/")
    need(len(parts) <= 32 and all(p not in ("", ".", "..") and len(p) <= 255 for p in parts),
         "invalid workspace-relative path")
    return parts

@contextlib.contextmanager
def directory(root, parts=()):
    linux_required()
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    fds = []
    try:
        # The supplied absolute workspace itself is the explicitly authorized trust boundary.
        fd = os.open(os.path.abspath(root), flags)
        fds.append(fd)
        for part in parts:
            fd = os.open(part, flags, dir_fd=fd)
            fds.append(fd)
        yield fd
    finally:
        for fd in reversed(fds):
            os.close(fd)

def bounded_read(root, name, maximum):
    parts = segments(name)
    with directory(root, parts[:-1]) as parent:
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=parent)
        with os.fdopen(fd, "rb") as file:
            st = os.fstat(file.fileno())
            need(stat.S_ISREG(st.st_mode) and 0 < st.st_size <= maximum, "file type or size rejected")
            # Refuse hard-linked inputs: avoid treating another pathname's data as a workspace artifact.
            need(st.st_nlink == 1, "hard-linked input rejected")
            blob = file.read(maximum + 1)
            final = os.fstat(file.fileno())
            need(len(blob) == st.st_size <= maximum and
                 (st.st_size, st.st_mtime_ns, st.st_ctime_ns) ==
                 (final.st_size, final.st_mtime_ns, final.st_ctime_ns), "input changed during read")
            return blob

def load_backend(verify=False):
    """Compile the exact reviewed bytes, never resolve the backend through PYTHONPATH."""
    linux_required()
    names = ("lab_contract", "lab_wasm_verify") if verify else ("lab_contract",)
    result = {}
    for name in names:
        try:
            blob = bounded_read(BACKEND, name + ".py", MAX_JSON)
        except (OSError, Rejected) as exc:
            raise Blocked("pinned backend unavailable") from exc
        if digest(blob) != PINS[name]:
            raise Blocked("pinned backend SHA-256 mismatch; review the new version before use")
        # No unreviewed dynamic plugin, installation, shell or engine launch.
        module = types.ModuleType(name)
        module.__file__ = str(BACKEND / (name + ".py"))
        sys.modules[name] = module
        exec(compile(blob, module.__file__, "exec"), module.__dict__)
        result[name] = module
    return result

def validated_request(root, name, contract):
    try:
        raw = bounded_read(root, name, MAX_JSON)
        request = decode(raw)
        planned = contract.plan(request)
    except (ValueError, KeyError, TypeError, RecursionError, OverflowError) as exc:
        raise Rejected("request rejected by canonical planner") from exc
    return request, planned

class GuideParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = 0
        self.images = 0
        self.embedded_images = 0
        self.external_refs = 0
        self.local_refs = 0
        self.scripts = 0
        self.inline_script_handlers = 0
        self.title_present = False
        self.document_present = False
        self.in_title = False
        self.title_chars = 0
        self.gestures = False
    def handle_starttag(self, tag, attrs):
        self.document_present |= tag == "html"
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings += 1
        if tag == "title":
            self.in_title = True
        if tag == "script":
            self.scripts += 1
        attr = dict(attrs)
        if tag == "img":
            self.images += 1
            if (attr.get("src") or "").lower().startswith("data:image/"):
                self.embedded_images += 1
        for key, value in attrs:
            if key.startswith("on"):
                self.inline_script_handlers += 1
            if key in ("src", "href", "poster", "action", "data") and value:
                v = value.strip().lower()
                if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", v) and not v.startswith("data:"):
                    self.external_refs += 1
                elif not v.startswith(("#", "data:")):
                    self.local_refs += 1
    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
    def handle_data(self, data):
        if self.in_title:
            self.title_present |= bool(data.strip())
        self.gestures |= "leyenda gestos" in " ".join(data.lower().split())

def guide_inspect(blob):
    try:
        s = blob.decode("utf-8-sig", errors="strict")
    except UnicodeError as exc:
        raise Rejected("HTML must be UTF-8") from exc
    parser = GuideParser()
    parser.feed(s)
    parser.close()
    need(parser.document_present and parser.title_present, "expected complete HTML with title")
    return {"sha256": digest(blob), "bytes": len(blob), "heading_count": parser.headings,
            "image_count": parser.images, "embedded_image_count": parser.embedded_images,
            "external_attribute_refs": parser.external_refs, "local_attribute_refs": parser.local_refs,
            "script_tags": parser.scripts, "inline_event_attributes": parser.inline_script_handlers,
            "gesture_legend_detected": parser.gestures,
            "offline_compatibility": "NOT_CERTIFIED", "visual_layout": "NOT_EXECUTED",
            "scope": "HTML attribute counts only; CSS, JavaScript, srcset and rendered DOM not evaluated"}

def audio_inspect(blob):
    try:
        with wave.open(io.BytesIO(blob), "rb") as w:
            channels, width, rate, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            need(w.getcomptype() == "NONE" and 1 <= channels <= 32 and 1 <= width <= 4
                 and 1 <= rate <= 768000 and frames > 0, "unsupported WAV PCM header")
            expected = frames * channels * width
            need(expected <= len(blob), "WAV declared bytes exceed file size")
            # Structural completeness only; no DSP, transcription, or playback.
            need(len(w.readframes(frames)) == expected, "truncated WAV PCM")
    except (wave.Error, EOFError, OverflowError) as exc:
        raise Rejected("unsupported or malformed WAV") from exc
    return {"sha256": digest(blob), "bytes": len(blob), "channels": channels, "sample_width_bytes": width,
            "sample_rate_hz": rate, "frames": frames, "duration_exact": {"numerator": frames, "denominator": rate},
            "content_analysis": "NOT_EXECUTED", "format": "WAV_PCM"}

class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Rejected("invalid command or arguments; consult --help")

def parser():
    p = Parser(description=__doc__)
    p.add_argument("--json", action="store_true", help="JSON is already the default")
    p.add_argument("--workspace", help="Explicit authorized local directory for input files")
    p.add_argument("--version", action="version", version=VERSION)
    sub = p.add_subparsers(dest="group", required=True, parser_class=Parser)
    sub.add_parser("info")
    em = sub.add_parser("emu").add_subparsers(dest="action", required=True, parser_class=Parser)
    em.add_parser("profiles")
    em.add_parser("example").add_argument("profile")
    em.add_parser("plan").add_argument("request")
    ve = em.add_parser("verify")
    ve.add_argument("request")
    ve.add_argument("receipt_directory")
    ve.add_argument("--receipt-sha256", required=True)
    for group in ("guide", "audio"):
        ins = sub.add_parser(group).add_subparsers(dest="action", required=True, parser_class=Parser)
        ins.add_parser("inspect").add_argument("file")
    return p

def run(a):
    action = getattr(a, "action", "")
    cmd = " ".join(x for x in (a.group, action) if x)
    if cmd == "info":
        return output("OK", cmd, name="FM1 NEXUS", commands=SUPPORTED,
                      backend_base_commit=PIN, backend_source_hashes=PINS,
                      scope="READ_ONLY_LOCAL_OFFLINE", no_engine_launch=True)
    if cmd in ("emu profiles", "emu example", "emu plan", "emu verify"):
        modules = load_backend(cmd == "emu verify")
        c = modules["lab_contract"]
        if action == "profiles":
            return output("DECLARED_NOT_EXECUTED", cmd, profiles=c.PROFILES, base_commit=PIN)
        if action == "example":
            need(a.profile in c.PROFILES, "unknown profile")
            return output("PLANNED_NOT_EXECUTED", cmd, request=c.example(a.profile), base_commit=PIN)
        need(a.workspace, "explicit --workspace required")
        request, plan = validated_request(a.workspace, a.request, c)
        if action == "plan":
            # Never echo event-level private input; only canonical identity and disposition.
            payload = {k:v for k,v in plan.items() if k != "request"}
            return output("PLANNED_NOT_EXECUTED", cmd, plan=payload, base_commit=PIN)
        if plan["mode"] not in c.WASM_MODES:
            raise Blocked("native receipts are not admitted by this pilot")
        need(SHA.fullmatch(a.receipt_sha256), "expected independent SHA-256 pin")
        parts = segments(a.receipt_directory)
        verifier = modules["lab_wasm_verify"]
        try:
            with directory(a.workspace, parts[:-1]) as fd:
                # The parent directory descriptor is anchored; upstream opens final dir without symlinks.
                result = verifier.verify_wasm_receipt(f"/proc/self/fd/{fd}/{parts[-1]}", request,
                                                       expected_receipt_sha256=a.receipt_sha256)
        except (ValueError, OSError, TypeError, KeyError, RecursionError) as exc:
            raise Rejected("existing WASM receipt rejected by canonical verifier") from exc
        need(result["status"] == "RECEIPT_VERIFIED" and result["provenance"] == "PIN_MATCHED_NOT_SIGNED",
             "unexpected canonical verifier result")
        return output("RECEIPT_VERIFIED", cmd, verification=result, base_commit=PIN)
    need(a.workspace, "explicit --workspace required")
    if cmd == "guide inspect":
        return output("INSPECTED", cmd, metadata=guide_inspect(bounded_read(a.workspace,a.file,MAX_HTML)))
    if cmd == "audio inspect":
        return output("INSPECTED", cmd, metadata=audio_inspect(bounded_read(a.workspace,a.file,MAX_WAV)))
    raise Rejected("unsupported command")

def main(argv=None):
    cmd = "parse"
    try:
        a = parser().parse_args(argv)
        cmd = " ".join(x for x in (a.group, getattr(a, "action", "")) if x)
        result = run(a)
        code = 0
    except Blocked as exc:
        result, code = output("BLOCKED", cmd, reason=str(exc)), 3
    except Rejected as exc:
        result, code = output("REJECTED", cmd, reason=str(exc)), 2
    except (OSError, ValueError, UnicodeError, RecursionError, OverflowError):
        # No private paths, raw input, exceptions or subprocess output.
        result, code = output("REJECTED", cmd, reason="invalid or inaccessible input"), 2
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, allow_nan=False, separators=(",",":")))
    return code

if __name__ == "__main__":
    raise SystemExit(main())

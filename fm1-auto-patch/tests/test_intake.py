import unittest
from dataclasses import replace
from hashlib import sha256
from core.intake import Entry, Profile, top25, verify_payload, classify, MAX_BYTES

DATA = b"synthetic-not-a-firmware"
HASH = sha256(DATA).hexdigest()
CHIP = "ABC123"
ENTRY = Entry("synthetic", "1", "https://example.invalid/source",
              "https://example.invalid/test.fwsc", HASH, (CHIP,), "MIT", 70)
PROFILE = Profile(HASH, CHIP, "synthetic-recipe")


class IntakeTests(unittest.TestCase):
    def test_hash_stream(self):
        self.assertEqual(verify_payload(ENTRY, [DATA[:3], DATA[3:]]), (HASH, len(DATA)))

    def test_bad_payload(self):
        for chunks in ([b"wrong"], [], ["text"]):
            with self.subTest(chunks=chunks), self.assertRaises(ValueError):
                verify_payload(ENTRY, chunks)

    def test_size_cap(self):
        with self.assertRaises(ValueError):
            verify_payload(ENTRY, [b"x" * (MAX_BYTES + 1)])

    def test_link_only(self):
        e = replace(ENTRY, download_url=None, digest=None)
        with self.assertRaises(ValueError):
            verify_payload(e, [DATA])
        self.assertEqual(classify(e, None, CHIP, []), "BLOCKED_INTEGRITY")

    def test_invalid_metadata(self):
        for kw in ({"digest": "bad"}, {"download_url": "http://example.invalid"},
                   {"source_url": "https://user:pass@example.invalid"},
                   {"chips": ("OLD",)}, {"recommendation": True}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                replace(ENTRY, **kw)

    def test_rank_limit_and_unique(self):
        entries = [replace(ENTRY, project=f"test-{i:02}", recommendation=i) for i in range(30)]
        entries += [replace(entries[-1], version="0", recommendation=0)]
        result = top25(reversed(entries))
        self.assertEqual(len(result), 25)
        self.assertEqual(result[0].project, "test-29")
        self.assertEqual(len({e.project for e in result}), 25)
        self.assertEqual(result, top25(entries))

    def test_unknown_hash(self):
        self.assertEqual(classify(ENTRY, "0" * 64, CHIP, [PROFILE]), "BLOCKED_INTEGRITY")

    def test_unknown_chip(self):
        for chip in (None, "OLD", "DEF456"):
            self.assertEqual(classify(ENTRY, HASH, chip, [PROFILE]), "BLOCKED_HARDWARE")

    def test_unknown_or_ambiguous_recipe(self):
        for profiles in ([], [replace(PROFILE, source_digest="0" * 64)], [PROFILE, PROFILE]):
            self.assertEqual(classify(ENTRY, HASH, CHIP, profiles), "BLOCKED_PROFILE")

    def test_exact_match_only_candidate(self):
        self.assertEqual(classify(ENTRY, HASH, CHIP, [PROFILE]), "LAB_CANDIDATE_ONLY")

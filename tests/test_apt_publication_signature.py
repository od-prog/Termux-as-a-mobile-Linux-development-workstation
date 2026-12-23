import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.verify_apt_publication import VerificationError, verify_publication


class PublicationSignatureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for name in ("InRelease", "Release", "Release.gpg", "published.gpg", "source.gpg"):
            (self.root / name).write_bytes(b"test bytes")
        self.expected = hashlib.sha256(b"test bytes").hexdigest()
        self.paths = [self.root / name for name in ("InRelease", "Release", "Release.gpg", "published.gpg", "source.gpg")]

    def tearDown(self):
        self.temp.cleanup()

    @patch("scripts.verify_apt_publication.shutil.which", return_value="/usr/bin/gpgv")
    @patch("scripts.verify_apt_publication.subprocess.run")
    def test_verifies_both_signatures_against_matching_pinned_keyring(self, run, _which):
        run.return_value = subprocess.CompletedProcess([], 0, "", "Good signature")
        result = verify_publication(*self.paths, self.expected)
        self.assertEqual(result["result"], "PASS")
        self.assertEqual(result["verified_signatures"], ["InRelease", "Release.gpg"])
        self.assertEqual(run.call_count, 2)
        self.assertIn(str(self.root / "source.gpg"), run.call_args_list[0].args[0])

    @patch("scripts.verify_apt_publication.shutil.which", return_value="/usr/bin/gpgv")
    def test_rejects_wrong_pinned_keyring_hash(self, _which):
        with self.assertRaisesRegex(VerificationError, "pinned SHA-256"):
            verify_publication(*self.paths, "0" * 64)

    @patch("scripts.verify_apt_publication.shutil.which", return_value="/usr/bin/gpgv")
    def test_rejects_published_keyring_different_from_source(self, _which):
        (self.root / "published.gpg").write_bytes(b"different")
        with self.assertRaisesRegex(VerificationError, "differs from"):
            verify_publication(*self.paths, self.expected)

    @patch("scripts.verify_apt_publication.shutil.which", return_value="/usr/bin/gpgv")
    @patch("scripts.verify_apt_publication.subprocess.run")
    def test_rejects_bad_signature(self, run, _which):
        run.return_value = subprocess.CompletedProcess([], 1, "", "BAD signature")
        with self.assertRaisesRegex(VerificationError, "signature verification failed"):
            verify_publication(*self.paths, self.expected)

    @patch("scripts.verify_apt_publication.shutil.which", return_value=None)
    def test_requires_gpgv(self, _which):
        with self.assertRaisesRegex(VerificationError, "gpgv executable not found"):
            verify_publication(*self.paths, self.expected)


if __name__ == "__main__":
    unittest.main()

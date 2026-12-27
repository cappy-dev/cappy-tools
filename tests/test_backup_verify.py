import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = (
    Path(__file__).parents[1]
    / "tools"
    / "backup-verify"
    / "backup_verify.py"
)
SPEC = importlib.util.spec_from_file_location("backup_verify", MODULE_PATH)
backup_verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(backup_verify)


class LoadChecksumsTests(unittest.TestCase):
    def test_reads_csv(self):
        checksum = "a" * 64
        with tempfile.TemporaryDirectory() as directory:
            checksum_file = Path(directory) / "checksums.csv"
            checksum_file.write_text(
                f"hash,filename\n{checksum},backup.tar.gz\n"
            )

            self.assertEqual(
                backup_verify.load_checksums(checksum_file),
                {"backup.tar.gz": checksum},
            )

    def test_reads_shasum_format(self):
        checksum = "b" * 64
        with tempfile.TemporaryDirectory() as directory:
            checksum_file = Path(directory) / "checksums.sha256"
            checksum_file.write_text(f"{checksum}  backup.tar.gz\n")

            self.assertEqual(
                backup_verify.load_checksums(checksum_file),
                {"backup.tar.gz": checksum},
            )


class IsReadableTests(unittest.TestCase):
    def test_small_readable_file_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tiny.txt"
            path.write_bytes(b"hi!")
            ok, detail = backup_verify.is_readable(path)
            self.assertTrue(ok, detail)

    def test_missing_file_reported(self):
        ok, detail = backup_verify.is_readable(
            Path("/tmp/does-not-exist-backup-verify.bin")
        )
        self.assertFalse(ok)
        self.assertIn("does not exist", detail)

    def test_zero_byte_file_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.bin"
            path.write_bytes(b"")
            ok, detail = backup_verify.is_readable(path)
            self.assertFalse(ok)
            self.assertIn("zero bytes", detail)


if __name__ == "__main__":
    unittest.main()

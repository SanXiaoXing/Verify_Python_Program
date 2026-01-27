import os
import sys
import tempfile
import unittest


sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from verification_core.fingerprint import compute_fingerprint
from verification_core.license import (
    LicenseData,
    validate_current_machine,
    validate_current_machine_with_version,
    verify,
    write_license_file,
)


class TestLicenseVersion(unittest.TestCase):
    def _write_temp_license(self, major: int, minor: int) -> str:
        fp = compute_fingerprint()
        data = LicenseData(
            user_name="tester",
            major=major,
            minor=minor,
            fingerprint=fp,
            seats=1,
        )
        fd, path = tempfile.mkstemp(suffix=".xinglic")
        os.close(fd)
        write_license_file(data, path)
        return path

    def test_validate_with_explicit_software_version(self):
        path = self._write_temp_license(2, 0)
        try:
            self.assertTrue(validate_current_machine_with_version(path, "1.5"))
            self.assertTrue(validate_current_machine_with_version(path, (1, 9)))
            self.assertFalse(validate_current_machine_with_version(path, "2.1"))
            self.assertTrue(verify(path, "1.5"))
        finally:
            os.remove(path)

    def test_validate_rejects_lower_license_version(self):
        path = self._write_temp_license(1, 0)
        try:
            self.assertFalse(validate_current_machine_with_version(path, "1.1"))
        finally:
            os.remove(path)

    def test_validate_uses_default_software_version(self):
        path = self._write_temp_license(0, 0)
        try:
            self.assertTrue(validate_current_machine(path))
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()

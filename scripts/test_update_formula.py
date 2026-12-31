import copy
import unittest
from pathlib import Path

from update_formula import ASSETS, DOWNLOAD_ROOT, current_version, update

FORMULA = (Path(__file__).parent.parent / "Formula" / "synk.rb").read_text(encoding="utf-8")
CURRENT = current_version(FORMULA)
MAJOR = int(CURRENT.split(".")[0])
NEW = f"{MAJOR + 1}.10.0"
DIGESTS = {name: str(i) * 64 for i, name in enumerate(ASSETS, 1)}


def release(version=NEW):
    return {
        "tag_name": f"v{version}",
        "draft": False,
        "prerelease": False,
        "assets": [
            {
                "name": name,
                "state": "uploaded",
                "browser_download_url": f"{DOWNLOAD_ROOT}/v{version}/{name}",
                "digest": f"sha256:{digest}",
            }
            for name, digest in DIGESTS.items()
        ],
    }


def download(url):
    return DIGESTS[url.rsplit("/", 1)[1]]


def no_download(url):
    raise AssertionError(f"Unexpected download: {url}")


class UpdateFormulaTests(unittest.TestCase):
    def test_updates_only_versions_and_checksums(self):
        version, formula = update(FORMULA, release(), download)
        self.assertEqual(version, NEW)
        self.assertEqual(current_version(formula), NEW)
        for name, digest in DIGESTS.items():
            self.assertIn(f'/v{NEW}/{name}"\n      sha256 "{digest}"', formula)
        changed = [
            line
            for old, line in zip(FORMULA.splitlines(), formula.splitlines(), strict=True)
            if old != line
        ]
        self.assertEqual(len(changed), 4)
        self.assertIsNone(update(formula, release(), no_download))

    def test_same_or_older_release_does_nothing(self):
        self.assertIsNone(update(FORMULA, release(CURRENT), no_download))
        self.assertIsNone(update(FORMULA, release("0.9.9"), no_download))

    def test_versions_compare_as_numbers(self):
        _, formula = update(FORMULA, release(), download)
        self.assertIsNone(update(formula, release(f"{MAJOR + 1}.9.0"), no_download))

    def test_missing_or_unfinished_binary_waits(self):
        missing = release()
        missing["assets"].pop()
        self.assertIsNone(update(FORMULA, missing, no_download))
        unfinished = release()
        unfinished["assets"][0]["state"] = "starter"
        self.assertIsNone(update(FORMULA, unfinished, no_download))

    def test_rejects_unstable_or_malformed_releases(self):
        for change in (
            {"prerelease": True},
            {"draft": True},
            {"tag_name": f"v{NEW}-rc.1"},
            {"tag_name": NEW},
            {"tag_name": f"v{NEW}\n"},
            {"tag_name": None},
        ):
            with self.subTest(change), self.assertRaises(ValueError):
                update(FORMULA, release() | change, no_download)

    def test_rejects_bad_assets(self):
        for change in (
            {"digest": None},
            {"digest": "sha256:abc"},
            {"browser_download_url": "https://example.com/synk"},
        ):
            bad = copy.deepcopy(release())
            bad["assets"][0].update(change)
            with self.subTest(change), self.assertRaises(ValueError):
                update(FORMULA, bad, no_download)

    def test_rejects_download_that_does_not_match(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            update(FORMULA, release(), lambda url: "f" * 64)

    def test_rejects_unexpected_formula(self):
        with self.assertRaises(ValueError):
            update(FORMULA.replace(ASSETS[0], "other"), release(), no_download)


if __name__ == "__main__":
    unittest.main()

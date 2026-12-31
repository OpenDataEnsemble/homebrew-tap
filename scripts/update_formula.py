#!/usr/bin/env python3
"""Update Formula/synk.rb from the latest stable ODE release JSON.

Prints the new version if the formula changed, and nothing if there is nothing
to do. Exits with an error, leaving the formula alone, if the release looks wrong.
"""

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

DOWNLOAD_ROOT = "https://github.com/OpenDataEnsemble/ode/releases/download"
ASSETS = ("synkronus-cli-darwin-arm64", "synkronus-cli-darwin-amd64")
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def stanza(name):
    """Match one download: its version, then its checksum on the next line."""
    return re.compile(
        rf'(url "{re.escape(DOWNLOAD_ROOT)}/v)({VERSION})(/{re.escape(name)}"\n\s*sha256 ")([0-9a-f]{{64}})(")'
    )


def current_version(formula):
    versions = set()
    for name in ASSETS:
        matches = stanza(name).findall(formula)
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one download for {name} in the formula.")
        versions.add(matches[0][1])
    if len(versions) != 1:
        raise ValueError("The formula downloads have different versions.")
    return versions.pop()


def release_version(release):
    tag = release.get("tag_name")
    if (
        not isinstance(tag, str)
        or not re.fullmatch(f"v{VERSION}", tag)
        or release.get("draft") is not False
        or release.get("prerelease") is not False
    ):
        raise ValueError("Expected a published stable release with a vMAJOR.MINOR.PATCH tag.")
    return tag[1:]


def release_digests(release, version):
    """Return the published SHA-256 per asset, or None if one is not uploaded yet."""
    digests = {}
    for name in ASSETS:
        matches = [asset for asset in release.get("assets", []) if asset.get("name") == name]
        if not matches or matches[0].get("state") != "uploaded":
            return None
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one asset named {name}.")
        if matches[0].get("browser_download_url") != f"{DOWNLOAD_ROOT}/v{version}/{name}":
            raise ValueError(f"Unexpected download URL for {name}.")
        digest = matches[0].get("digest")
        if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise ValueError(f"Missing or invalid published SHA-256 for {name}.")
        digests[name] = digest.removeprefix("sha256:")
    return digests


def download_sha256(url):
    digest = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=60) as response:
        while chunk := response.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def update(formula, release, download=download_sha256):
    """Return (version, formula), or None if there is nothing to do."""
    current = current_version(formula)
    version = release_version(release)
    if version_key(version) <= version_key(current):
        print(f"Formula is at {current}; latest release is {version}.", file=sys.stderr)
        return None
    digests = release_digests(release, version)
    if digests is None:
        print(f"Release {version} is still missing macOS binaries; run this again once they are uploaded.", file=sys.stderr)
        return None
    for name, digest in digests.items():
        if download(f"{DOWNLOAD_ROOT}/v{version}/{name}") != digest:
            raise ValueError(f"Downloaded {name} does not match its published SHA-256.")
        formula = stanza(name).sub(rf"\g<1>{version}\g<3>{digest}\g<5>", formula)
    return version, formula


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path, help="GitHub release JSON")
    parser.add_argument("formula", type=Path)
    args = parser.parse_args()
    try:
        release = json.loads(args.release.read_text(encoding="utf-8"))
        result = update(args.formula.read_text(encoding="utf-8"), release)
        if result:
            version, formula = result
            args.formula.write_text(formula, encoding="utf-8")
            print(version)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

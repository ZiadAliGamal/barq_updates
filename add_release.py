#!/usr/bin/env python3
"""Put a package built by device/pc/pc_x86_64/iso/make_update.py on the list that every Barq OS computer reads.

  add_release.py PACKAGE.tar --url URL --notes NOTES.md

It reads the version, the build and the edition from the package itself, checks the package's own checksums, writes
updates.json and puts NOTES.md under "## Changelog" in README.md. Upload the package to URL before pushing the two files:
the computers see the list the moment it is on the main branch.

An update replaces the one before it, and the patches made for the older build leave with it. A patch is listed next to the
update it was made for.
"""
import argparse
import hashlib
import json
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GITHUB_LIMIT = 2 << 30  # a file of a GitHub release must be smaller
CHANGELOG = '## Changelog\n'
STAMP = re.compile(r'\d{8}-\d{4}')  # System updates only shows notes under a heading like 20270115-2140


def digest(stream):
    sha, size = hashlib.sha256(), 0
    while block := stream.read(1 << 20):
        sha.update(block)
        size += len(block)
    return size, sha.hexdigest()


def read_package(path):
    """The package's manifest, after comparing every file in it with what the manifest says."""
    with tarfile.open(path) as tar:
        names = tar.getnames()
        for name in ('manifest.json', 'manifest.sig'):
            if name not in names:
                raise SystemExit(f'{path} has no {name}: it is not a package of make_update.py')
        manifest = json.load(tar.extractfile('manifest.json'))
        if manifest.get('format') != 1 or manifest.get('type') not in ('update', 'patch'):
            raise SystemExit(f'unknown package: format {manifest.get("format")}, type {manifest.get("type")}')
        if not STAMP.fullmatch(manifest['version']):
            raise SystemExit(f'version {manifest["version"]}: build the package with --version yyyyMMdd-HHmm')
        for entry in manifest['files']:
            if entry['name'] not in names:
                raise SystemExit(f'{entry["name"]} is missing from the package')
            if digest(tar.extractfile(entry['name'])) != (entry['size'], entry['sha256']):
                raise SystemExit(f'{entry["name"]} is damaged: build the package again')
    return manifest


def entry_of(path, manifest, url):
    if not url.startswith('https://'):
        raise SystemExit('the address must start with https://')
    with open(path, 'rb') as f:
        size, sha256 = digest(f)
    if 'github.com/' in url and size >= GITHUB_LIMIT:
        raise SystemExit(f'{size >> 20} MiB is too large for a GitHub release (2 GiB): host the file elsewhere')
    return {'version': manifest['version'], 'build': str(manifest['build']), 'url': url, 'size': size, 'sha256': sha256}


def with_release(catalog, manifest, entry):
    """The list with this package on it."""
    current = catalog.get('system')
    if manifest['type'] == 'update':
        if current and int(entry['build']) <= int(current['build']):
            raise SystemExit(f'build {entry["build"]} is not newer than {current["build"]}, which is already published')
        return {**catalog, 'system': {**entry, 'flavor': manifest['flavor'], 'requires': {}}, 'patches': []}
    if not current or entry['build'] != current['build']:
        raise SystemExit(f'the patch is for build {entry["build"]}, and that is not the published system')
    patch = {'name': manifest['name'], **entry, 'description': manifest['description']}
    others = [p for p in catalog['patches'] if p['name'] != patch['name']]
    return {**catalog, 'patches': others + [patch]}


def with_notes(readme, version, notes):
    if CHANGELOG not in readme:
        raise SystemExit('README.md has no "## Changelog"')
    if re.search(rf'^### {re.escape(version)}$', readme, re.M):
        raise SystemExit(f'README.md already has notes for {version}')
    before, after = readme.split(CHANGELOG, 1)
    return f'{before}{CHANGELOG}\n### {version}\n\n{notes.strip()}\n\n{after.lstrip()}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('package', type=Path)
    ap.add_argument('--url', required=True)
    ap.add_argument('--notes', required=True, type=Path)
    ap.add_argument('--repo', type=Path, default=HERE, help=argparse.SUPPRESS)
    a = ap.parse_args()
    catalog_file, readme_file = a.repo / 'updates.json', a.repo / 'README.md'
    manifest = read_package(a.package)
    catalog = with_release(json.loads(catalog_file.read_text()), manifest, entry_of(a.package, manifest, a.url))
    readme = with_notes(readme_file.read_text(), manifest['version'], a.notes.read_text())
    catalog_file.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + '\n')
    readme_file.write_text(readme)
    print(f'{manifest["type"]} {manifest["version"]} is on the list. Upload it to {a.url}, then push.')


if __name__ == '__main__':
    sys.exit(main())

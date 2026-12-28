#!/usr/bin/env python3
"""Takes over the list of updates that came with the newest release of barq-os.

It writes updates.json, and puts what is new, in Arabic and in English, under "## Changelog" in README.md: the versions of
Barq OS that look here show that part. What is there about older versions stays, because a computer finds its own version in it.
A release without a list, or none at all, changes nothing.
"""
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

RELEASE = 'https://github.com/ZiadAliGamal/barq-os/releases/latest/download/'
HERE = Path(__file__).resolve().parent
CHANGELOG = '## Changelog\n'


def fetch(name):
    """A file of the newest release; None when it has no such file."""
    try:
        with urllib.request.urlopen(RELEASE + name, timeout=60) as answer:
            return answer.read().decode()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def read_sections(changelog):
    """version -> text, newest first."""
    parts = re.split(r'^### (\S+)$', changelog.partition(CHANGELOG)[2], flags=re.M)
    return {version: text.strip() for version, text in zip(parts[1::2], parts[2::2])}


def join(before, arabic, english):
    """One changelog in both languages, newest first."""
    texts, first = read_sections(before), read_sections(arabic or '')
    for version, text in read_sections(english or '').items():
        texts[version] = '\n\n'.join(filter(None, (first.get(version), text)))
    return ''.join(f'\n### {version}\n\n{texts[version]}\n' for version in sorted(texts, reverse=True))


def main():
    updates = fetch('updates.json')
    if updates is None:
        print('The newest release has no list.')
        return
    system = json.loads(updates)['system']
    readme = HERE / 'README.md'
    text = readme.read_text()
    readme.write_text(text.partition(CHANGELOG)[0] + CHANGELOG + join(text, fetch('changelog.ar.md'), fetch('changelog.md')))
    (HERE / 'updates.json').write_text(updates)
    print(f'The newest version is {system["version"]}.')


if __name__ == '__main__':
    main()

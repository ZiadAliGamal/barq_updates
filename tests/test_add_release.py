import hashlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class AddRelease(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        (self.dir / 'updates.json').write_text('{"format": 1, "updates": {}, "patches": [], "addons": []}')
        (self.dir / 'README.md').write_text('# Updates\n\n## Changelog\n')
        (self.dir / 'notes.md').write_text('- **Fixes**: sound works.\n')

    def package(self, build, kind='update', name='', damage=False, version=None):
        content = b'system image'
        manifest = {'format': 1, 'type': kind, 'version': version or f'20270101-0{build}', 'name': name, 'description': 'why', 'flavor': 'microg',
                    'build': str(build), 'files': [{'name': 'system.zst', 'size': len(content), 'sha256': hashlib.sha256(content).hexdigest()}]}
        path = self.dir / f'{kind}-{build}{name}{damage}{version}.tar'
        with tarfile.open(path, 'w') as tar:
            for member, data in (('manifest.json', json.dumps(manifest).encode()), ('manifest.sig', b's'),
                                 ('system.zst', b'other  image' if damage else content)):
                info = tarfile.TarInfo(member)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
        return path

    def add(self, package, url='https://example.org/a.tar'):
        return subprocess.run([sys.executable, REPO / 'add_release.py', package, '--url', url, '--notes', self.dir / 'notes.md',
                               '--repo', self.dir], capture_output=True, text=True)

    def catalog(self):
        return json.loads((self.dir / 'updates.json').read_text())

    def test_an_update_then_its_patch_then_the_next_update(self):
        first = self.package(100)
        self.assertEqual(self.add(first).returncode, 0)
        system = self.catalog()['system']
        self.assertEqual((system['build'], system['flavor'], system['size']), ('100', 'microg', first.stat().st_size))
        self.assertEqual(system['sha256'], hashlib.sha256(first.read_bytes()).hexdigest())
        readme = (self.dir / 'README.md').read_text()
        self.assertIn('## Changelog\n\n### 20270101-0100\n\n- **Fixes**: sound works.\n', readme)

        patch = self.package(100, 'patch', 'sound')
        (self.dir / 'README.md').write_text('## Changelog\n')
        self.assertEqual(self.add(patch).returncode, 0)
        self.assertEqual([p['name'] for p in self.catalog()['patches']], ['sound'])

        self.assertEqual(self.add(self.package(200)).returncode, 0)
        self.assertEqual((self.catalog()['system']['build'], self.catalog()['patches']), ('200', []))

    def test_refuses_what_would_break_an_installed_system(self):
        self.assertEqual(self.add(self.package(200)).returncode, 0)
        before = (self.dir / 'updates.json').read_text()
        for package, url in ((self.package(100), 'https://example.org/a'), (self.package(300, damage=True), 'https://example.org/a'),
                             (self.package(300), 'http://example.org/a'),
                             (self.package(300, version='1.0'), 'https://example.org/a'), (self.package(150, 'patch', 'x'), 'https://example.org/a')):
            self.assertNotEqual(self.add(package, url).returncode, 0)
        self.assertEqual((self.dir / 'updates.json').read_text(), before)


if __name__ == '__main__':
    unittest.main()

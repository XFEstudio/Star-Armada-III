"""Rebuild both editor maps and the mod from the public CN 1.4 archive."""
import argparse
import gzip
import json
import os
import subprocess
import tempfile
from pathlib import Path

from split_maps import (NAME, PURE, MOD_FILE, assets, declared, doc, edition,
                        file_hash, parts, LOCAL, mod_info, mpyq, pack)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / '国服1.4版' / (PURE + '.SC2Map')
PIN = 'c6f345683a6f104bbd223a28abbbd127f32543ad605ecb657544d47f949d01d3'
RELEASE = ROOT / '双版本分账号发布'


def rebuild(base, destination):
    if not __debug__:
        raise RuntimeError('Run without -O to keep all checks enabled')
    if destination.exists():
        raise FileExistsError(destination)
    if file_hash(base) != PIN:
        raise ValueError('Expected the CN 1.4 source archive. Check the Git LFS download.')
    destination.parent.mkdir(parents=True, exist_ok=True)
    archive = mpyq.MPQArchive(str(base))
    try:
        with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
            work = Path(tmp)
            tree = work / 'source'
            result = work / 'release'
            (result / 'Maps').mkdir(parents=True)
            (result / 'Mods').mkdir()
            paths = json.loads((HERE / 'paths.json').read_text('utf8'))
            originals = {}
            for name in paths:
                path = (tree / name.replace('\\', '/')).resolve()
                if not path.is_relative_to(tree.resolve()):
                    raise ValueError('Invalid source path')
                path.parent.mkdir(parents=True, exist_ok=True)
                originals[name] = archive.read_file(name)
                path.write_bytes(originals[name])
            moved = assets(archive)
            keep = set(archive.files) - moved
            mod = result / 'Mods' / MOD_FILE
            pack(base, mod, moved, mod_info(archive))
            mod_sha = file_hash(mod)
            for label, name in [('pure', PURE), ('2027', NAME)]:
                spec = json.loads((RELEASE / (name + '.json')).read_text('utf8'))
                assert spec['dependency_sha256'] == mod_sha
                with gzip.open(HERE / (label + '.patch.gz'), 'rb') as stream:
                    subprocess.run(['git', '-c', 'core.autocrlf=false', 'apply', '--no-index',
                                    '--binary', '--whitespace=nowarn', '-p2', '-'],
                                   cwd=tree, input=stream.read(), check=True,
                                   env={**os.environ, 'GIT_CEILING_DIRECTORIES': str(work.resolve())})
                changes = {}
                for key, old in originals.items():
                    data = (tree / key.replace('\\', '/')).read_bytes()
                    if data != old:
                        changes[key.encode()] = data
                head, body, deps, tail = doc(archive)
                if b'DocumentHeader' in changes:
                    replacement = changes[b'DocumentHeader']
                    assert replacement[:48] == head[:48]
                    refs, tail = parts(replacement)
                    assert refs == deps
                    head = replacement
                changes.update(declared(head, body, deps + [LOCAL], tail))
                path = result / 'Maps' / (name + '.SC2Map')
                pack(base, path, keep, changes)
                rebuilt = mpyq.MPQArchive(str(path))
                try:
                    assert edition(rebuilt) == name and doc(rebuilt)[2] == spec['references']
                finally:
                    rebuilt.file.close()
                digest = file_hash(path)
                if digest != spec['main_sha256']:
                    raise ValueError(f'{name}: SHA-256 mismatch {digest}')
                print(name, digest, flush=True)
            print(MOD_FILE, mod_sha, flush=True)
            result.rename(destination)
    finally:
        archive.file.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='New output folder')
    parser.add_argument('--base', type=Path, default=BASE)
    args = parser.parse_args()
    rebuild(args.base, args.destination)

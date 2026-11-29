#!/usr/bin/env python3
"""Replace a file of the store in place, and record it in MANIFEST.csv.

    python3 tools/replace.py <file in assets/> <new version of it>

The file keeps its name: nothing that points at it has to change. TTS caches a
file by its address and never asks again, so the mod's beta release loads a
replaced file as <file>?v=<first 8 characters of its sha256>, a new address:
loader/build_release.py --store-manifest reads the `remplace` column this tool
fills (the date of the last replacement) and versions every address of it.

The new version must be the same kind of file (same extension); for a JPG or
PNG, the same width and height unless --resize is given (a texture whose size
changes can shift on its model). Refused: a file not in the manifest, the
veil backdrops (their own rules, see README), and bytes identical to the old
ones (nothing to replace).
"""
import csv
import datetime
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(HERE, 'MANIFEST.csv')
ASSETS = os.path.join(HERE, 'assets')
FIELDS = ['fichier', 'sha256', 'octets', 'lot', 'origine', 'remplace']


def image_size(path):
    """(width, height) of a JPG or PNG, None for anything else. Read from the
    file's header, so no image library is needed."""
    with open(path, 'rb') as f:
        head = f.read(26)
        if head[:8] == b'\x89PNG\r\n\x1a\n':
            return int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')
        if head[:2] != b'\xff\xd8':
            return None
        f.seek(2)
        while True:
            marker = f.read(4)
            if len(marker) < 4 or marker[0] != 0xFF:
                return None
            size = int.from_bytes(marker[2:4], 'big')
            if 0xC0 <= marker[1] <= 0xCF and marker[1] not in (0xC4, 0xC8, 0xCC):
                frame = f.read(5)
                return int.from_bytes(frame[3:5], 'big'), int.from_bytes(frame[1:3], 'big')
            f.seek(size - 2, 1)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    if len(args) != 2:
        sys.exit(__doc__)
    name, new = args
    name = name.split('assets/')[-1]
    if name.startswith('veil-backdrops/'):
        sys.exit('veil backdrops are never replaced under the same name (README)')
    old_path = os.path.join(ASSETS, name)
    if not os.path.isfile(old_path):
        sys.exit('not in assets/: ' + name)
    if os.path.splitext(new)[1].lower() != os.path.splitext(name)[1].lower():
        sys.exit('not the same kind of file: %s -> %s' % (name, new))

    with open(MANIFEST, encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    row = next((r for r in rows if r['fichier'] == name), None)
    if row is None:
        sys.exit('not in MANIFEST.csv: ' + name)

    body = open(new, 'rb').read()
    sha = hashlib.sha256(body).hexdigest()
    if sha == row['sha256']:
        sys.exit('same bytes as the file in the store, nothing to replace')
    a, b = image_size(old_path), image_size(new)
    if a and b and a != b and '--resize' not in argv:
        sys.exit('image size changes %dx%d -> %dx%d (add --resize if that is wanted)' % (a + b))

    shutil.copyfile(new, old_path)
    row['sha256'] = sha
    row['octets'] = str(len(body))
    row['remplace'] = datetime.date.today().isoformat()
    with open(MANIFEST, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, restval='', lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k: (r.get(k) or '') for k in FIELDS})
    print('%s replaced (%d bytes), the beta loads it as %s?v=%s' % (name, len(body), name, sha[:8]))


if __name__ == '__main__':
    main(sys.argv)

#!/usr/bin/env python3
"""Patch the HKL SiteGround source ZIP to build with Next.js Webpack.

Usage: python scripts/patch-siteground-build.py input.zip output.zip
The original archive is not changed. No credentials or source files are edited.
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile


def patch(source, destination):
    if source.resolve() == destination.resolve():
        raise ValueError('Use a different output path to preserve the original ZIP.')
    if destination.exists():
        raise FileExistsError(destination)
    with ZipFile(source) as original:
        manifest = json.loads(original.read('package.json'))
        if manifest.get('name') != 'hkl-siteground':
            raise ValueError('Expected the converted hkl-siteground deployment ZIP.')
        if manifest.get('scripts', {}).get('build') not in ('next build', 'next build --webpack'):
            raise ValueError('Unexpected existing build script; review it manually.')
        manifest['scripts']['build'] = 'next build --webpack'
        content = (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
        with ZipFile(destination, 'x') as updated:
            updated.comment = original.comment
            for entry in original.infolist():
                updated.writestr(entry, content if entry.filename == 'package.json' else original.read(entry))
    with ZipFile(destination) as updated:
        if updated.testzip() is not None:
            raise ValueError('Output archive integrity check failed.')
    print(f'Updated SiteGround archive: {destination}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    patch(args.source, args.destination)

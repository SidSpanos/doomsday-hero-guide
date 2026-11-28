#!/usr/bin/env bash
# Cloudflare Pages build: rebuild index.html, then copy the site (everything except git/build files) into dist/
set -euo pipefail
python3 src/build.py
rm -rf dist && mkdir dist
tar --exclude=./.git --exclude=./.github --exclude=./src --exclude=./dist --exclude=./README.md --exclude=./.gitignore -cf - . | tar -xf - -C dist
echo "dist: $(find dist -type f | wc -l) files, $(du -sh dist | cut -f1)"

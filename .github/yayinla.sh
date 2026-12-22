#!/bin/bash
# Klasöre bakar; değişen bir şey varsa siteye işler.
set -e
pip install -q pillow && python .github/pastalar.py
git add -A y
git diff --cached --quiet && exit 0
git -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' commit -qm 'Yeni pasta fotoğrafları'
git pull -q --rebase && git push -q
gh api -X POST "repos/$GITHUB_REPOSITORY/pages/builds"

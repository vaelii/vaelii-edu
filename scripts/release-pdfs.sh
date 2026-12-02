#!/usr/bin/env bash
# SPDX-License-Identifier: CC-BY-NC-SA-4.0
# Copyright © 2026 Vaelii LLC and the Vaelii contributors.
#
# Builds the textbook and both courses' slides at tag TAG, each in a light and a dark theme,
# and attaches the six PDFs to the GitHub release for TAG:
#
#   scripts/release-pdfs.sh [-n] TAG
#
# The PDFs are printed from a clean worktree at TAG, so nothing uncommitted reaches them,
# and are named for the theme and the tag, vaelii-textbook-light-TAG.pdf to
# vaelii-course-reasoning-slides-dark-TAG.pdf, under target/release/TAG/. The script
# refuses a tag with no release; it creates no release. An asset of the same name on the
# release is replaced. -n builds and stops before the upload. gh uses the account
# GH_TOKEN names, when set.
set -euo pipefail

dry=
if [ "${1:-}" = "-n" ]; then dry=1; shift; fi
if [ $# -ne 1 ]; then
  echo "usage: scripts/release-pdfs.sh [-n] TAG" >&2
  exit 2
fi
tag=$1
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"

git rev-parse -q --verify "refs/tags/$tag^{commit}" >/dev/null ||
  { echo "release-pdfs: no tag $tag here; git fetch --tags" >&2; exit 1; }
tree=$(mktemp -d "${TMPDIR:-/tmp}/vaelii-edu-release.XXXXXX")
cleanup() { git -C "$root" worktree remove --force "$tree" >/dev/null 2>&1 || true; rm -rf "$tree"; }
trap cleanup EXIT
git worktree add -q --detach "$tree" "$tag"

# The release repository is the public home in project.clj, not the origin, which is the
# private development remote. The PDFs print the same URL.
repo=$(sed -nE 's#^[[:space:]]*:url[[:space:]]+"https://github\.com/([^"]+)".*#\1#p' "$tree/project.clj")
repo=${repo%.git}
repo=${repo%/}
[ -n "$repo" ] || { echo "release-pdfs: project.clj has no GitHub :url" >&2; exit 1; }
if [ -z "$dry" ]; then
  gh api "repos/$repo/releases/tags/$tag" --silent 2>/dev/null ||
    { echo "release-pdfs: $repo has no release for $tag; create it first" >&2; exit 1; }
fi

python3 "$tree/scripts/build-pdf.py" all

out="$root/target/release/$tag"
mkdir -p "$out"
assets=()
for name in vaelii-textbook vaelii-course-engineering-slides vaelii-course-reasoning-slides; do
  for theme in light dark; do
    cp "$tree/target/pdf/$name-$theme.pdf" "$out/$name-$theme-$tag.pdf"
    assets+=("$out/$name-$theme-$tag.pdf")
  done
done
ls -l "${assets[@]}"
if [ -n "$dry" ]; then
  echo "release-pdfs: -n given; nothing uploaded"
  exit 0
fi
gh release upload "$tag" "${assets[@]}" --clobber --repo "$repo"
echo "release-pdfs: attached ${#assets[@]} PDFs to $repo $tag"

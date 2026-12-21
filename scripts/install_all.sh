#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

for pack in go/src go/test java/src java/test; do
  echo "Installing $pack"
  codeql pack install "$pack"
done

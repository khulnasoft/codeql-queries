#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

codeql test run --additional-packs=go go/test
codeql test run --additional-packs=java java/test

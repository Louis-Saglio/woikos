#!/bin/sh
# Every code-quality gate of the repository; exits non-zero if one fails.
#   JavaScript: ESLint with 0 A.D.'s configuration (npm install once).
#   Python: ruff (lint and format).  Shell: shellcheck.
set -u
repo=$(cd "$(dirname "$0")/.." && pwd)
cd "$repo" || exit 1
status=0
npx --no-install eslint --max-warnings 0 mod tools || status=1
ruff check tools || status=1
ruff format --check tools || status=1
shellcheck tools/*.sh || status=1
[ "$status" -eq 0 ] && echo "lint: all checks passed"
exit "$status"

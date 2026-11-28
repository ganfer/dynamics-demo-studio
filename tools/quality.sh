#!/usr/bin/env bash
# Shared release/CI quality gate, executed in GitHub-hosted Linux jobs.
set -euo pipefail
python -m pip install --disable-pip-version-check --only-binary=:all: -r requirements-dev.txt
python -m ruff check package.py tools tests .github/skills/dynamics-demo/scripts
curl --fail --silent --show-error --location --retry 3 -o "$RUNNER_TEMP/m365-schema.json" https://developer.microsoft.com/json-schemas/teams/v1.28/MicrosoftTeams.schema.json
python tools/validate_manifest.py "$RUNNER_TEMP/m365-schema.json"
mkdir -p "$RUNNER_TEMP/qa-bin"
(
  cd "$RUNNER_TEMP/qa-bin"
  curl --fail --silent --show-error --location --retry 3 -o actionlint.tar.gz https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz
  echo '8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8  actionlint.tar.gz' | sha256sum -c -
  tar -xzf actionlint.tar.gz actionlint
  curl --fail --silent --show-error --location --retry 3 -o gitleaks.tar.gz https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz
  echo '551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb  gitleaks.tar.gz' | sha256sum -c -
  tar -xzf gitleaks.tar.gz gitleaks
)
# Narrow compatibility exception: actionlint 1.7.12 does not know concurrency.queue.
"$RUNNER_TEMP/qa-bin/actionlint" -shellcheck= -pyflakes= -ignore 'unexpected key "queue" for "concurrency" section'
mkdir -p "$RUNNER_TEMP/secret-snapshot"
git archive HEAD | tar -x -C "$RUNNER_TEMP/secret-snapshot"
"$RUNNER_TEMP/qa-bin/gitleaks" dir "$RUNNER_TEMP/secret-snapshot" --redact=100 --no-banner
python -m coverage run -m unittest discover -s tests
python -m coverage report --fail-under=60
python -m coverage xml -o coverage.xml
{
  echo '### Python line coverage'
  echo '~~~text'
  python -m coverage report
  echo '~~~'
} >> "$GITHUB_STEP_SUMMARY"

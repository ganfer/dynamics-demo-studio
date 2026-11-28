# Contributing

Use GitHub Flow: create a short-lived branch from main, open a focused pull request, review, pass CI and squash merge. Keep commits understandable. Never use a real customer or tenant as a committed fixture.

Run locally:
```sh
python -m unittest discover -s tests
python package.py
```

Use Python 3.12 for release builds. Prefer standard-library dependencies, document any new dependencies, and add tests for new behavior and failure paths. Preserve the public skill contract, stable app ID and safe offline default. Maintain the source baseline and milestone changelog consistently; the release workflow assigns actual versions automatically. Do not hand-edit build artifacts. See docs/RELEASING.md.

This is a public MIT-licensed pre-release pilot. Contributions must be suitable for distribution under the [MIT License](LICENSE); contribute only material you have the right to license. Employer, customer and IP policies remain applicable to contributions and professional deployments.

Use Conventional Commits for squash merge titles (e.g. `feat:`, `fix:`, `docs:`, `ci:`, `chore:`). Dependabot-generated titles are exempt. This is a review convention, not an enforced branch rule. Review all changes to workflow permissions, release scripts and development tool pins. See [development checks](docs/DEVELOPMENT.md).

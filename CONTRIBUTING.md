# Contributing

Thank you for helping improve `cross-platform-updater-skill`!

By participating in this project, you agree to abide by our
[Code of Conduct](./CODE_OF_CONDUCT.md). For security-sensitive findings, see
our [Security Policy](./SECURITY.md).

## Licensing of Contributions (Apache-2.0)

Unless you explicitly state otherwise, any contribution intentionally submitted
for inclusion in this repository (e.g., via Pull Request) shall be licensed
under the **Apache License, Version 2.0** (Section 5), without any additional
terms or conditions. See [LICENSE](./LICENSE) and [NOTICE](./NOTICE) for details.

## Guidelines

1. **Follow the Agent Skills spec:**
   - Keep the canonical skill at `skills/cross-platform-updater/SKILL.md`.
   - Ensure the frontmatter `name` matches the directory name (`cross-platform-updater`).
   - Keep `description` concise and under 1024 characters.
2. **Respect Progressive Disclosure:**
   - Keep `SKILL.md` concise (ideally under 350 lines).
   - Place deep technical specifications in `skills/cross-platform-updater/references/`.
3. **Preserve Security Invariants:**
   - Never weaken Ed25519 verify-before-parse, constant-time comparisons, `--token-stdin`, HTTPS host allowlists, or rollback-lock non-leakage rules.
4. **Verify Before Opening a PR:**
   - Ensure every relative markdown link points to an existing file.
   - Ensure `assets/banner.svg` remains valid XML.
   - Run `python3 scripts/build_docs.py --out _site` to confirm the GitHub Pages site builds cleanly.
   - GitHub Actions (`validate-skill.yml`) checks all of these automatically on every push and pull request.

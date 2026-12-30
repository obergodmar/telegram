# Cattegram project instructions

Follow the shared baseline and applicable skills from
[agent-workflows](https://github.com/obergodmar/agents).

- Run local tools in direnv/devenv. Nix owns Whiskers, Python and quality tools;
  Python exporters use only the standard library. Keep `devenv.lock` versioned.
- Edit `templates/` and regenerate `src/`; do not hand-edit generated themes.
  `dist/` contains ignored installable artifacts.
- Use `cattegram-check` for non-mutating validation and `cattegram-format` /
  `cattegram-lint-fix` for explicit fixes. `cattegram-build` builds all clients.
- Python formatting belongs to Ruff, Nix to nixfmt, shell to shfmt, YAML to
  yamlfmt. Templates and generated colors are validated by Whiskers and tests.
  There is no configured static Python type checker; do not describe lint or
  tests as type checking.
- Native macOS has source generation only; do not claim an installable export.
- Building, committing or pushing does not update Telegram cloud themes.
  Publishing to the existing `cattegram_*` links is a separate manual release.
  Do not claim that a theme was published without evidence from Telegram.

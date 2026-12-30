{
  pkgs,
  lib,
  config,
  ...
}:
let
  clients = [
    "android"
    "desktop"
    "ios"
    "macos"
  ];
  exporters = [
    "android"
    "desktop"
    "ios"
  ];
  inProject = command: ''
    set -euo pipefail
    cd ${lib.escapeShellArg config.devenv.root}
    ${command}
  '';
in
{
  packages = [
    pkgs.catppuccin-whiskers
    pkgs.python3
    pkgs.just
    pkgs.ruff
    pkgs.nixfmt
    pkgs.shfmt
    pkgs.shellcheck
    pkgs.yamlfmt
  ];

  scripts =
    lib.genAttrs (map (client: "cattegram-generate-${client}") clients) (
      name:
      let
        client = lib.removePrefix "cattegram-generate-" name;
      in
      {
        description = "Regenerate ${client} sources with Whiskers (all four flavors)";
        exec = inProject ''exec whiskers templates/${client}.tera "$@"'';
      }
    )
    // lib.genAttrs (map (client: "cattegram-export-${client}") exporters) (
      name:
      let
        client = lib.removePrefix "cattegram-export-" name;
      in
      {
        description = "Export checked-in ${client} sources to dist/${client}";
        exec = inProject ''exec python3 scripts/export-${client}.py "$@"'';
      }
    )
    // lib.genAttrs (map (client: "cattegram-build-${client}") clients) (
      name:
      let
        client = lib.removePrefix "cattegram-build-" name;
      in
      {
        description =
          if client == "macos" then
            "Regenerate native macOS sources (no exporter available)"
          else
            "Regenerate and export ${client} themes (all four flavors)";
        exec = inProject (
          if client == "macos" then
            ''exec cattegram-generate-macos "$@"''
          else
            ''
              cattegram-generate-${client}
              exec cattegram-export-${client} "$@"
            ''
        );
      }
    )
    // {
      cattegram-format = {
        description = "Format maintained Python, Nix, shell and YAML files";
        exec = inProject ''
          ruff format scripts
          nixfmt devenv.nix
          shfmt -i 2 -w .envrc
          yamlfmt devenv.yaml
        '';
      };
      cattegram-format-check = {
        description = "Check formatting without changing files";
        exec = inProject ''
          ruff format --check scripts
          nixfmt --check devenv.nix
          shfmt -i 2 -d .envrc
          yamlfmt -lint devenv.yaml
        '';
      };
      cattegram-lint = {
        description = "Lint maintained Python and shell files";
        exec = inProject ''
          ruff check scripts
          shellcheck .envrc
          bash -n .envrc
        '';
      };
      cattegram-lint-fix = {
        description = "Apply safe Python lint fixes";
        exec = inProject ''exec ruff check --fix scripts "$@"'';
      };
      cattegram-check = {
        description = "Check formatting, lint, tests and generated theme consistency";
        exec = inProject ''
          cattegram-format-check
          cattegram-lint
          cattegram-test
          ${lib.concatMapStringsSep "\n" (client: "cattegram-generate-${client} --check") clients}
        '';
      };
      cattegram-build = {
        description = "Build all clients and flavors with default export options";
        exec = inProject ''
          if [ "$#" -ne 0 ]; then
            echo "Use cattegram-build-<client> to pass client-specific options." >&2
            exit 2
          fi
          ${lib.concatMapStringsSep "\n" (client: "cattegram-build-${client}") clients}
        '';
      };
      cattegram-test = {
        description = "Run exporter and contrast tests";
        exec = inProject ''exec python3 -m unittest discover -s scripts -p 'test_*.py' "$@"'';
      };
    };

  enterTest = ''
    cattegram-check
  '';
}

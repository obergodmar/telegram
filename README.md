<h3 align="center">
	<img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/misc/transparent.png" height="30" width="0px"/>
	Cattegram for <a href="https://telegram.org">Telegram</a>
	<img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/misc/transparent.png" height="30" width="0px"/>
</h3>

Cattegram is my personal take on [Catppuccin for Telegram](https://github.com/catppuccin/telegram),
with colors, accents, and a shared wallpaper tuned to my taste across all four flavors.

Follow [Cattegram on Telegram](https://t.me/cattegram) for theme updates.

<p align="center">
    <a href="https://github.com/obergodmar/telegram/stargazers"><img src="https://img.shields.io/github/stars/obergodmar/telegram?colorA=363a4f&colorB=b7bdf8&style=for-the-badge"></a>
    <a href="https://github.com/obergodmar/telegram/issues"><img src="https://img.shields.io/github/issues/obergodmar/telegram?colorA=363a4f&colorB=f5a97f&style=for-the-badge"></a>
    <a href="https://github.com/obergodmar/telegram/contributors"><img src="https://img.shields.io/github/contributors/obergodmar/telegram?colorA=363a4f&colorB=a6da95&style=for-the-badge"></a>
</p>

<p align="center">
  <img src="assets/logo.png" width="320" alt="Cattegram logo"/>
</p>

## Previews

<details>
<summary>🖥 Desktop</summary>
<details>
<summary>🌻 Latte</summary>
<img src="assets/desktop/latte.png" alt="Cattegram Latte on Desktop"/>
</details>
<details>
<summary>🪴 Frappé</summary>
<img src="assets/desktop/frappe.png" alt="Cattegram Frappé on Desktop"/>
</details>
<details>
<summary>🌺 Macchiato</summary>
<img src="assets/desktop/macchiato.png" alt="Cattegram Macchiato on Desktop"/>
</details>
<details>
<summary>🌿 Mocha</summary>
<img src="assets/desktop/mocha.png" alt="Cattegram Mocha on Desktop"/>
</details>
</details>

<details>
<summary>📱 Mobile</summary>
<details>
<summary>🌻 Latte</summary>
<img src="assets/mobile/latte.jpg" width="360" alt="Cattegram Latte on Mobile"/>
</details>
<details>
<summary>🪴 Frappé</summary>
<img src="assets/mobile/frappe.jpg" width="360" alt="Cattegram Frappé on Mobile"/>
</details>
<details>
<summary>🌺 Macchiato</summary>
<img src="assets/mobile/macchiato.jpg" width="360" alt="Cattegram Macchiato on Mobile"/>
</details>
<details>
<summary>🌿 Mocha</summary>
<img src="assets/mobile/mocha.jpg" width="360" alt="Cattegram Mocha on Mobile"/>
</details>
</details>

## Usage

* [🌻 Latte](https://t.me/addtheme/cattegram_latte)
* [🪴 Frappé](https://t.me/addtheme/cattegram_frappe)
* [🌺 Macchiato](https://t.me/addtheme/cattegram_macchiato)
* [🌿 Mocha](https://t.me/addtheme/cattegram_mocha)

1. Choose your flavour from the list above
2. Open the link with your Telegram client of choice
3. Apply the theme
4. Enjoy!

## Development

### Development environment

Install Nix, [devenv](https://devenv.sh/getting-started/), and
[direnv with its shell hook](https://direnv.net/docs/hook.html), then run:

```sh
direnv allow
cattegram-build
```

The environment supplies Whiskers, Python 3, and Just. `devenv.lock` pins the
Nix inputs; keep it in version control. Shell entry does not build themes.
Without direnv, use `devenv shell -- cattegram-build`.

| Command | Result (Latte, Frappé, Macchiato, and Mocha) |
| --- | --- |
| `cattegram-build` | Regenerate all clients and export the supported formats |
| `cattegram-build-android` | Regenerate sources and write `dist/android/*.attheme` |
| `cattegram-build-ios` | Regenerate sources and write `dist/ios/*.tgios-theme` |
| `cattegram-build-desktop` | Regenerate sources and write `dist/desktop/*.tdesktop-theme` |
| `cattegram-build-macos` | Regenerate `src/*/macos`; no separate exporter is available |
| `cattegram-test` | Run exporter and contrast tests |

The per-client build commands pass their arguments to the exporter, for example:

```sh
cattegram-build-android --wallpaper assets/wallpaper.jpg
cattegram-build-desktop --wallpaper assets/wallpaper.jpg
cattegram-build-ios --wallpaper-slug WALLPAPER_ID
```

Use `cattegram-generate-<client>` to regenerate sources only (arguments go to
Whiskers), or `cattegram-export-<client>` to export existing sources only
(Android, iOS, and Desktop). `cattegram-build-macos` accepts Whiskers arguments.
Relative paths in these commands are resolved from the repository root.
`cattegram-check` checks formatting, lint, exporter/contrast tests, and whether
generated sources match the templates. `devenv test` runs this same gate.
Use `cattegram-format` and `cattegram-lint-fix` to apply formatting and safe lint
fixes explicitly. Ruff owns Python formatting, nixfmt owns Nix, shfmt owns shell,
and yamlfmt owns YAML. No static Python type checker is configured.

### Manual commands

Edit the files in `templates/` and regenerate `src/` with
[Whiskers](https://github.com/catppuccin/whiskers) (the templates declare version 2.3.0):

```sh
whiskers templates/ios.tera
```

Replace `ios` with the client you want to build, or run `just build` to regenerate
all clients. Export installable files with Python 3.9 or newer:

| Client | Export command | Output directory | File extension |
| --- | --- | --- | --- |
| iOS | `python3 scripts/export-ios.py` | `dist/ios/` | `.tgios-theme` |
| Android | `python3 scripts/export-android.py` | `dist/android/` | `.attheme` |
| Desktop | `python3 scripts/export-desktop.py` | `dist/desktop/` | `.tdesktop-theme` |

Each exporter creates all four flavors from the checked-in sources; it does not
regenerate templates. Send the desired file as a document in Telegram, open it
with the matching client, and apply the preview. Exports do not update the
published theme links above. By default, exports do not include wallpapers.

To embed a JPG or PNG chat background in all four Desktop themes, run:

```sh
python3 scripts/export-desktop.py --wallpaper assets/wallpaper.jpg
```

This creates `.tdesktop-theme` archives containing the colors and background
image, without tiling. Use your own image path if needed.

Android can also embed the image directly in each `.attheme` file:

```sh
python3 scripts/export-android.py --wallpaper assets/wallpaper.jpg
```

iOS themes reference a Telegram cloud wallpaper instead of embedding image bytes.
Open the desired background in Telegram and use Share to copy its `https://t.me/bg/ID`
link. Pass the ID (without the URL prefix or query parameters):

```sh
python3 scripts/export-ios.py --wallpaper-slug WALLPAPER_ID
```

Replace `WALLPAPER_ID` with the actual image wallpaper ID. This option supports
photo wallpapers without blur or motion; patterned backgrounds with color and
intensity parameters are not handled. iOS needs access to Telegram to fetch the
image. If you only have a local image, you can apply the exported theme and then
choose the image manually in Settings > Appearance > Chat Background.

Run the exporter and contrast tests with:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py'
```

## 💝 Thanks to

- [Andreas Grafen](https://github.com/andreasgrafen)
- [ghostx31](https://github.com/ghostx31)
- [Name](https://github.com/NamesCode)
- [jasoncrevier](https://github.com/jasoncrevier)

&nbsp;

<p align="center"><img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/footers/gray0_ctp_on_line.svg?sanitize=true" /></p>
<p align="center">Copyright &copy; 2021-present <a href="https://github.com/catppuccin" target="_blank">Catppuccin Org</a>
<p align="center"><a href="https://github.com/catppuccin/catppuccin/blob/main/LICENSE"><img src="https://img.shields.io/static/v1.svg?style=for-the-badge&label=License&message=MIT&logoColor=d9e0ee&colorA=363a4f&colorB=b7bdf8"/></a></p>

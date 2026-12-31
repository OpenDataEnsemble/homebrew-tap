# Open Data Ensemble Homebrew tap

[Homebrew](https://brew.sh) formula for `synk`, the [Synkronus CLI](https://docs.opendataensemble.org/docs/reference/synkronus-cli). It installs the stable release binaries from [OpenDataEnsemble/ode](https://github.com/OpenDataEnsemble/ode/releases) on macOS (Apple silicon and Intel).

On Linux and Windows, use the [other install options](https://docs.opendataensemble.org/docs/reference/synkronus-cli#installation).

## Install

```sh
brew install opendataensemble/tap/synk
synk version
```

Use the full name shown above. Homebrew may ask you to confirm that you trust the formula. The full name limits that trust to `synk`, not everything in the tap.

`synk version` also tries to contact your Synkronus server, so a server error is expected before you log in.

## Upgrade or remove

```sh
brew upgrade synk
brew uninstall synk
```

## If you used the install script before

The script installs `synk` in `~/.local/bin` by default, which can take priority over the Homebrew version. Check which copies you have:

```sh
type -a synk
```

To switch to Homebrew:

1. Delete the old copy: `rm ~/.local/bin/synk`
2. In your shell configuration file, remove the blocks between the `# >>> synkronus-cli ... >>>` and `# <<< synkronus-cli ... <<<` markers. Keep the PATH block if you use other programs in `~/.local/bin`.
3. Open a new terminal.

Your Synkronus settings are not affected.

## New releases

The [update workflow](.github/workflows/update.yml) opens a pull request for each new stable ODE release. Release candidates are skipped. The ODE release workflow starts it. If that fails, start **Update formula** from the Actions tab.

## Problems

Report them in the [ODE issue tracker](https://github.com/OpenDataEnsemble/ode/issues).

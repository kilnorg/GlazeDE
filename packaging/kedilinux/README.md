# Glaze on KediLinux

[KediLinux](https://kedilinux.org/) is an x86_64 fork of Pisi GNU/Linux. It uses
OpenRC with elogind instead of systemd, and PISI packages (`pspec.xml` plus
`actions.py`). This directory holds the PISI recipe for Glaze.

Installing Glaze adds a "Glaze" entry to the login screen
(`/usr/share/wayland-sessions/glaze.desktop`). It never replaces the default
LXQt session, edits the display manager configuration or touches the bootloader.

## Files

| File | Purpose |
|---|---|
| `glaze/pspec.xml` | Package metadata, build and runtime dependencies (all from the Kedi repo). |
| `glaze/actions.py` | Builds the Rust workspace and the two GTK4 apps with cargo, installs binaries, session entry, themes, man pages and completions. |
| `glaze/files/glaze-session.desktop` | Session entry. Runs `glaze-session run --backend glaze`, because Kedi ships no Sway fallback. |
| `glaze/files/glaze-settings.desktop` | Glaze Settings app entry. |
| `refresh-archive.sh` | Points `pspec.xml` at the GitHub tarball of a ref pushed to `kilnorg/GlazeDE`, filling in the sha1 and `WorkDir`. |

## Build on KediLinux

```sh
packaging/kedilinux/refresh-archive.sh <tag-or-commit>   # on any host with curl
sudo pisi it -c system.devel                             # on Kedi, once
cd packaging/kedilinux/glaze && sudo pisi build pspec.xml
sudo pisi it glaze-0.1.0-1-*.pisi
```

Cargo downloads crates during the build, so the build host needs network.

## What differs from Debian/Fedora

- **No systemd.** Glaze runs machine power actions through `loginctl` (elogind)
  when `systemctl` is missing, and updates only the D-Bus activation
  environment when no `systemd --user` manager runs.
- **Seat access** goes through libseat (`libseatd`), which talks to elogind.
- **No Sway.** The session uses the Glaze compositor directly.

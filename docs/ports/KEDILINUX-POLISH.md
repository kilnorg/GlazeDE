# KediLinux port: polish plan (for Codex or any agent)

**Goal:** make GlazeDE ready for a pull request to
[`kedilinux/kedilinux`](https://github.com/kedilinux/kedilinux) that adds
`main/glaze/`. The user wants it bug-free before that PR. Read
`docs/ports/KEDILINUX.md` first: it has the environment, the working build
setup, the VM, and everything already verified. Do the tasks in order; each has
a done-criterion. Update the status column here and the log in
`KEDILINUX.md` before you stop.

## Ground rules

- GitHub org is `kilnorg`. Never push to or link `achillesorg`.
- Commit author `Mandrusia <143601569+Mandrusian@users.noreply.github.com>`,
  no AI trailers, never force-push. Commit only files you changed: the user
  keeps unrelated staged work in this checkout (use a temporary `git worktree`
  when a file you change also has their staged hunks).
- **Do not open the Kedi PR** and do not contact Kedi maintainers. The user
  decides when.
- Never type, store or log passwords. The VM user password belongs to the
  user; if a step needs sudo in the VM and you do not have it from the user in
  this session, stop and ask.
- Proof is a run on Kedi (chroot build, VM session, screenshot or uploaded
  log), not a unit test alone. Save screenshots under `docs/screens/kedi/`.
- Kedi rule: packages must not depend on `mudur` or `sysvinit`.
- Mac disk is tight (check `df -h ~`; keep ≥ 3 GB free).

## Current state (2026-12-01)

Verified on an installed KediLinux 1.0.0 VM: LightDM → "Glaze" session,
elogind `Type=wayland` on `seat0`, compositor on DRM (`--backend udev`),
desktop, taskbar, Start search, apps launch with focus, shell restarts after a crash, session D-Bus via
`glaze-start` (22 names on the bus), no protocol errors after the Smithay
backport (`vendor/smithay/GLAZE-PATCH.md`).

## Tasks

| # | Task | Done when | Status |
|---|---|---|---|
| 1 | **Shell restart proof.** Kill the `glaze-shell` that `glaze-session` started (`kill -KILL`, pick the pid whose parent is `glaze-session`; a second `glaze-shell --toggle-start` helper may also run). | `~/.xsession-errors` shows `restarting 'glaze-shell' (1/3)` and the taskbar comes back; screenshot. | **done** 2026-12-01 ([screenshot](../screens/kedi/shell-restarted-2026-12-01.png)) |
| 1b | **Zombie helpers.** `glaze-compositor` spawns clients through `sh` (`crates/glaze-compositor/src/state.rs`, `Command::new("sh")`) and never reaps them: after Super toggled Start, `glaze-shell --toggle-start` stayed `<defunct>` with parent `glaze-compositor`. Reap children (wait in a thread, or `SIGCHLD` with `waitpid(-1, WNOHANG)` in the event loop) without touching processes the compositor does not own. | No `<defunct>` children of `glaze-compositor` after 20 Super presses and 10 app launches; unit or integration test for the reaper. | todo |
| 2 | **Keyboard layout.** The compositor starts with an empty `XkbConfig` (log: `layout: ""`), so non-US users (Kedi's audience is largely Turkish) get US keys. Read the layout from `XKB_DEFAULT_*`, then `/etc/X11/xorg.conf.d/00-keyboard.conf` (what Calamares writes), then Glaze config; expose it in Glaze Settings. | A Turkish-Q layout chosen in the installer works in the Glaze session (type `ğüşıöç` in a terminal); unit test for the config parsing. | todo |
| 3 | **Xwayland.** Log: `XWayland not started (is the xwayland package installed?)`. Find the Kedi package that ships `/usr/bin/Xwayland` (`curl -sL https://repo.kedilinux.org/1/pisi-index.xml.xz \| xz -dc \| grep -n Xwayland`), add it to `RuntimeDependencies` (or document why not), and test an X11-only app. | An X11 app (e.g. `xterm` or `xeyes`) opens in the Glaze session. | todo |
| 4 | **Title font.** Log: `no title font found: frames are drawn without title text`. Find which font the compositor looks for, pick the Kedi package that provides a suitable one (e.g. DejaVu/Noto), add it as a dependency. | Window frames show titles on Kedi; no warning in the log. | todo |
| 5 | **Power menu end to end** (elogind, no systemd): shut down, restart, suspend, log out, lock from the Start menu. Logout should go through `loginctl terminate-session`; plain SIGTERM to `glaze-session` did not end the session in testing. Lock needs a locker on Kedi (`swaylock` is in the repo) or the compositor's session-lock. | Each action works in the VM (suspend: VM pauses/resumes; lock: screen locks and unlocks with the user's own password typed by the user). | todo |
| 6 | **Portals without systemd.** `xdg-desktop-portal` and `-gtk` start by D-Bus activation on the new session bus. Test the file chooser from a GTK app and screenshotting via portal. | File chooser opens; no portal errors in the log. | todo |
| 7 | **First-window focus.** In the first session a new client did not get keyboard focus until clicked; in later tests it did. Reproduce from a cold boot (first login after reboot) and fix if it still happens. | Opening an app from Start or the taskbar gives it keyboard focus, three cold boots in a row. | todo |
| 8 | **`glaze status`.** It prints `backend : none` in a working session because the service's foreign-toplevel transport is not linked (`crates/glaze-backend/src/foreign_toplevel.rs::connect`). Either link it, or make `glaze status` report the compositor backend the shell actually uses. | `glaze status` shows `glaze-compositor` and the live window count. | todo |
| 9 | **Recipe review against Kedi conventions.** Compare with 2–3 recipes in `kedilinux/kedilinux/main/` (e.g. `kedi-desktop-lxqt`, `lightdm-openrc`, `pipewire`) and Pisi docs (https://developer.pisilinux.org/): `IsA`, `PartOf`, `License` values, whether extra files belong in the recipe's `files/` with `<AdditionalFiles>` instead of being read from the tarball, Turkish `Summary`/`Description` (`xml:lang="tr"`), `History` format. Keep build deps minimal; check every runtime dep name exists in the Kedi index. | `packaging/kedilinux/glaze/` matches Kedi style; a reviewer note in `KEDILINUX.md` lists each convention checked. | todo |
| 10 | **Release source.** Tag a release on `kilnorg/GlazeDE` (sync the needed commits there first via a PR, merge it), then `packaging/kedilinux/refresh-archive.sh <tag>`. No `file://` or commit-hash URLs in the final recipe. | `pspec.xml` points at the tagged tarball with the right sha1 and `WorkDir`; clean chroot `pisi build` passes from it. | todo |
| 11 | **Clean install and removal.** Fresh Kedi VM: `pisi it glaze`, log in to Glaze, log out, log in to LXQt, `pisi rm glaze`. | LXQt stays the default session throughout; after removal no Glaze files remain (`pisi lf glaze` before, `find / -name '*glaze*'` after, ignoring `~/.config`). | todo |
| 12 | **Low-end hardware.** Kedi targets old/low-end PCs. In the VM with `-m 2G`, measure session RSS (`ps -o rss,comm -C glaze-compositor,glaze-shell,glaze-service`) and idle CPU; compare with LXQt. | Numbers recorded in `KEDILINUX.md`; anything above LXQt by a large margin gets an issue with a profile. | todo |
| 13 | **Turkish UI strings** (nice to have). Check `crates/glaze-i18n` for a `tr` locale; add one for the shell's visible strings if it is small. | Shell shows Turkish under `LANG=tr_TR.UTF-8`. | optional |
| 14 | **Smithay patch exit plan.** Note in `vendor/smithay/GLAZE-PATCH.md` which Smithay release first contains upstream `ed563d936`; when Glaze moves to it, drop `vendor/smithay` and the `[patch.crates-io]` entry. | Doc updated; no code change required now. | todo |
| 15 | **Pre-PR checklist** (last). `cargo test --workspace`, clippy `-D warnings`, `cargo fmt --check` on the Mac; chroot `pisi build` from the tagged tarball; VM session smoke test (login, Start, launch, power menu, logout); `KEDILINUX.md` up to date; prepare the PR text (English + Turkish summary) in `docs/ports/KEDILINUX-PR.md` for the user. | All pass; the user has the PR text to review. | todo |

## How to test quickly (from `KEDILINUX.md`)

- Build: container `kedi-build` (Apple `container`, amd64 + Rosetta), chroot
  `/kedi`; after a restart redo the mounts and `dbus-daemon --system --fork`;
  `pisi build pspec.xml --ignore-sandbox --output-dir /root/r`.
- VM: `~/fedeos/iso-archive/kedi/kedi-disk.qcow2`, QEMU x86_64 TCG, QMP at
  `/tmp/kedi.sock`; serve files with `python3 -m http.server 8765` from
  `~/fedeos/iso-archive/kedi/build/`, collect logs with the PUT receiver
  (`/tmp/putsrv.py`, port 8766). In the VM run scripts as
  `curl -s 10.0.2.2:8765/x.sh | sh`; session log is `~/.xsession-errors`.
- Typing via QMP: click the target window first; Super toggles Start.

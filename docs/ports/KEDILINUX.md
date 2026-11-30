# KediLinux port — handoff

**Read this first if you are picking up the GlazeDE → KediLinux port.** Any agent
(Claude, Codex, Gemini, …) should be able to continue from this file alone. Update
the status table and the log at the bottom before you stop, especially when you are
about to hit a usage limit: the next agent starts from what is written here.

## Goal

Run GlazeDE on [KediLinux](https://kedilinux.org/) (x86_64) as an installable
PISI package that adds a "Glaze" session to the login screen.

## Facts about KediLinux (checked 2026-11-30)

- Fork of Pisi GNU/Linux, version 1.0.0, x86_64 only, default desktop LXQt,
  Calamares installer. Site and README are English + Turkish.
- **Init: OpenRC with elogind. No systemd.** Services are `/etc/init.d` scripts;
  Kedi packages them as `<name>-openrc` (e.g. `lightdm-openrc`).
- Packages: PISI (`.pisi`), recipes are `pspec.xml` + `actions.py` (+ `files/`).
  Docs: https://developer.pisilinux.org/. Kedi-specific recipes:
  https://github.com/kedilinux/kedilinux (`main/`). Upstream Pisi recipes:
  https://github.com/pisilinux/main. Rust example: `util/misc/fd-find` there.
- Repo index: `https://repo.kedilinux.org/1/pisi-index.xml.xz` (key
  `https://repo.kedilinux.org/kedi.asc`, fingerprint
  `9E85 F9FD 3DA7 B18E 1C3B 83B1 4254 4D8F 3BF9 CD4A`).
- ISOs: `https://iso.kedilinux.org/1.0.0/kedilinux-base-1.0.0-x86_64.iso`
  (1.3 GB, no desktop) and `kedilinux-lxqt-1.0.0-x86_64.iso` (2.4 GB), with
  `sha256sums-*.txt` beside them.
- Build on Kedi: `sudo pisi it -c system.devel`, then `sudo pisi build pspec.xml`.
- Versions in the Kedi repo that Glaze needs (all present): rust 1.100.1,
  gtk4 4.24.2 (+`-devel`), gtk4-layer-shell 1.3.0 (+`-devel`), elogind 257.16,
  libseatd (+`-devel`), libinput 1.31.3, mesa 26.3.1, libxkbcommon 1.13.2,
  wayland 1.26.0, libdrm, eudev 3.2.14, dbus, xdg-desktop-portal(-gtk), foot,
  grim, swaylock, lightdm, sddm.
- **Not in the Kedi repo:** `sway` (Glaze's fallback compositor), `greetd`,
  `seatd` daemon (only the library), a package named `xwayland`.

To re-check package names, stream the index (no file saved):

```sh
curl -sL https://repo.kedilinux.org/1/pisi-index.xml.xz | xz -dc | grep -o '<Name>[^<]*</Name>' | sort -u | grep -i <word>
```

## What is done

| Step | State | Where |
|---|---|---|
| Power actions use `loginctl` when `systemctl` is missing | done, unit-tested | `crates/glaze-power/src/{env,command}.rs` (`has_systemctl`, `power_tool`) |
| Session skips `--systemd` and the `systemctl --user` portal start without a systemd user manager | done, tests pass | `crates/glaze-session/src/lib.rs` (`systemd_user_running`) |
| PISI recipe | **builds and installs** in the Kedi chroot: `glaze-0.1.0-1-p2-x86_64.pisi`, 25.7 MB, all 6 binaries link, `glaze-session check --backend glaze` finds all components | `packaging/kedilinux/glaze/` |
| `foot` dropped from runtime deps | Kedi's `foot` 1.28.0 conflicts with `ncurses` over `/usr/share/terminfo/f/foot*` (their bug); Glaze only names foot in tests | `pspec.xml` |
| Session entry uses `--backend glaze` (no Sway on Kedi) | done | `packaging/kedilinux/glaze/files/glaze-session.desktop` |
| Tarball pin script | written, not run | `packaging/kedilinux/refresh-archive.sh` |
| Build the `.pisi` on Kedi x86_64 | done (chroot, Rosetta) | see Build environment; built `.pisi` kept in `~/fedeos/iso-archive/kedi/build/` |
| Glaze runs **nested** on the Kedi LXQt live ISO | **done**: compositor, shell, taskbar, desktop icons, Clay theme; 28 apps discovered ([screenshot](../screens/kedi/nested-desktop-2026-11-30.png)) | see "Live ISO test" |
| Shell helpers `glaze-colour-scheme`, `glaze-amoled`, `glaze-snap` packaged | done (the shell calls them; missing on first test) | `actions.py` |
| **Real login**: LightDM → Glaze session on DRM, libseat via elogind | **works** on an installed Kedi (qcow2 VM): elogind session `Type=wayland`, `seat0`, VT 8, `Active=yes`; `glaze-compositor --backend udev`; desktop, taskbar, Start, qterminal as a client ([screenshot](../screens/kedi/lightdm-session-2026-12-01.png)) | see "Installed-system test" |
| Bug: shell killed by the compositor (layer unmap) | **fixed**: vendored Smithay 0.7.0 with upstream `ed563d936` backport; Start search → Enter no longer kills the shell, 0 protocol errors | `vendor/smithay/` |
| Shell restart after a crash | **fixed**: `respawn_on_failure`; `kill -KILL` → `restarting 'glaze-shell' (1/3)`, taskbar back ([screenshot](../screens/kedi/shell-restarted-2026-12-01.png)) | `crates/glaze-session/src/lib.rs` |
| No session D-Bus on OpenRC | **fixed**: session entry runs `glaze-start` (`dbus-run-session` when no bus); 22 names on the bus | `packaging/kedilinux/glaze/files/glaze-start` |
| Polish before the Kedi PR | **todo**: see `KEDILINUX-POLISH.md` | |
| Upstream PR to `kedilinux/kedilinux` | **todo, ask the user first** | |

## Next steps (in order)

1. Install Kedi to a qcow2 disk from the LXQt ISO (Calamares, "Install Kedi
   GNU/Linux" on the desktop) so there is a user with a password the **user**
   sets; the user types passwords, never the agent. Check disk space first.
2. On the installed system: `sudo pisi it glaze-0.1.0-1-p2-x86_64.pisi` (served
   from `~/fedeos/iso-archive/kedi/build/` via `python3 -m http.server 8765`).
3. Log out, choose "Glaze" in LightDM, and confirm the compositor starts on DRM
   through libseat + elogind, the shell draws, `glaze status` works, and the power
   menu offers `loginctl` commands. Save screenshots under `docs/screens/kedi/`.
4. Pin the recipe to a pushed `kilnorg/GlazeDE` ref with `refresh-archive.sh`.
5. Ask the user before opening a PR to `kedilinux/kedilinux`.

## Build environment that works (2026-11-30)

The Mac's container kernel has no iso9660 or squashfs, and `container build`
ran out of disk on a 3.8 GB rootfs. What works is a persistent amd64 Debian
container with Kedi's root filesystem unpacked inside it, used as a chroot:

```sh
# ISOs live in ~/fedeos/iso-archive/kedi/ (sha256 checked against sha256sums-*.txt)
container run -d --name kedi-build --arch amd64 --rosetta --cap-add ALL -c 6 -m 8G \
  -v ~/fedeos/iso-archive/kedi:/k -v ~/fedeos/glaze:/src docker.io/library/debian:trixie sleep infinity
container exec kedi-build sh -c 'apt-get -qq update && apt-get -qq install -y libarchive-tools squashfs-tools
  cd / && bsdtar -xf /k/kedilinux-base-1.0.0-x86_64.iso live/pisi.sfs
  unsquashfs -q -d /kedi /live/pisi.sfs && rm -rf /live
  mount -t proc proc /kedi/proc; mount --rbind /dev /kedi/dev; mount --rbind /sys /kedi/sys
  cp /etc/resolv.conf /kedi/etc/resolv.conf'
# pisi needs the system bus (comar):
container exec kedi-build chroot /kedi sh -c 'mkdir -p /run/dbus; dbus-daemon --system --fork'
container exec kedi-build chroot /kedi sh -c 'pisi ur; pisi it -y -c system.devel; pisi it -y rust gtk4-devel gtk4-layer-shell-devel libseatd-devel libinput-devel libxkbcommon-devel wayland-devel mesa-devel libdrm-devel eudev-devel'
```

After a container or Mac restart, redo the mounts and `dbus-daemon` (the
unpacked rootfs stays in the container's disk). All pkg-config modules resolve:
gtk4 4.24.2, gtk4-layer-shell-0 1.3.0, libseat 0.9.1, gbm 26.3.1, egl 1.5,
libinput 1.31.3, libudev 251, xkbcommon 1.13.2.

To build the recipe without pushing, make a tarball of HEAD
(`git archive --prefix=GlazeDE-test/ -o ~/fedeos/iso-archive/kedi/build/glaze-test.tar.gz HEAD`),
copy the recipe and tarball to `/kedi/root/r/`, set the `<Archive>` to
`file:///root/r/glaze-test.tar.gz` with its sha1 and `WorkDir = "GlazeDE-test"`, then:

```sh
container exec kedi-build chroot /kedi sh -c 'cd /root/r/glaze && pisi build pspec.xml --ignore-sandbox --output-dir /root/r'
```

`--ignore-sandbox` is required here: Pisi's ptrace sandbox kills cargo with
SIGTRAP (return value -5) under Rosetta. Disk: the Mac had only 16 GB free;
check `df -h ~` before large steps.

## Live ISO test (2026-11-30)

- Boot: `qemu-system-x86_64 -machine q35 -accel tcg,thread=multi -cpu max -smp 6 -m 4G
  -cdrom kedilinux-lxqt-1.0.0-x86_64.iso -device virtio-vga,xres=1280,yres=800 -device qemu-xhci
  -device usb-kbd -device usb-tablet -nic user,model=virtio-net-pci -qmp unix:/tmp/kedi.sock,server,nowait
  -display none`. TCG: about 3 minutes to the LXQt desktop.
- **The live user `kedi` cannot sudo.** The ISO config sets `live_password = ""`, but sudo
  rejects the empty password. Do not guess passwords. Instead unpack packages
  user-locally: `bsdtar -xf X.pisi install.tar.xz && tar -xf install.tar.xz` in `~/glaze`.
  The live ISO lacks `gtk4-layer-shell` and `libseatd`; unpack those `.pisi` too
  (copies are in the chroot's `/var/cache/pisi/packages/`).
- The live keyboard layout is Turkish; run `setxkbmap us` before typing via QMP `sendkey`.
- Run nested: `WINIT_X11_SCALE_FACTOR=1 PATH=~/glaze/usr/bin:$PATH XDG_DATA_DIRS=~/glaze/usr/share:/usr/share
  LD_LIBRARY_PATH=~/glaze/usr/lib glaze-session run --backend glaze --nested`. Without
  `WINIT_X11_SCALE_FACTOR=1` winit scales the nested output to 1387x867, and the
  taskbar ends up below the screen.
- Expected noise: `XWayland not started` (no xwayland package), Mesa `ZINK: failed to
  choose pdev` (no GPU), one `EGL BAD_SURFACE`; about 3 fps under TCG.
- To pull logs from the VM without screenshots, run a PUT receiver on the Mac
  (`/tmp/putsrv.py`, port 8766, writes to `~/fedeos/iso-archive/kedi/logs/`) and
  `curl -sT file http://10.0.2.2:8766/name` in the VM.

## Installed-system test (2026-12-01)

- Disk: `~/fedeos/iso-archive/kedi/kedi-disk.qcow2` (24 GB virtual, ~9 GB used), installed with
  Calamares from the LXQt ISO. The user `ari` and its password were set by the user;
  never write the password into files.
- Boot: same QEMU line as the live test, with `-drive file=kedi-disk.qcow2,if=virtio,format=qcow2`
  and no `-cdrom`. LightDM blanks the screen; press a key before screenshots.
- Install: `sudo pisi it -y glaze-0.1.0-1-p2-x86_64.pisi` worked (rc 0). LightDM's session menu
  (top-right icon in the greeter) lists "Glaze".
- Session log: `~/.xsession-errors` (LightDM writes stdout/stderr of the whole session there).
- Evidence script pattern: put a script in `~/fedeos/iso-archive/kedi/build/` and run
  `curl -s 10.0.2.2:8765/e.sh | sh` in the VM; it uploads results to the PUT receiver.
- Typing into a freshly opened client needs a click on it first; Super toggles Start,
  so text typed after Super goes to Start search (Enter then launches Firefox with it).
- `glaze status` reports `backend : none` in the real session (expected `glaze-compositor`); check.
- There is no `glaze power` subcommand; the loginctl power path is unit-tested only so far.

## Open bugs (fixed 2026-12-01, kept for history)

1. **glaze-shell killed for a protocol error** on Kedi:
   `WARN client killed for a protocol error ... zwlr_layer_surface_v1@134: width 0 requested without
   setting left and right anchors`, right after the Start pane closed (log at 06:05:48, the
   main shell is client 0). `toast.rs` and `wincontrols.rs` already guard against this, so
   another layer surface (or a re-map of one of those) sends width 0. Suspect: Kedi has
   gtk4-layer-shell **1.3.0**, Debian trixie 1.1.x. Reproduce: log in to Glaze, press Super,
   type text, Enter. Full log: `~/fedeos/iso-archive/kedi/logs/xse.txt`.
2. **Shell not restarted**: `glaze-session` declares `glaze-shell` with `.no_respawn()`
   (`crates/glaze-session/src/lib.rs`), so after bug 1 the desktop is left without a
   taskbar. Consider respawn with the existing `max_restarts` cap.

## Risks to check early

- **libseat backend:** Kedi ships `libseatd` without the `seatd` daemon, so
  libseat must reach elogind. If libseatd was built without the logind backend,
  the compositor fails with `libseat: no seat session`. Workaround: package and
  run `seatd` as an OpenRC service (`seatd-openrc`).
- **LightDM and Wayland sessions:** LightDM lists `wayland-sessions`, but check
  that `XDG_SESSION_ID`, `XDG_RUNTIME_DIR` and a VT are set for the session.
- **Xwayland:** the compositor has the `xwayland` feature on; find which Kedi
  package ships `/usr/bin/Xwayland` (probably `xorg-server`).
- **Portals without systemd:** `xdg-desktop-portal` is started by D-Bus
  activation only. Check the file chooser works.

## Project rules that apply here

- GitHub org is **`kilnorg`** only. Never push to, create under, or link
  `achillesorg`.
- Commit author: `Mandrusia <143601569+Mandrusian@users.noreply.github.com>`.
  No AI/Co-Authored-By trailers in commits.
- Never force-push. Own PRs on kilnorg repos may be opened and merged without
  asking.
- `AGENTS.md` says "never commit or push"; the user has since overridden that
  for this work by asking for pushes and merges. Commit only the files you
  changed: the working tree holds the user's own staged, uncommitted work.
- Never enter passwords; the user does sudo steps on the Mac. Inside a
  throwaway container or VM you created, root is fine.
- Keep the user's name and email out of external services.

## Log

- 2026-11-30 — Claude (Opus): researched Kedi, mapped deps, added the elogind
  power path and the no-systemd activation path (glaze-power 36 tests, glaze-session
  23 tests, clippy clean on macOS), wrote the PISI recipe and this file.
  Nothing built or run on Kedi yet.
- 2026-11-30 — Claude (Opus): built and installed the `.pisi` in a Kedi x86_64
  chroot (Apple container + Rosetta). Fixed the stale `apps/glaze-shell/Cargo.lock`,
  dropped `foot` from runtime deps. Next: graphical login test in the LXQt ISO.
- 2026-11-30 — Claude (Opus): Glaze runs nested on the Kedi LXQt live ISO (screenshot in
  `docs/screens/kedi/`). Packaged the shell helper scripts. Next: real LightDM login
  on an installed Kedi (DRM + libseat via elogind), then ask the user about an upstream PR.
- 2026-12-01 — Claude (Opus): installed Kedi in a VM, installed the `.pisi`, logged in to
  "Glaze" from LightDM: real DRM session through elogind works. Found the shell
  protocol-error kill and the missing shell respawn (see Open bugs). Next: fix bug 1.
- 2026-12-01 — Claude (Opus): fixed the shell kill (Smithay backport), added shell
  restart on failure and the `glaze-start` session-bus launcher; all verified in the
  installed Kedi VM. Wrote `KEDILINUX-POLISH.md` (task list for the next agent).

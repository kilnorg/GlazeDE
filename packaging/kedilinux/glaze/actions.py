#!/usr/bin/python
# -*- coding: utf-8 -*-
#
# Licensed under the GNU General Public License, version 2.
# See the file https://www.gnu.org/licenses/old-licenses/gpl-2.0.txt

import glob
import os

from pisi.actionsapi import get
from pisi.actionsapi import pisitools
from pisi.actionsapi import shelltools

CORE_BINS = ("glaze-session", "glaze-service", "glaze-compositor", "glaze")
APPS = ("glaze-shell", "glaze-settings")

# Top directory of the GitHub tarball; refresh-archive.sh keeps it in sync.
WorkDir = "GlazeDE-@REF@"


def build():
    # Portable workspace: session, service, compositor and the glaze CLI.
    shelltools.system("cargo build --release --locked --workspace")
    # The GTK4 apps are separate workspaces (system GTK4 + gtk4-layer-shell).
    for app in APPS:
        shelltools.cd("apps/%s" % app)
        shelltools.system("cargo build --release --locked")
        shelltools.cd("../..")


def install():
    for b in CORE_BINS:
        pisitools.dobin("target/release/%s" % b)
    for app in APPS:
        pisitools.dobin("apps/%s/target/release/%s" % (app, app))
    # Shell helpers (colour scheme, AMOLED, window snapping); the shell calls them by name.
    for helper in ("glaze-colour-scheme", "glaze-amoled", "glaze-snap"):
        pisitools.dobin("packaging/kilnlinux/bin/%s" % helper)
    # Session launcher: starts a session D-Bus when the system has none (OpenRC).
    pisitools.dobin("packaging/kedilinux/glaze/files/glaze-start")

    # Session entry: added to wayland-sessions, never replaces the default session.
    pisitools.insinto("/usr/share/wayland-sessions", "packaging/kedilinux/glaze/files/glaze-session.desktop", "glaze.desktop")
    pisitools.insinto("/usr/share/applications", "packaging/kedilinux/glaze/files/glaze-settings.desktop", "org.glaze.Settings.desktop")

    pisitools.insinto("/usr/share/glaze", "themes")
    # Icons and textures stay under assets/; wallpapers go where Glaze looks
    # for them (glaze_common::wallpaper::search_dirs): /usr/share/glaze/wallpapers.
    pisitools.insinto("/usr/share/glaze/assets", "assets/icons")
    pisitools.insinto("/usr/share/glaze/assets", "assets/textures")
    pisitools.insinto("/usr/share/glaze", "assets/wallpapers")
    # Design-time files, not wallpapers.
    pisitools.removeDir("/usr/share/glaze/wallpapers/tools")
    pisitools.remove("/usr/share/glaze/wallpapers/contact-sheet*.png")
    # Kedi logo lockups (binary archives land next to WorkDir): Glaze looks in
    # /usr/share/glaze/branding/<os-release ID>/ for lockup-light/-dark.
    pisitools.insinto("/usr/share/glaze/branding/kedi", "../kedi-logo-black.png", "lockup-light.png")
    pisitools.insinto("/usr/share/glaze/branding/kedi", "../kedi-logo-white.png", "lockup-dark.png")

    for page in glob.glob("docs/man/*.1"):
        pisitools.doman(page)
    for c in glob.glob("packaging/completions/*.bash"):
        pisitools.insinto("/usr/share/bash-completion/completions", c, os.path.basename(c)[:-5])
    for c in glob.glob("packaging/completions/*.zsh"):
        pisitools.insinto("/usr/share/zsh/site-functions", c, "_" + os.path.basename(c)[:-4])

    pisitools.dodoc("README.md", "packaging/kedilinux/README.md")

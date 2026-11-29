# Kiln on Apple Silicon (Asahi)

`kiln-asahi.sh` has two modes:

- **macOS (new to Asahi, or adding a third OS):** `curl -L https://kiln.mandrusia.tech/asahi | sh`.
  Runs the official Asahi installer with Kiln in its OS list. It resizes macOS,
  creates the boot stub and sets up m1n1 and U-Boot. Run it again later on a
  machine that already has Asahi Linux to get macOS + Asahi + Kiln.
- **Linux (existing Asahi, tri-boot):** `sudo sh kiln-asahi.sh linux` shows a dry run;
  add `--apply` to create a Kiln root partition in free space, copy Kiln's kernel
  to the existing ESP and add a GRUB entry. Needs 20 GB of unpartitioned space.

Release assets it expects next to the ISO: `kiln-asahi-<version>.zip` (esp/ + root.img),
`kiln-asahi-root.squashfs`, `asahi-installer_data.json` (from `installer_data.json.in`).

Status: untested on hardware. The Asahi image build (Debian rootfs with the Asahi kernel,
m1n1, U-Boot and Mesa) is not written yet; this script and data file define the contract.

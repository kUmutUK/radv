# RADV PFP_SYNC_ME Restore for Mesa 26.3.1

Small build/patch workspace for a patched RADV Vulkan driver on RDNA 2
(AMD Radeon RX 6700 XT / NAVI22).

## Contents

- `apply-pfp.py` — idempotent local patcher for
  `mesa-26.3.1/src/amd/vulkan/radv_cs.c` (source: `~/radv-pfp`). It restores
  `AC_BARRIER_PFP_SYNC_ME` in `radv_cs_emit_cache_flush()` for graphics-IP
  cache-flush barriers (`SYNC_AND_INV_CB`, `SYNC_AND_INV_DB`, `VS`, `PS`, `CS`).
- `flake.nix` / `flake.lock` — Nix development shell used for the local RADV
  build (Meson, Ninja, libdrm, Wayland, Vulkan headers/tools, build tools);
  `flake.lock` pins nixpkgs rev `c555305170f8bdcc9d420912c04cdf3d6d61d08c`.
- `scripts/apply-radv-pfp.py` — standalone NixOS build helper (source:
  `nixos-hyprland-vfio` `nixos/scripts/apply-radv-pfp.py`, identical copy).
  Refuses missing, ambiguous, or already-patched target sources.
- `mesa-radv-pfp.nix` — NixOS Mesa override module (source:
  `nixos-hyprland-vfio` `nixos/mesa-radv-pfp.nix`, identical copy). Pins
  Mesa 26.3.1 tarball URL and Nix SRI hash
  `sha256-Tk5Djqx7hAqTg5iMu3wI2tgEHaVEuTGfwm0xn6c0iWE=` and applies the
  helper in `postPatch` to both 64-bit and 32-bit Mesa.
- `patches/0001-radv-restore-pfp-sync-me.patch` — the same change as a
  unified diff against pristine Mesa 26.3.1.
- `.gitignore` — excludes the local Mesa tree/tarball, build/install output,
  logs, and Python bytecode.

## Base source and patch provenance

The patch targets Mesa **26.3.1**:

- upstream release archive:
  <https://archive.mesa3d.org/mesa-26.3.1.tar.xz>
- verified tarball SHA-256:
  `4e4e438eac7b840a9383988cbb7c08dad8041da544b9319fc26d319fa7348961`
- expected extracted source directory: `mesa-26.3.1/`
- target file: `src/amd/vulkan/radv_cs.c`
- target function: `radv_cs_emit_cache_flush()`

`patches/0001-radv-restore-pfp-sync-me.patch` was generated as the unified
diff between `src/amd/vulkan/radv_cs.c` extracted from the pristine Mesa
26.3.1 release tarball above and the locally patched file. The full Mesa
source tree, tarball, build directory, installed binaries, and raw test logs
are intentionally not committed here.

## Applying

From the workspace root with `mesa-26.3.1/` extracted:

```sh
python3 apply-pfp.py
# or, from the extracted Mesa source tree root:
python3 /path/to/scripts/apply-radv-pfp.py
```

The script refuses to run unless it finds exactly one
`radv_cs_emit_cache_flush()` definition and exits with an error if the patch
is already present. Verified patched file SHA-256:
`3d6098d4e353013ef9f97bbc92635ed79e135439ddf72a40c8f5622e23f6e589`.

The unified diff can alternatively be applied from the extracted Mesa source
tree root with `git apply` (or `patch -p1` from a suitable directory).

## Evidence and verification status

- **Historical local build record (not re-run during pre-publication cleanup):**
  the existing local `build.log` records 809/809 Ninja steps and linking of
  `libvulkan_radeon.so` with the patched `radv_cs.c`. No Mesa rebuild is
  claimed as part of this publication cleanup.
- **Historical runtime record (not re-run during pre-publication cleanup):**
  local `vulkaninfo` output recorded Mesa 26.3.1 RADV on an AMD Radeon
  RX 6700 XT (NAVI22, `deviceID 0x73df`, API 1.4.363).
- **Patch-helper regression test (run in pre-publication cleanup):** from a
  pristine Mesa 26.3.1 extraction, `python3 apply-pfp.py` applied the patch
  and produced the expected patched `radv_cs.c` SHA-256 above; a second run
  exited non-zero with `Patch already exists.` without changing the file; and
  `patches/0001-radv-restore-pfp-sync-me.patch` applied cleanly with
  `git apply --check`/`git apply` and produced the same SHA-256.
- **Nix flake evaluation (run in pre-publication cleanup):** `nix flake show`
  and `nix eval .#devShells.x86_64-linux.default.drvPath` succeeded against the
  locked `flake.lock` nixpkgs input. The development shell was not built and
  Mesa was not rebuilt.

## Nix / NixOS usage

The module is a function taking `{ pkgs }` and returning `{ mesa64; mesa32; }`:

```nix
let mesaRadvPfp = import ./mesa-radv-pfp.nix { inherit pkgs; }; in
{
  hardware.graphics = {
    enable = true;
    enable32Bit = true;
    package = mesaRadvPfp.mesa64;
    package32 = mesaRadvPfp.mesa32;
  };
}
```

The helper script is resolved as `./scripts/apply-radv-pfp.py`, falling back
to `../scripts/apply-radv-pfp.py` when deployed in the NixOS repository
layout. Keep `mesa-radv-pfp.nix` and `scripts/apply-radv-pfp.py` together.

For an isolated build with the local flake, enter `nix develop`; the shell
provides Meson, Ninja, libdrm, Wayland, Vulkan headers/tools and Python
mako/yaml.

## Local build outline

With a Nix environment and the Mesa 26.3.1 source tree in place, configure a
Meson build for RADV (as used for the historical local log), build the
`src/amd/vulkan/libvulkan_radeon.so` target, and point Vulkan at the resulting
ICD JSON (`install/share/vulkan/icd.d/radeon_icd.x86_64.json`). Adjust paths
and Meson options for your system; build artifacts are not tracked here.

## License and upstream attribution

The patched file `radv_cs.c` is part of Mesa/RADV and carries
`SPDX-License-Identifier: MIT` with copyright notices for Red Hat (2016),
Bas Nieuwenhuizen (2016), and Advanced Micro Devices, Inc. (2015, via
`si_state.c`). Upstream Mesa is developed at
<https://gitlab.freedesktop.org/mesa/mesa> and released at
<https://archive.mesa3d.org/>. This repository's patch and helper are
provided under the same MIT License as the upstream file.

```
MIT License

Copyright (c) 2015 Advanced Micro Devices, Inc.
Copyright (c) 2016 Red Hat, Inc.
Copyright (c) 2016 Bas Nieuwenhuizen
and other Mesa/RADV contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

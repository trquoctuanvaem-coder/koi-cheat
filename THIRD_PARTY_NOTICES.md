# Third-party notices

## hotd0g

- Upstream: https://github.com/lostfnm/hotd0g
- Files vendored verbatim:
  - `ios/KoiCheat/ThirdParty/hotd0g/Hotd0gShim.h`
  - `ios/KoiCheat/ThirdParty/hotd0g/Hotd0gShim.m`
  - `ios/KoiCheat/ThirdParty/hotd0g/LICENSE`
- Commit: `74196395492f8c1132587869b60984aa7f8ab978`
- License: GNU General Public License v3.0 (see `ios/KoiCheat/ThirdParty/hotd0g/LICENSE`).
- Copyright (C) 2026 Simon Münch (lostfnm).

Because `Hotd0gShim.m` is GPL-3.0, distribution of binaries that link it
(including `KoiCheat.app` / any IPA built from this repository) must comply
with GPL-3.0 (source availability and license notices for the combined work).

No other third-party code is bundled. The Python tools under `tools/` and the
Swift code under `ios/KoiCheat/Sources/` are original to this project.

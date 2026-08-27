# Windows Build (experimental)

Windows support is new and **not yet manually verified on a real Windows machine** — it has only been exercised through the `.github/workflows/windows-build.yml` CI workflow (`windows-latest` runner), which builds `whisper-cli.exe`, downloads static `ffmpeg.exe`/`ffprobe.exe`, and packages the app with PyInstaller. Trigger it from the Actions tab (`Windows build` → `Run workflow`) and download the `Transcriber-LP-windows` artifact.

If you hit a problem running that artifact, please open an issue with the exact error — this path hasn't had real-world testing yet.

## Building locally on Windows

There is no build script yet (unlike `scripts/build_macos.sh`). Until one exists, mirror what the CI workflow does:

1. Compile `whisper.cpp` (tag pinned in `.github/workflows/windows-build.yml` as `WHISPER_CPP_TAG`, kept in sync with `app/core/engine_manager.py`'s `BUNDLED_ENGINE_VERSION`):
   ```powershell
   git clone --depth 1 --branch v1.7.5 https://github.com/ggml-org/whisper.cpp.git whisper-src
   cmake -S whisper-src -B whisper-src/build -DCMAKE_BUILD_TYPE=Release
   cmake --build whisper-src/build --config Release -j
   ```
2. Get a static Windows `ffmpeg.exe` + `ffprobe.exe` build (e.g. from the BtbN/FFmpeg-Builds GitHub releases).
3. Put `whisper-cli.exe`, every `*.dll` produced alongside it, `ffmpeg.exe`, and `ffprobe.exe` into `third_party/windows/`.
4. `pip install -r requirements.txt`
5. `python -m PyInstaller --noconfirm --clean Transcriber-LP-windows.spec`

The output is `dist/Transcriber-LP/Transcriber-LP.exe` plus its supporting files in the same folder (there is no single-file `.app`-style bundle on Windows — ship the whole `dist/Transcriber-LP/` folder).

## Known limitations of this first Windows pass

- **No autonomous engine updates on Windows yet.** `app/core/engine_manager.py`'s GitHub-release-based `whisper-cli` auto-update only has macOS assets published (`.github/workflows/engine-release.yml` is macOS-only). On Windows the app always runs the bundled engine; `Settings > Check for Whisper engine updates...` will simply never find anything newer. Extending the engine-release pipeline to publish a Windows asset (and giving the release manifest an OS dimension, not just an architecture one — see `select_release_asset` in `engine_manager.py`) is future work.
- **The `.ico` app icon is single-resolution** (256x256, rendered by `scripts/render_windows_icon.py` from `app/assets/transcriber_icon.svg`). It will look fine at most sizes but wasn't produced with the full multi-resolution ICO toolchain Windows prefers.
- **The ffmpeg download URL points at BtbN's "latest" build tag**, which moves over time; if a build starts failing, that's the first thing to check.

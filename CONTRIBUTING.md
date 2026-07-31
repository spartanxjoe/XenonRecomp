# Contributing to XenonRecomp

## What this project is

**XenonRecomp** turns Xbox 360 executables (XEX) into C++ that implements PowerPC guest code on the host CPU.

It is **not**:

- A full Xbox 360 emulator
- A one-click “game → playable PC port” tool
- A graphics / audio / kernel stack (see [UnleashedRecomp](https://github.com/hedge-dev/UnleashedRecomp) and [XenosRecomp](https://github.com/hedge-dev/XenosRecomp) for a real end-to-end example)

Making a game *run* means you own the runtime: memory map, kernel HLE, GPU path, I/O, threading, audio, patches, mid-asm hooks.

## Issue triage

| Kind of report | Prefer |
|----------------|--------|
| Tool crash, bad recomp output, missing instruction, Analyse bug | Issue here with XEX-independent repro if possible |
| “How do I recompile game X?” / “please port X” | Support channels / your own project; not a tool bug |
| Build problems | OS, Clang version, CMake log |

Please do not open issues requesting a full port of a commercial title unless you are reporting a **concrete tool defect** with logs.

## High-value contribution areas

1. **Jump-table / function analysis** (XenonAnalyse) — biggest multi-game unlock  
2. **Instruction coverage** with XenonTests cases  
3. **Config ergonomics** (auto-detect, diagnostics)  
4. **CI and docs**  
5. **Upstreaming fixes** proven in game forks (e.g. Marathon-style XEX fixes)

## Development setup

- CMake 3.20+
- **Clang 18+** (required; MSVC alone is not recommended)
- Recursive clone: `git clone --recursive https://github.com/hedge-dev/XenonRecomp.git`

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++
cmake --build build
```

Windows: use the clang-cl toolset or Ninja + clang-cl.

## Config tips

- Omit `restgprlr_14_address` / `save*` fields to let **auto-detect** fill them from known CRT byte patterns (`auto_detect_save_restore = true`, default).
- Always override in TOML if auto-detect prints multiple matches.
- `out_directory_path` is created automatically if missing.
- After a run, check `recomp_report.json` next to your TOML for counts of unrecognized instructions and switch errors.

## Pull requests

- Keep PRs focused (one concern per PR).
- Prefer synthetic / Xenia-test coverage over attaching proprietary XEX.
- Do not reformat unrelated code.
- Document new TOML keys in the README.

## Code of collaboration

Generated guest C++ is not hand-edited in downstream projects for permanent fixes: prefer mid-asm hooks, weak `PPC_FUNC` overrides, or recompiler changes so a re-run does not wipe work.

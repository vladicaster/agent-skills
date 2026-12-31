# Hardware profiling and Unreal Editor

## Inspect the native host first

Run `py -3 scripts/profile_pc.py --project-dir "C:\path\to\project"` from the skill directory with native Windows Python (or Unreal's bundled Python if available); use `python` instead of `py -3` when appropriate. The hardware probe writes JSON to stdout; add `--save` to refresh the required private environment profile described in [environment-profile.md](environment-profile.md). It does not install or update system software. The DXDiag probe uses a temporary XML report and removes it. Run in a native PowerShell/CMD session, not WSL. The script reports unsupported hosts rather than borrowing their specs. If not connected, ask the user for Task Manager > Performance > CPU, Memory and GPU screenshots, plus Device Manager > Display adapters > Properties > Driver or the Display tab(s) of dxdiag. Validate adapter memory from Task Manager/dxdiag; CIM AdapterRAM is a legacy 32-bit field and unreliable for modern large GPUs. GPU driver metadata may differ among adapters; do not mislabel shared memory as dedicated VRAM. DXDiag feature levels may be unavailable; mark unknown and use the Editor log's actual RHI.

Check native host with `Get-CimInstance Win32_OperatingSystem`, `Win32_Processor`, `Win32_VideoController`, `Win32_ComputerSystem`. Free disk in intended project and build-output volumes (also system drive for caches). For Visual Studio use the installed vswhere utility to check C++ toolchain and SDK; inspect `Build.version` under Engine/Build for the installed engine and read the .uproject engine association (only read relevant project). Do not assume a launcher listing is a usable toolchain. Run `RunUAT.bat Turnkey -command=VerifySdk -platform=Wasm` when the verified engine supports that platform; preserve other SDKs. Inspect actual Unreal log for chosen GPU/RHI and scene perf.

## Interpret the profile

Epic's UE5.9 recommended desktop hardware (verify current version): Windows 11, quad-core 2.5 GHz or faster, 32 GB RAM, at least 8 GB VRAM and DX12-capable adapter with current stable drivers. Lower-end hardware is a reason to scope and measure, not a guarantee of failure or success. Before changing drivers or system settings, identify demonstrated failure, exact vendor/version compatibility and ask authorization. Do not force unsupported APIs or disable security features. If DX12 crashes or unsupported, an available verified DX11/SM5 editor path may help for compatible projects, but is not proof of WebGPU compatibility.

Use these *starting guardrails*, then profile and adjust:
- Unknown GPU or <=16 GB host RAM / integrated graphics: compact template and one small map, low editor scalability, disable realtime viewport during heavy import if appropriate, modest build workers, only needed tools running (do not terminate the user's apps), avoid full source-engine builds. Aim 30 FPS or better on development host at low settings. Use conservative textures (512–1024 typical, 2048 selectively), low-poly meshes/LODs and simple lighting. Mobile-forward first.
- Verified stronger discrete GPU and >=32 GB RAM: increase editor preview fidelity where useful, but mobile target budgets remain independent. Don't enable desktop-only effects in the portable renderer merely because PC can handle them.
- Check build headroom after shader compile/cook: memory/commit, swap, temporary disk use and errors. Stop if sustained OOM or low disk threatens the user's machine; reduce scope/concurrency and remeasure. Use project-specific outputs, never delete unrelated files or caches without permission.

On each slice measure editor PIE frame time (stat unit, stat fps, stat gpu when supported), peak RAM/VRAM, representative draw calls, shader/texture cost, hitching and startup. Keep measurements with date, project build and hardware. Distinguish CPU-bound, GPU-bound and memory-bound limits before optimizing. When requested use Unreal Insights or profile tools; avoid introducing unnecessary plugins.

## Playable preview

Create a compatible template through the Editor, not by copying shared template directories. Set default map and GameMode/pawn/controller; add project assets, save packages and compile. PIE (Play toolbar, selected viewport or new Editor window) is the primary review; use mobile preview renderer if the installed version supports it. Run actual interactions and record map, controls, performance and screenshot or log evidence. Native Editor preview is not the same as WebAssembly execution. If manual preview is still needed, give exact .uproject path, map and Play steps. Editor automation via Unreal MCP/Python is version-dependent and only used when available; keep automation plugins in Editor target, not shipping.

Current official references:
- https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/playing-and-simulating-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/mobile-preview-renderer-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes

Recheck version-specific documentation when installing or choosing render features; these references are starting points, not permanent compatibility promises.

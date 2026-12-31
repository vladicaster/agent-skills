# Browser delivery and compatibility gates

## A. Native Unreal Wasm/WebGPU

UE 5.9 documentation as checked December 2026 describes **experimental** web platform support using WebAssembly and WebGPU. Windows is the detailed documented packaging host; release notes mention Windows, Mac and Linux builds. It requires a code-based project; add a minimal C++ class if starting from Blueprints. Desktop-browser tier is mobile deferred, phone tier mobile forward; full desktop deferred is not supported by the documented baseline. Verify the installed version, platform target, plugin dependencies and actual renderer, not just the presence of the UE editor.

Official version anchors:
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes#web-platform-experimental
- https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project-for-webassembly

For the documented UE5.9 build, use the matching installed engine, C++ workload in Visual Studio, Git, exactly Emscripten SDK 6.0.10 (do not auto-install latest), and Chrome or Edge as reference. Verify with Turnkey, `-command=VerifySdk -platform=Wasm`. If another UE/SDK version is installed, consult matching docs before changing anything. Don't assume upgrading fixes the build; explain discrepancies. Use project-scoped or session-local SDK configuration where supported; persistent activation requires user approval. Validate a small C++ template through Editor and Wasm before adding features. Where used, AllToolsets belongs solely in the Editor target (check .uproject TargetAllowList).

Inspect Project Settings > Platforms > Wasm in the actual version. For phones select appropriate texture feature requirements: BC default often isn't suitable; select supported mobile texture formats after checking devices and compatibility report. Set the mobile policy to allow where justified; use forward-only cook to reduce size if feasible. Keep documented thread-limiting defaults unless measured. Use a user-gesture start for sound. Set Game Default Map. Build Development locally for diagnostics, Shipping for shared browser builds. Example documented Windows package command (substitute real paths, verify version/SDK):

```bat
Engine\Build\BatchFiles\RunUAT.bat BuildCookRun -project="C:\path\Game.uproject" -platform=Wasm -clientconfig=Shipping -build -cook -stage -pak -iostore -package -archive -archivedirectory="C:\path\output" -unattended
```

First compile/cook/link may consume substantial RAM and disk. Log errors; reduce build concurrency only with documented settings, retry boundedly, and don't repeatedly trigger an OOM.

Use the generated local play script/serve.py, not file://. Confirm actual game start in browser console (`UE_RUN READY`; inspect `UE_RUN ERROR`), use `?compat=1` capability check, `?debug=1` performance overlay and `?tier=forward` where supported. Keep required session URL parameters. Real phone testing requires HTTPS and trusted certificate; use an authorized staging site or properly secured LAN test without exposing the user's machine publicly. The generated output may be far too large for ordinary mobile browsers/hosting; measure full transfer and peak memory on physical phones, not just compression of one .wasm file.

Host only Shipping Wasm web files, never Wasm-Debug/symbols/private source. Follow engine docs for MIME types, isolation and cache/byte-range behavior: HTTPS; COOP same-origin and COEP require-corp on page and service worker; CORP same-origin on assets; application/wasm for .wasm, correct JavaScript/JSON/binary types; raw byte-range 206 responses; versioned stage and appropriate cache policy; pre-compressed .br served correctly for compatible whole-file requests. Don't assume a static host or iframe supports isolation/large files; check host limits and test actual embedding with crossOriginIsolated, not just a working standalone URL. Use installed check_stage.py and webdoctor.py as applicable. Stage/deploy scripts may generate plans without uploading; publication requires user approval.

## B. Same Unreal game, portable native browser runtime

If direct Wasm fails mobile support or budget, demonstrate the Unreal game first and use it as the reference. Explain the reason before translating. Use Unreal's documented glTF exporter for permitted assets: https://dev.epicgames.com/documentation/en-us/unreal-engine/how-the-gltf-exporter-handles-unreal-engine-content. Blender models can also export GLB directly if licensed. Verify asset redistribution rights (some marketplace assets are limited to Unreal), do not ship private client material, avoid assets with unlicensed embedded media.

Record an export manifest with scene asset IDs/paths, coordinates/units, transforms, camera FOV/offset, lighting approximation, collision proxies, input mapping, checkpoints/triggers, objective state, animations and clip names. Account for Unreal's Z-up centimeters vs glTF Y-up meters via the verified exporter transform; validate against known dimensions. Export supported PBR material inputs, mesh LODs and supported animation; bake relevant effects to portable textures where allowed. No direct export of Blueprint/C++ game logic, Chaos physics, Unreal-only shader nodes, Lumen/Nanite, UMG, editor tools or arbitrary complex rig features. Recreate browser logic explicitly (e.g., Three.js + a measured physics engine such as Rapier if needed), with matching semantic state and data contracts. Prefer WebGL2 if it meets real target requirements; use capability checks and quality tiers, not UA assumptions.

Collect actual Unreal play trace for representative input/action sequence and resulting state/positions, plus screenshots/short footage if possible. Test equivalent browser inputs, outcomes, camera, collisions and state within agreed tolerances. Keep Unreal source and browser source separately versioned, and sync portable assets/data using reproducible export steps. Browser deployment may use an ordinary static site or app backend depending on game, but do not publish without permission.

## C. Pixel Streaming (optional)

https://dev.epicgames.com/documentation/en-us/unreal-engine/pixel-streaming-in-unreal-engine

This runs Unreal on a GPU server and streams interactive video to a compatible browser over WebRTC. It can preserve UE visuals where client-side rendering cannot, but depends on server GPU capacity, encoding, signal/TURN/network and on-screen input; concurrent independent sessions cost resources. Test iOS/Android input and bandwidth/latency before promising fidelity. Do not provision/pay for hosting by default. Clearly identify streamed gameplay vs local web game.

## Required device matrix (all paths)

Record browser build ID, device/OS/browser version, target route (standalone/embedded), selected quality tier and evidence:
- Windows Chrome and Edge; desktop Safari/Firefox when requested.
- Real iPhone/iPad Safari (current user target, add oldest supported version when known), real Android Chrome on representative or lower-tier device. Browser simulation is useful for layout only. Check capabilities, touch gestures (including simultaneous move/look), audio gesture, keyboard/mouse, orientation/resize, safe-area UI, foreground/background/restart, and network reconnect if applicable. Verify a full game loop, not a splash-screen.
- Measure cold/warm loading over representative connection, downloaded bytes, peak memory where exposed, frame-time distribution and stutter over at least a representative multi-minute session; aim for a steady 30 FPS on target phones, 60 FPS on desktop if feasible. Agree numerical budgets before scaling; platform and genre dictate acceptable load time, never call a heavy prototype optimized merely because it opens.
- Use responsive resolution/dynamic DPR, compressed textures supported by actual devices, LODs/instancing and asset streaming, limited lights/shadows/postfx and avoid large uncached initial bundle. On the weaker device reduce quality, not necessary gameplay. Handle unsupported GPU/context loss, poor network, interrupted audio and visible load/error/retry UI. Respect memory ceilings measured on real devices. Do not use a blanket fixed GPU/memory requirement for all browser devices.

Pass only tested devices and paths; label absent hardware/browser tests explicitly. When blocked, deliver verified Editor prototype plus test plan or alternative route, not false claims. Include exact build/run commands, browser URL if authorized and observed, asset attribution and known limitations.

# Persistent private environment and user profile

The profile is a core part of every Unreal game workflow. Keep the reusable skill generic; persist machine-specific observations and individual workflow preferences in a single private local JSON file, not in the skill source, project harness or a public GitHub repository. A profile belongs to the actual development machine and user account, not the cloud execution computer; each PC has its own profile. Do not transfer a profile to a new machine as verified hardware evidence.

## Location and lifecycle

On native Windows the default file is:

`%LOCALAPPDATA%/AgentSkills/unreal-web-game-development/environment-profile.json`

Use an explicitly approved alternative private location outside any Git checkout if necessary. Run the bundled profiler from the actual Windows host using its existing Python:

```powershell
py -3 <skill-directory>/scripts/profile_pc.py --show-profile-path
py -3 <skill-directory>/scripts/profile_pc.py --project-dir . --save
```

Without `--save` the script only reports current hardware to stdout. The skill should normally create/refresh the local profile on its first usable run and use it thereafter as user-specific state; respect read-only requests and filesystem permissions. If the path is blocked, preserve the live observation in the current conversation and ask for an authorized private location rather than writing a dummy or committing the data. A non-Windows/cloud/WSL host must not be saved over a Windows profile. For another authorized development OS, keep an equally private profile with separately verified platform-specific checks; the Windows script cannot supply those facts.

At each new task read the existing profile if any, confirm the actual host and active project, and check current free RAM/disk and relevant live capabilities. On first run, hardware/driver/engine change, missing data, observed incompatibility or stale observations, run the full probe again. A quick probe can use `--skip-dxdiag` when no GPU/driver change is suspected; retain last complete observations with timestamps and never misrepresent them as newly verified. A new full Windows profile is created with schema version 1; refresh replaces the latest hardware observation, retains the last complete observation if a partial probe occurs, and preserves preferences, projects and toolchain sections. On malformed or unexpected schema, stop and reconcile with the user; never overwrite their file. The helper writes atomically and checks for a concurrent change.

## Profile schema and safe individualization

Conceptual starting contents (the script supplies actual measured hardware and timestamps, these empty objects are intentional):

```json
{
  "schema_version": 1,
  "hardware": {},
  "toolchain": {},
  "preferences": {},
  "projects": {}
}
```

- **hardware:** `latest_observation` and, when available, `last_complete_observation` with timestamp and measured CPU, RAM, GPU/VRAM, driver, DX feature levels, OS and workspace disk data. Use last complete only with date and freshness caveat. Free resource values are volatile; remeasure before a heavy build.
- **toolchain:** verified Unreal version/association, installed C++ compiler and SDK, Emscripten version when relevant, Codex/Unreal MCP implementation (if known), local verified endpoint or configured server name and connection/capabilities status. Store observations with source/date and whether reported, verified, partial, or unknown. No credentials in URLs. Check connection/Editor identity before operations regardless of cached state.
- **preferences:** explicit user decisions, e.g. target devices/browsers, minimum acceptable frame rate/load budget, Unreal-first delivery preference, default source-control strategy, whether to use Jira vs GitHub Issues, preview/review expectations. Record only preferences actually stated or approved by the user; mark tentative assumptions as tentative rather than turning them into permanent instructions.
- **projects:** distinguish each authorized project using a stable private project key or path alias, with the confirmed project path/repo, Jira site/project key if selected, integration branch, editor/engine/toolchain association, chosen delivery route, capability/test matrix and latest observation timestamps as appropriate. Store only the minimum relevant data; no secrets or unrelated workplace/client details. A selected tracker/repo in a local profile is not permission for new external actions. Reconfirm identity, ownership/visibility, scope and approval gates when needed.

The helper only updates the measured hardware portion. The skill reads the private profile and maintains the toolchain, preferences, and project records using narrow JSON edits after verifying observations or receiving explicit user decisions; merge and preserve all unrelated fields. Use a temporary sibling file and atomic replace, checking that the original didn't change. Retain dates and sources for observations. Do not guess, auto-infer private preferences from irrelevant details, or overwrite confirmed facts with missing probe results.

Update the profile when the user changes a preference or project assignment, actual toolchain/MCP capabilities change, a build or browser test reveals durable compatibility evidence, or new hardware is confirmed. On review/handoff summarize relevant findings without revealing private paths, machine identifiers or tracker data to a different audience. The repository harness should reference this local-profile mechanism and portable project requirements, not the raw profile contents.

**Do not ever store or commit** credentials, tokens, passwords, license keys, access cookies, SSH material, machine serials, unnecessary personal identifiers or unrelated data. Keep the file outside Git repositories, never upload it or copy it into public PRs, and never infer external-action permission from saved preferences. On Windows keep it under the user's local app data permissions. A private file can contain sensitive project paths and tracker identifiers; do not share its raw contents. Only share a minimal sanitized hardware/compatibility summary as specifically appropriate.

Profile parser/persistence validation: `python scripts/profile_pc.py --self-test` checks sample DXDiag parsing, unsupported-host discrimination, partial-vs-complete observation persistence, preservation of preferences/project/ toolchain sections, invalid file handling and denial of Git-checkout storage. It does not prove a real Windows probe or live Editor/MCP/browser compatibility.

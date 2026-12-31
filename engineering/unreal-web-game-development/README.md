# Unreal Web Game Development

Build a **playable Unreal Engine game first**, then deliver it to desktop and mobile web using a tested, hardware-aware workflow. Rather than producing a whole game in one pass, plan the game collaboratively, create an approved backlog, and implement one independently reviewable slice per draft pull request. Preserve the editable Unreal project, even if the browser ultimately needs a separately implemented runtime.

## When to use it

Use this skill to:

- Plan a small or large Unreal-assisted game, including an initial playable slice.
- Inspect a native Windows development PC and its installed Unreal toolchain before committing to demanding rendering features.
- Discover a running Unreal MCP server, use it to edit the actual project, and prove gameplay in Play In Editor (PIE).
- Work through Jira issues (or GitHub Issues when chosen), Git Flow feature branches, Git LFS assets, and draft PRs.
- Package a browser prototype, validate real iOS and Android browsers, investigate resource constraints, or design a faithful portable web implementation when Unreal's native web target is unsuitable.
- Maintain a living project agent harness as the project evolves.

Do not use this skill as a generic worldbuilding-only or native mobile application workflow; for narrative design alone, consider [Develop Creative Worlds](../../creative/develop-creative-worlds/). It does not install engines or drivers, create accounts, deploy servers, promise compatibility, or turn a large design prompt into a one-shot completed game.

## Four operating modes

| Mode | Typical input | Output and stopping point |
| --- | --- | --- |
| **PLAN** | A game idea or broad project change | Collaborative product brief, proposed small issues, acceptance criteria and dependencies. Wait for explicit approval of the presented backlog and destination before creating tickets; no implementation. |
| **IMPLEMENT** | Selected issue or approved feature | A specific approved plan, feature branch, playable Unreal changes, applicable web tests, a code and PR review, and one linked draft PR. Stop for the user's merge/review. |
| **NEXT** | A merged PR or request for next work | Verify current base and issue dependencies, recommend the next ready issue and proposed plan. No automatic branch, PR or status transition. |
| **DIAGNOSE** | Hardware, build, render, performance or compatibility concern | Verified observations, scoped non-destructive tests, cause/hypothesis and proposed issue/fix. No code or settings changes without approval. |

Invoke using a mode word as ordinary prompt text, not a command-line option. Plain language is also supported. For example in Codex:

```text
$unreal-web-game-development PLAN Collaborate with me on a first-person exploration game. Profile this PC, check the Unreal MCP connection, and propose a small Jira backlog for my approval.
$unreal-web-game-development IMPLEMENT GAME-123. Propose a plan, wait for approval, then build and review the scoped draft PR.
$unreal-web-game-development NEXT The previous PR is merged. Recommend the next ready issue.
$unreal-web-game-development DIAGNOSE Investigate slow frame times on iPhone and propose a fix without making changes.
```

The example Jira key is fictional; use the real issue key. A request to review an existing PR within IMPLEMENT can be read-only: inspect the actual changes and checks, report findings, and wait for separate approval before making edits.

## Workflow

```mermaid
flowchart TD
  A["PLAN: collaborate on game concept and scope"] --> B["Actual PC, Unreal and MCP preflight"]
  B --> C["Propose prioritized backlog and acceptance criteria"]
  C --> D{"Backlog approved?"}
  D -->|Revise| C
  D -->|Approve| E["Create confirmed Jira issues"]
  E --> F["Select one ready issue and propose plan"]
  F --> G{"Issue plan approved?"}
  G -->|Revise| F
  G -->|Approve| H["IMPLEMENT: feature branch and scoped changes"]
  H --> I["Actual Unreal Editor preview; impacted browser checks"]
  I --> J["Code/asset review, harness review, draft PR and PR review"]
  J --> K["Stop for user review/merge"]
  K --> L["NEXT: verify merged base and dependencies"]
  L --> F
  I -.-> M["DIAGNOSE: evidence and proposed follow-up issue"]
  M -.-> C
```

1. **Profile the actual development environment.** Identify CPU, RAM, current free resources, GPU/VRAM, drivers, DirectX levels, engine version, project and installed compiler/SDK. A cloud VM or desktop browser emulation is not proof of local Windows capability. Establish conservative budgets based on measured resource constraints, then recheck performance as the project grows.
2. **Maintain a private environment profile.** The skill creates and refreshes a local JSON profile on the actual development PC, separated from the public repository or project harness. It retains verified hardware observations, toolchain/MCP status, explicitly confirmed preferences and project-specific settings. Use the same profile across sessions, refresh hardware/toolchain facts when stale or changed, and never commit the raw file or credentials. See [environment-profile.md](references/environment-profile.md).
3. **Collaboratively plan the game.** Discuss mechanics, constraints, art direction, minimum playable proof and sensible delivery choices. Present the approved destination and proposed backlog first; only create the specific tickets the user approves.
4. **Prove the delivery path early.** Start with a small template and smoke test. Unreal 5.9 documentation describes an experimental Wasm/WebGPU target; check the actual installed engine and SDK and real device compatibility. Prefer that path when verified. If unsuitable, keep the playable Unreal reference and deliberately recreate the web runtime with portable GLB/glTF assets and explicit gameplay/data contracts, e.g. in Three.js. Pixel Streaming is optional, not the default; it requires an authorized GPU server, WebRTC/network capability and cost decisions.
5. **Implement one approved slice.** Choose a ready ticket only after checking dependencies and base state. Use a scoped feature branch from the confirmed integration branch, maintain Git LFS for Unreal binary assets, use supported local Unreal MCP tools for actual Editor changes, and build/test the requested slice.
6. **Preview and validate.** Run the real Unreal project with PIE when gameplay or visuals change, examine logs and capture evidence where available. Test the chosen browser path on actual desktop browsers and representative physical iOS and Android devices. Track tested, failed, blocked and unverified targets rather than claiming universal support.
7. **Review and deliver.** Review C++/Blueprint/asset and configuration changes, measure affected behavior, fix in-scope defects, reconcile the project harness, push the scoped branch and open a linked draft PR. Inspect the actual PR diff, CI/check results and existing review comments. Report evidence, limitations and next recommended issue; leave approval and merge to the user.
8. **Continue safely.** Verify that prerequisite PRs actually merged and fetch the current integration base before starting dependent changes. No automatic next-ticket execution.

## Private environment profile

By default on Windows, the skill stores the file at:

```text
%LOCALAPPDATA%/AgentSkills/unreal-web-game-development/environment-profile.json
```

From the actual native Windows host with Python available, use:

```powershell
py -3 path/to/skill/scripts/profile_pc.py --show-profile-path
py -3 path/to/skill/scripts/profile_pc.py --project-dir "C:\path\to\game" --save
```

The probe itself is read-only. The explicit save refreshes private local JSON, preserving user-confirmed preferences, per-project records and last complete hardware observations if a partial probe occurs. Do not substitute cloud or WSL data for the host. A profile is not authorization for GitHub/Jira writes, installs or deployment. If a file save is blocked or the user requests read-only behavior, report the limitation rather than write a substitute or commit private details.

## Areas addressed and outputs

- **Hardware and toolchain:** versioned observations, constraints, actual adapter/drive, budgets and unknowns.
- **Project workflow:** collaborative design and ordered backlog, issue approval, Git Flow, Git LFS, one draft PR, code and PR review, reproducible build/test evidence.
- **Unreal Editor:** verified local MCP capability discovery, actual editable project and preview, non-destructive inspection and verified object changes.
- **Desktop/mobile web:** renderer/texture/shader choices, actual build/run checks, transfer size, loading, frame time, input and touch, device-specific limitations; clear alternative route where required.
- **Living harness:** project AGENTS.md, engineering/architecture references and relevant approved updates in each PR, with a no-drift or blocked outcome when applicable.

The result for an IMPLEMENT task is an approved issue's scoped change, a playable Editor preview where applicable, browser and validation evidence, actual issue/branch/commit/draft PR links, harness review, and an honest report of what remains unverified. The skill does not assume that deploying to web, merging, or marking Jira Done is authorized.

## Approval and execution boundaries

A PLAN request for a new backlog does not authorize its creation until the user approves the presented individual tickets and target. An IMPLEMENT request requires approval of the specific issue plan before modifications. NEXT mode is recommendation-only. DIAGNOSE is read-only or uses non-destructive scoped tests. Review-only requests do not modify PRs. Remote account/repository creation, visibility choice, integration configuration, spending, system-level modifications, merging, releases and public deployment require separate explicit authorization. Verify prerequisites and give an exact blocked-state reason if unavailable.

GitHub is not required for ideation or read-only analysis; it **is required for GitHub-backed delivery**, including an accessible existing project checkout/repository with appropriate write, branch and PR permissions. Jira requires separately authorized site/project access if used; GitHub Issues is a user-selected alternative. The user must choose the actual repo and tracker, not merely have a connected account. Verify identity, ownership and visibility, permissions, and actual default/integration branch before writing. For repository-backed workflows see [GitHub and repository readiness](../../docs/github-repository-readiness.md).

## Related skills (optional)

- [Develop Product Requirements](../../product/develop-product-requirements/) for a more substantial approved PRD or issue-decomposition plan.
- [Develop Creative Worlds](../../creative/develop-creative-worlds/) for a reusable world or narrative bible.
- [Manage Coding-Agent Harness](../manage-coding-agent-harness/) for dedicated harness bootstrap or repair; use approved compatible outputs rather than recreating them.
- [GitHub Issue to Draft PR](../github-issue-to-draft-pr/) for the GitHub Issues alternative. Do not create duplicate tickets when using Jira.
- [Bootstrap Multiplayer Game Server](../bootstrap-multiplayer-game-server/) for session-based authoritative multiplayer when the requirements justify it, not a mandatory dependency for ordinary single-player games.

## Included resources

| Resource | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Concise core workflow and four operating modes |
| [references/environment-profile.md](references/environment-profile.md) | Private local profile location, schema, refresh/merge rules and individualization |
| [references/hardware-and-editor.md](references/hardware-and-editor.md) | Native Windows profiling, hardware interpretation and Editor preview |
| [references/unreal-mcp.md](references/unreal-mcp.md) | Live local MCP discovery, safe Editor calls and fallback |
| [references/web-delivery.md](references/web-delivery.md) | Experimental Wasm, portable browser runtime, Pixel Streaming and physical-device validation |
| [references/incremental-delivery.md](references/incremental-delivery.md) | Collaborative Jira planning, approved iterative delivery and resume rules |
| [references/git-flow.md](references/git-flow.md) | Branch strategy, LFS, mandatory code/PR review and safeguards |
| [references/agent-harness.md](references/agent-harness.md) | Project-local harness upkeep |
| [scripts/profile_pc.py](scripts/profile_pc.py) | Native Windows read-only hardware probe, optional private JSON persistence and deterministic self-tests |
| [agents/openai.yaml](agents/openai.yaml) | Host-facing invocation and presentation metadata |

## Validation

From the repository root:

```bash
python scripts/validate_repository.py
python engineering/unreal-web-game-development/scripts/profile_pc.py --self-test
```

The helper's self-tests validate DXDiag parsing against synthetic fixtures, host discrimination, local profile initialization and refresh, preservation of preferences and project records, handling of invalid data and denial of saving inside a Git checkout. Repository validation checks skill structure and basic Python/Markdown correctness. Neither check proves Unreal Engine can run a given game, that a particular MCP server is connected, or that physical phones pass a web build. Those checks require the real authorized development computer and target devices.

## Installation

Keep the complete skill directory together, including references, assets and scripts.

### ChatGPT Work

For the current task reference the entire skill directory:

```text
Use the unreal-web-game-development skill from:
https://github.com/vladicaster/agent-skills/tree/main/engineering/unreal-web-game-development
```

Install via a supported Skills or plugin workflow for repeated use, then invoke `@unreal-web-game-development`. Use local Codex or another authorized local agent for actual Unreal Editor and MCP access; a cloud environment cannot assume it can reach a Windows localhost server.

### Codex

- Personal: `~/.agents/skills/unreal-web-game-development/`
- Project: `.agents/skills/unreal-web-game-development/`
- Invocation: `$unreal-web-game-development PLAN …` (or another mode).

Copy the entire directory or use a deliberate link to a source checkout. On Windows, use the corresponding native user-home path. Open the intended Unreal project and run Codex in its local project directory. Discover the existing MCP configuration; authorization, server availability and enabled tools must be verified separately.

### Claude Code

- Personal: `~/.claude/skills/unreal-web-game-development/`
- Project: `.claude/skills/unreal-web-game-development/`
- Invocation: `/unreal-web-game-development` followed by a mode and request in a supported skills client.

No skill installation grants GitHub, Jira, MCP or local machine access. The local Windows profiler requires Python and native host access. The Unreal build path requires a compatible engine, appropriate toolchain, device testing and authorized project resources. Optional companion skills are not mandatory.

## Limitations

Unreal's native web capabilities, SDK versions, mobile renderer features and supported browser hardware change. Recheck the official version-specific documentation and device compatibility reports. The 16 GB example is a low-resource starting heuristic, not a requirement or compatibility guarantee. A successful desktop Editor preview is not proof of mobile-browser compatibility. MCP capabilities vary by server implementation and installed version; discover the actual tools before using them. GitHub and Jira linkage depends on the user's configured integration and permissions. No automatic deployment or autonomous project-wide unattended coding is included.

## Updating this skill

Installed copies are snapshots, not automatically synchronized with `main`.

- **ChatGPT Work:** request an update from the complete [skill directory](https://github.com/vladicaster/agent-skills/tree/main/engineering/unreal-web-game-development), review workflow changes, and replace the full installed copy.
- **Codex or Claude Code, linked installation:** deliberately pull the source checkout; review changes before running them.
- **Copied installation:** compare the updated source with existing customizations and copy the complete directory again.
- **Pinned installation:** use a tag or known revision and upgrade deliberately.

The private environment profile stays outside the skill installation and outside GitHub; replacing skill files does not erase it. Back up privately if needed, review schema/version changes on upgrades, and re-profile when moving to another computer. See the repository's [versioning policy](../../README.md#versioning-and-updates).

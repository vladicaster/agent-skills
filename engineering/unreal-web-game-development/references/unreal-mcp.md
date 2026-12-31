# Discover and use the installed Unreal MCP server

When Unreal MCP is installed on the development PC, reuse it rather than installing a new server or assuming its version or implementation. Discover whether it is the Epic built-in plugin or a third-party bridge, and the actual project, instance, available transport and capabilities. Do not install or change the server, global client configuration, firewall, ports, trusted origins or plugins without authorization.

## Read-only connection preflight

1. Work on the native Windows computer running the intended Unreal Editor. Check active project, engine version, authorized checkout, uncommitted work and Git branch. A local server's loopback endpoint is not reachable from a separate cloud VM; do not forward the Editor's unauthenticated endpoint or expose it to the internet.
2. Inspect Codex's already exposed MCP tools and configured servers (via the client's MCP UI, or `codex mcp list` when using the CLI; consider user-level and project settings without disclosing unrelated config/secrets). If another client already has a functioning connection, that does not by itself establish Codex's connection. For an Epic UE5.9 configuration, the server plugin is Unreal MCP / ModelContextProtocol; the documented default is `http://127.0.0.1:8000/mcp` on native host, but read actual settings/log and respect a different port and path. A third-party implementation may use stdio or another transport and tool schema; follow its installed instructions.
3. Verify a genuine, non-mutating MCP read, such as listing toolsets, inspecting currently selected actors or current map. For Epic MCP, when the client surfaces initialization metadata, verify `_meta["com.epicgames.unrealengine/instance"]` project name/folder, engine version and instance ID. Otherwise confirm via the actual read-only project/level/tool data and Editor log. If inadvertently connected to another project, stop before modifications and select the intended instance. Re-check identity on reconnect or restart. Record MCP status as connected/verified, configured-unreachable, not-configured, or available-but-required-capability-missing.
4. Epic's tool search mode commonly first exposes discovery tools `list_toolsets`, `describe_toolsets` (request schemas where needed), `describe_tools` and `call_tool`. Discover relevant toolsets for this run and use their exact advertised schemas. Do not assume specific tool names, that all toolsets are enabled, or that third-party tools share these names. Do not confuse the Unreal Assistant UI or installation with a verified running endpoint.

## Editor operations after issue/branch approval

Prefer actual MCP calls for available operations involving maps, actors/components, asset imports, Blueprint graph editing, material/lighting, cameras, level design, UI, test runs and performance. Use normal file/editor tools for C++ sources and configs when more suitable. For actions with side effects, confirm current object/level and expected input, use scoped transactions or recoverable project changes, make targeted edits, inspect actual results and logs, and save only the intended packages. Work on the correct Git Flow branch; if another project/branch is active or unsaved Editor work would be overwritten, resolve that first. Do not replace existing assets or discard unsaved changes by default.

Epic tool calls execute sequentially on the game thread. Wait for completion before another mutation; break heavy calls into small batches on memory-constrained PCs. On timeout, inspect actual state before retrying to avoid duplicate actors or asset imports. Reconnect after a restart; do not automatically restart/discard the user's work. If available, use actual Play In Editor controls, input/automation, viewport screenshot and profiling tools for the preview gate. If only inspection/scene tools exist, use supported Editor entry points or ask the user for the manual play action; report which checks really ran. Never substitute rendered mockups or a browser screenshot for actual Unreal PIE.

## If the connection is absent

Read relevant Output Log and check whether Unreal Editor is open on correct project. For Epic UE5.9, documented settings are Edit > Editor Preferences > Agentic Workflows > Model Context Protocol; check auto-start and actual endpoint, plugin/toolset availability and launch order (Editor first). With permission, use `ModelContextProtocol.StartServer` for a local stopped server or `ModelContextProtocol.RefreshTools` then reconnect if tool catalog stale. If installed only in another client, show the precise minimal Codex configuration required. Epic documents choosing Codex in Generate Client Config or using `ModelContextProtocol.GenerateClientConfig Codex`; when a project .codex/config.toml already exists, the generator does not overwrite it, so merge only the necessary server entry after reviewing permission and preserving unrelated config. Standard Codex streamable HTTP example for verified Epic defaults:

```toml
[mcp_servers.unreal-mcp]
url = "http://127.0.0.1:8000/mcp"
```

Use actual address; only apply changes for the intended local project with approval. The Unreal Assistant panel can also connect a supported external Codex agent directly if the user selects that workflow. Avoid duplicate server entries and do not introduce new servers/plugins just to satisfy a missing capability. If connection cannot be verified, continue authorized text/source work and provide exact Editor/Python/manual steps; mark interactive preview pending if not observed.

Do not expose MCP in shipping web builds: keep Unreal MCP and AllToolsets/editor-only automation excluded from shipped runtime where supported, verify the packaged project has no editor tool service or startup flags, and never embed MCP config secrets, remote bridge credentials or private logs in client assets/GitHub. The local tool service is not the game server.

Official version-specific references:
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?lang=en-US (UE 5.9 built-in implementation)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/run-external-ai-agents-in-the-unreal-assistant-panel-in-unreal-engine
- https://developers.openai.com/learn/docs-mcp (Codex MCP client configuration)

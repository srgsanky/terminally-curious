+++
date = '2026-09-07T14:35:00-07:00'
draft = true
title = 'Managing Agent Skills Across Codex, Pi, and OpenCode'
description = 'Install, update, list, remove, version, share, and secure Agent Skills and hooks across three coding-agent harnesses.'
tags = ['agent-skills', 'codex', 'pi', 'opencode', 'hooks', 'dotfiles']
categories = ['agents']
toc = true
+++

An Agent Skill is a directory of instructions and supporting files. The common format makes a skill portable, but it does not give skills a common package manager, credential store, or lifecycle-hook system.

Codex, Pi, and OpenCode can all read the same basic skill. They differ most in discovery paths, installation tooling, distribution, and the code that runs around an agent turn.

## The portable part is the directory

The [Agent Skills specification](https://agentskills.io/specification) defines a directory with a required `SKILL.md` and optional supporting files:

```text
my-skill/
├── SKILL.md
├── scripts/
├── references/
└── assets/
```

`SKILL.md` begins with YAML frontmatter:

```markdown
---
name: my-skill
description: Does one specific job. Use when the user asks for that job.
---

# Instructions

Follow these steps ...
```

For the widest compatibility:

- make the directory name and `name` identical;
- use lowercase letters, digits, and single hyphens;
- keep `description` specific because it controls automatic selection;
- use paths relative to the skill directory;
- keep credentials out of every file in the directory;
- restrict frontmatter to the common fields: `name`, `description`, `license`, `compatibility`, and string-valued `metadata`.

The specification also defines experimental `allowed-tools`, but host support and semantics vary. Pi accepts additional fields, Codex supports optional `agents/openai.yaml`, and OpenCode ignores unknown fields. Host-specific metadata should be treated as an enhancement rather than a security boundary.

### One project path works in all three

All three harnesses discover project skills under `.agents/skills/`:

```text
repo/
└── .agents/
    └── skills/
        └── my-skill/
            └── SKILL.md
```

They also all discover user skills under `~/.agents/skills/`. This makes `.agents/skills` the simplest shared source of truth for a mixed-harness setup.

| Harness | Shared project path | Shared user path | Additional native paths |
|---|---|---|---|
| Codex | `.agents/skills/<name>/SKILL.md` | `~/.agents/skills/<name>/SKILL.md` | `/etc/codex/skills`; installer-managed `$CODEX_HOME/skills` |
| Pi | `.agents/skills/<name>/SKILL.md` | `~/.agents/skills/<name>/SKILL.md` | `.pi/skills`, `~/.pi/agent/skills`, settings, packages, `--skill` |
| OpenCode | `.agents/skills/<name>/SKILL.md` | `~/.agents/skills/<name>/SKILL.md` | `.opencode/skills`, `~/.config/opencode/skills`, and Claude-compatible paths |

Codex and Pi both have project trust, but do not mistake Pi's trust gate for a runtime permission system. Pi's [security documentation](https://github.com/earendil-works/pi-mono/blob/main/packages/coding-agent/docs/security.md) describes it as an input-loading guard: until a project is trusted, Pi skips `.pi/settings.json`, project `.agents/skills`, `.pi` resources, missing project packages, and project extensions. Context files such as `AGENTS.md` still load regardless. Saved decisions live in `~/.pi/agent/trust.json`, while `--approve` and `--no-approve` override trust for one run.

Once Pi is running, its tools and extensions execute with the permissions of the user who started it. Pi has no built-in per-tool approval prompts or sandbox. Codex's project-trust gate is separate from its runtime approval and sandbox controls. OpenCode's [plugin documentation](https://opencode.ai/docs/plugins/) says project JavaScript and TypeScript files in `.opencode/plugins/` are loaded automatically at startup, so review that directory before launching OpenCode in an unfamiliar checkout.

The path details come from the [Codex](https://developers.openai.com/codex/skills), [Pi](https://github.com/earendil-works/pi-mono/blob/main/packages/coding-agent/docs/skills.md), and [OpenCode](https://opencode.ai/docs/skills/) skill documentation.

## Installation and maintenance are not standardized

The Agent Skills specification defines the bundle, not `install`, `update`, `list`, or `remove`. There are three practical management models.

### Option 1: keep your own skills in Git

For a personal library, make `~/.agents` or another source directory a Git repository and keep each skill directly under `skills/`:

```text
~/.agents/
└── skills/
    ├── code-review/
    │   └── SKILL.md
    └── release-notes/
        ├── SKILL.md
        └── scripts/
```

Git is then the installer, updater, backup, and sharing mechanism:

```bash
git clone <your-private-or-public-repo> ~/.agents
git -C ~/.agents pull --ff-only
git -C ~/.agents status
```

A project-specific skill is even simpler: commit `.agents/skills/<name>/` with the project. Teammates receive it with the normal repository checkout.

Use a private repository if the instructions, references, or scripts reveal internal systems. A private repository still must not contain credentials.

### Option 2: use the cross-agent `skills` CLI

Vercel's open-source [`skills` CLI](https://github.com/vercel-labs/skills) supplies a package-manager-like lifecycle across many harnesses. It is ecosystem tooling, not part of the Agent Skills specification.

```bash
# Inspect the skills offered by a repository
npx skills add owner/repo --list

# Install one skill; add -g for user scope
npx skills add owner/repo --skill my-skill
npx skills add owner/repo --skill my-skill -g

# List, update, and remove
npx skills list
npx skills list -g
npx skills update -p
npx skills update -g
npx skills remove my-skill
npx skills remove -g my-skill
```

The interactive installer lets you select target agents and choose symlinks or copies. Its recommended symlink mode keeps a canonical copy under `.agents/skills` or `~/.agents/skills` and links agent-specific locations when needed.

Project installs create `skills-lock.json`. The CLI's [project lock implementation](https://github.com/vercel-labs/skills/blob/main/src/local-lock.ts) describes that file as intended for version control, but restoration from it is still named `experimental_install`. Treat the lock as source and update metadata, not as the only backup of an exact skill version. Commit the installed skill content too when exact reproduction matters.

Review every skill before installation and review its diff before updating. A skill can contain executable scripts and can instruct an agent to run commands.

### Option 3: use each harness's native mechanism

| Operation | Codex | Pi | OpenCode |
|---|---|---|---|
| Install a direct skill | Put it in a discovery path, or invoke `$skill-installer linear` inside Codex | Put it in a discovery path or pass `--skill <path>` | Put it in a discovery path |
| List loaded skills | `/skills` or type `$`; invoke `$skill-installer` without a name to list curated skills | Check the startup header or `/skill:` completion | `opencode debug skill` |
| Update a direct skill | Edit or replace its files; Codex detects changes, with restart as fallback | Edit the files and run `/reload` | Edit or replace the files and restart |
| Remove a direct skill | Delete it, or disable its `SKILL.md` with `[[skills.config]]` in `~/.codex/config.toml` | Delete it and run `/reload` | Delete it and restart |
| Managed distribution | Codex plugin and marketplace | Pi package from Git, npm, or a local path | Git or the cross-agent `skills` CLI |

There is a temporary Codex path mismatch worth knowing. The current [Codex authoring docs](https://developers.openai.com/codex/skills) designate `~/.agents/skills` for user-authored skills, while the built-in [`$skill-installer`](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md) writes to `$CODEX_HOME/skills`, normally `~/.codex/skills`. Avoid installing the same named skill in both locations because duplicate names can both appear.

Pi's native package manager is the most complete harness-specific lifecycle:

```bash
pi install git:github.com/owner/repo
pi install git:github.com/owner/repo -l   # record in .pi/settings.json
pi list
pi update --extensions
pi update npm:@scope/package
pi remove npm:@scope/package
```

`pi list` lists installed packages, not every loose skill. A [Pi package](https://github.com/earendil-works/pi-mono/blob/main/packages/coding-agent/docs/packages.md) can bundle skills, extensions, prompts, and themes. Project package declarations are installed automatically after project trust, making `.pi/settings.json` useful for team setup.

Pin npm package versions and Git tags or commits when reproduction matters. Pi intentionally does not advance a pinned Git ref during `update`; install the new ref explicitly when you want to move it.

### Case study: LazyCodex is not one portable skill

[LazyCodex](https://github.com/code-yeongyu/lazycodex) is a useful test of the boundary between a skill and a harness distribution. It includes Agent Skills, but it also installs Codex hooks, MCP servers, native agent roles, component binaries, and managed configuration. The complete product therefore depends on Codex-specific interfaces.

For Codex, its Node-based lifecycle is straightforward:

```bash
npx lazycodex-ai install
npx lazycodex-ai doctor
npx lazycodex-ai update --dry-run
npx lazycodex-ai update
npx lazycodex-ai uninstall
```

The installer modifies managed state under `~/.codex` and may offer to set `approval_policy = "never"` with `sandbox_mode = "danger-full-access"`. That is not required for installation; decline it unless you deliberately want autonomous, unsandboxed operation. Treat the installed plugin cache, generated agent roles, and binary links as rebuildable output rather than dotfiles to copy between machines. Version only sanitized, intentional overrides.

LazyCodex itself does **not** install across all three harnesses:

| Harness | Support |
|---|---|
| Codex | LazyCodex “Light” edition through `npx lazycodex-ai install` or the Codex marketplace |
| OpenCode | Install the sibling OmO “Ultimate” edition, not LazyCodex as a portable skill |
| Pi | No supported LazyCodex or OmO platform target |

If you use both Codex and OpenCode, the parent [OmO installation guide](https://github.com/code-yeongyu/oh-my-openagent/blob/dev/docs/guide/installation.md) offers one installer invocation for its two different adapters:

```bash
bunx oh-my-openagent install --platform=both
```

That installs the OpenCode Ultimate edition and the Codex Light edition side by side; it does not make their features or hooks identical. Credentials remain separate too: the Codex edition inherits Codex authentication, while the OpenCode edition uses OpenCode's configured providers. Pi is mentioned in OmO's [multi-harness roadmap](https://github.com/code-yeongyu/oh-my-openagent/blob/dev/ROADMAP.md), but `pi` is not currently an installer platform.

Do not copy LazyCodex's nested `SKILL.md` files into `.agents/skills` and assume the result is portable. Some rely on the binaries, hooks, MCP servers, agent roles, or state provisioned by the host-specific installer. Unless a bundled skill explicitly documents standalone use, install the distribution through its supported adapter. If one identical skill must work in Codex, Pi, and OpenCode, use a genuinely standalone skill under `.agents/skills` instead.

## Sharing a skill

Choose the smallest distribution mechanism that fits the audience:

1. **One repository:** commit `.agents/skills/<name>/`. This is the easiest team-sharing path across all three harnesses.
2. **Several repositories or machines:** publish a dedicated Git repository and install it manually or with `npx skills add`.
3. **Codex product distribution:** package skills as a [Codex plugin](https://developers.openai.com/codex/build-plugins). A plugin can bundle skills, connectors, and hooks and can be distributed through a marketplace.
4. **Pi product distribution:** publish a Pi package through Git or npm. The package can bundle skills and the TypeScript extensions that implement Pi hooks.
5. **OpenCode hook distribution:** publish an OpenCode plugin to npm and list it in `opencode.json`; keep portable skills in the same source repository but install them through a skill path or skill manager.

Include a license, dependency requirements, expected environment variables, and example prompts. Do not put real endpoint tokens, account names, internal URLs, or captured outputs in examples.

## What belongs in version control

A safe dotfiles repository is an allowlist of authored configuration. Do not run `git init` over an entire agent state directory and try to exclude every generated or secret file afterward.

### Shared and project files

Track these when they are intentional source:

- `.agents/skills/**` or `~/.agents/skills/**`;
- project `skills-lock.json` when using the `skills` CLI;
- project-level harness configuration that teammates should share;
- hook or plugin source code and its tests;
- dependency manifests and lockfiles, but not `node_modules`;
- sanitized example configuration such as `.env.example` containing variable names only.

### Harness-specific user configuration

| Harness | Usually version | Usually exclude |
|---|---|---|
| Codex | `config.toml`, profile TOML files, `AGENTS.md`, `rules/`, `agents/`, `hooks.json`, hook scripts, and authored personal plugin source | `auth.json`, sessions, archived sessions, history, logs, caches, SQLite/state files, attachments, temporary files, and trust/UI state |
| Pi | `settings.json`, `AGENTS.md`, `SYSTEM.md`, `APPEND_SYSTEM.md`, `keybindings.json`, sanitized `models.json`, `extensions/`, `prompts/`, `themes/`, and authored skills | `auth.json`, `sessions/`, `models-store.json`, `trust.json`, installed `npm/` and `git/` package trees, logs, and `node_modules/` |
| OpenCode | `opencode.json` or `.jsonc`, `tui.json`, `AGENTS.md`, `agents/`, `commands/`, `modes/`, `plugins/`, `skills/`, `tools/`, `themes/`, and package lockfiles | everything under `~/.local/share/opencode`, `~/.local/state/opencode`, and `~/.cache/opencode`, plus config-directory `node_modules/` |

The “version” column is conditional. A config file containing a literal API key, bearer header, credentialed proxy URL, or private hostname belongs in the exclude column until it is sanitized.

Sessions and prompt history can contain source code, pasted secrets, customer data, and personal information. If conversation history needs backup, use encrypted backup storage rather than a normal Git repository.

## Where secrets should live

A skill directory is the wrong place for a secret. The agent can read the directory, the directory is likely to be shared, and scripts or tool output may copy the value into a transcript.

| Harness | Credential mechanisms | Files that must stay out of Git |
|---|---|---|
| Codex | OS credential store, `OPENAI_API_KEY`, provider environment variables, and MCP bearer-token environment-variable references | `$CODEX_HOME/auth.json`, normally `~/.codex/auth.json`, and file-based MCP OAuth credentials |
| Pi | provider environment variables, `~/.pi/agent/auth.json`, or `!command` lookups from a password manager or OS keychain | `~/.pi/agent/auth.json` and any `models.json` containing literal keys or headers |
| OpenCode | `/connect`, environment substitution such as `{env:ANTHROPIC_API_KEY}`, or external files such as `{file:~/.secrets/openai-key}` | `~/.local/share/opencode/auth.json`, `mcp-auth.json`, and the referenced secret files |

Codex can prefer the OS credential store:

```toml
# ~/.codex/config.toml
cli_auth_credentials_store = "keyring"
```

Pi can keep a reference rather than the credential itself:

```json
{
  "anthropic": {
    "type": "api_key",
    "key": "!security find-generic-password -ws 'anthropic'"
  }
}
```

OpenCode can do the same separation in versioned config:

```json
{
  "provider": {
    "anthropic": {
      "options": {
        "apiKey": "{env:ANTHROPIC_API_KEY}"
      }
    }
  }
}
```

The official credential references are [Codex authentication](https://developers.openai.com/codex/auth), [Pi providers](https://github.com/earendil-works/pi-mono/blob/main/packages/coding-agent/docs/providers.md), and [OpenCode providers](https://opencode.ai/docs/providers/).

A gitignored `.env` is better than a committed secret but still readable by a process running on the machine. OpenCode denies common `.env` reads by default; that does not protect the file from every plugin, shell command, Codex session, or Pi extension. Prefer an OS keychain, password manager, short-lived credential, or environment supplied by the process supervisor.

Hooks should never print secrets. Hook standard output, errors, and additional context may be shown to the model, written to a transcript, or spilled to a temporary file.

## Hooks are three different systems

Hooks are not part of the Agent Skills specification. A portable skill cannot define one lifecycle hook that these three hosts all execute.

| Harness | Hook mechanism | User scope | Project scope | Management |
|---|---|---|---|---|
| Codex | Native command or MCP-tool hooks | `~/.codex/hooks.json` or inline `[hooks]` in `config.toml` | `.codex/hooks.json` or `.codex/config.toml` | `/hooks` reviews, trusts, and disables hooks; `[features] hooks = false` disables the system |
| Pi | TypeScript extensions using `pi.on(event, handler)` | `~/.pi/agent/extensions/` | `.pi/extensions/` | `/reload`; files, settings, `pi config`, and Pi package commands |
| OpenCode | JavaScript or TypeScript plugins returning event handlers | `~/.config/opencode/plugins/` | `.opencode/plugins/` | local files or npm entries in `opencode.json`; npm packages install through Bun at startup |

Codex has events such as `PreToolUse`, `PermissionRequest`, `PostToolUse`, `UserPromptSubmit`, `PreCompact`, `PostCompact`, `SessionStart`, `SessionEnd`, and `Stop`. A synchronous `PreToolUse` hook can deny or rewrite supported calls. Codex requires review and trust for the exact hash of a non-managed hook; changed hooks are skipped until reviewed again.

Pi exposes a broader extension API around sessions, turns, messages, tools, models, compaction, and user input. It intentionally has no built-in permission popups or sandbox. `--tools` can restrict which tools are available, while an extension can use the `tool_call` event to add confirmation prompts, mutate arguments, or block execution. Extensions run with the user's system permissions. Project trust gates project extensions, but user extensions are trusted by where they were installed.

OpenCode plugins expose events plus hooks such as `tool.execute.before`, `tool.execute.after`, and `shell.env`. A before hook can alter arguments or throw to block a call. For simple static policy, prefer OpenCode's declarative `permission` rules over writing a plugin.

The complete event contracts are in the [Codex hooks](https://developers.openai.com/codex/hooks), [Pi extensions](https://github.com/earendil-works/pi-mono/blob/main/packages/coding-agent/docs/extensions.md), and [OpenCode plugins](https://opencode.ai/docs/plugins/) documentation.

### A maintainable cross-harness hook layout

Keep policy logic independent from the adapters when the same rule must run everywhere:

```text
agent-policy/
├── scripts/
│   └── check-tool-call
├── codex/
│   └── hooks.json
├── pi/
│   └── policy-extension.ts
└── opencode/
    └── policy-plugin.ts
```

Each thin adapter translates its host's event into one stable input for `check-tool-call`, then translates the result back into that host's allow, deny, or rewrite contract. Test the shared executable with captured, sanitized event fixtures.

Use these rules when maintaining hooks:

1. Use declarative permissions, tool allowlists, and sandboxes where the host provides them; reserve hooks for context-dependent policy and automation.
2. Keep blocking hooks synchronous and fast. Make logging and notifications asynchronous when the host supports it.
3. Make lifecycle hooks idempotent because sessions can resume, reload, compact, or stop in more than one way.
4. Pin and review third-party hook packages. Hooks are executable code, unlike an instruction-only skill.
5. Keep output short and secret-free because it can consume model context or enter transcripts.
6. Install one copy of a hook. Codex combines matching hooks from all layers, and OpenCode runs hooks from all loaded plugin sources.

A hook is a useful guardrail, not a complete isolation boundary. For untrusted workloads, use built-in sandbox and permission controls where available. Pi requires isolation outside the core harness, such as a container, virtual machine, or tool-routing extension.

## A practical default

My default arrangement would be:

- keep authored global skills in a Git repository at `~/.agents/skills`;
- commit repository-specific skills under `.agents/skills`;
- use `npx skills` for third-party skill discovery and lifecycle, while reviewing every install and update;
- commit `skills-lock.json` and the installed project skill content when exact backup matters;
- keep each harness's configuration and hook adapter in an allowlisted dotfiles repository;
- keep credentials in the OS keychain, a password manager, or process environment;
- exclude sessions, logs, caches, trust state, package caches, and authentication files;
- package mature Codex and Pi integrations only when their native plugin/package lifecycle adds value.

The common skill directory removes most of the day-to-day difference. The remaining differences belong at the harness boundary: package management, permissions, credentials, and hooks.

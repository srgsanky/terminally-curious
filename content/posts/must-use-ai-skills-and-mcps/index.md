+++
date = '2026-12-29T12:57:00-08:00'
draft = false
title = 'Must-Use AI Skills and MCPs'
description = 'Turn agent output into readable HTML, run Excalidraw MCP locally on your Mac, and get a second code review with Codex inside Claude Code.'
tags = ['agent-skills', 'mcp', 'visual-explainer', 'excalidraw', 'macos', 'claude-code', 'codex']
categories = ['agents']
toc = true
+++

If I could install only one agent skill, it would be Visual Explainer. It fixes something I run into all the time: the agent has done the work, but the answer is harder to read than the code. Excalidraw MCP is the next thing I'd add, for when I want to move the boxes myself.

## 1. Visual Explainer: the first skill I'd install

[Nico Bailon's Visual Explainer](https://github.com/nicobailon/visual-explainer) turns a dense terminal answer into an HTML page you can open in a browser. A diff review can put the old and new architecture side by side. A state machine can let you step through events instead of tracing arrows across a wall of text. On a big change, seeing what moved before reading what changed makes the review easier to start.

In Pi, install the [upstream package](https://github.com/nicobailon/visual-explainer#install) and start a new session:

```bash
pi install git:github.com/nicobailon/visual-explainer
```

In Claude Code, run these commands inside the chat:

```text
/plugin marketplace add nicobailon/visual-explainer
/plugin install visual-explainer@visual-explainer-marketplace
```

The project also documents installation for [Codex and other agents](https://github.com/nicobailon/visual-explainer#install). A prompt that works without remembering a slash command:

> Use Visual Explainer to review the diff against `main`. Show the before-and-after request flow, link each finding to its file, and call out anything you couldn't verify.

The generated HTML goes to `~/.agents/diagrams/` by default. Keep the file if you'll want the explanation again. Check the facts before sharing it: a polished diagram can still show a request path that doesn't exist.

## 2. Excalidraw MCP: when the diagram is a working sketch

The [Excalidraw MCP server](https://github.com/excalidraw/excalidraw-mcp) lets an agent draw a first draft on an editable canvas. In a client that supports [MCP Apps](https://modelcontextprotocol.io/docs/extensions/apps), the canvas opens in the conversation. That's useful when I'm still deciding which boundaries to draw and want to drag boxes around or rename them myself.

The upstream default is the hosted server at `https://mcp.excalidraw.com`. With that setup, the **diagram instructions the agent passes to the tool**—the generated scene elements, including labels and relationships—go to Excalidraw's hosted MCP. That's separate from where your chat prompt goes. For internal diagrams, I'd remove or disable the hosted connector and register the local version instead.

### Run Excalidraw MCP locally on your Mac

**Fastest route for Claude Desktop:** Download `excalidraw-mcp-app.mcpb` from the [official releases page](https://github.com/excalidraw/excalidraw-mcp/releases) and double-click it to install it as a Desktop Extension. This bundle launches the server locally; it isn't the hosted connector.

**Build it yourself:** With Git and Node.js (including `npx`) installed, run:

```bash
mkdir -p "$HOME/Developer"
git clone https://github.com/excalidraw/excalidraw-mcp.git \
  "$HOME/Developer/excalidraw-mcp"
cd "$HOME/Developer/excalidraw-mcp"
npx --yes pnpm@10.11.0 install --frozen-lockfile
npx --yes pnpm@10.11.0 run build
command -v node
```

In Claude Desktop, add the entry below to `~/Library/Application Support/Claude/claude_desktop_config.json`. If the file doesn't exist, create it with this JSON. Otherwise, merge the entry into `mcpServers` without overwriting unrelated servers. Replace the example paths with the output of `command -v node` and the absolute path to your build's `dist/index.js`.

```json
{
  "mcpServers": {
    "excalidraw-local": {
      "command": "/opt/homebrew/bin/node",
      "args": ["/Users/you/Developer/excalidraw-mcp/dist/index.js", "--stdio"]
    }
  }
}
```

Keep `--stdio`: the client launches Node and talks to the server over standard input and output, with no HTTP listener. Restart Claude Desktop, check that only the local Excalidraw integration is enabled, and try something harmless: “Use the local Excalidraw tool to draw a browser talking to an API and a database.” You should see a canvas, not just a text response. Click **Edit** to move the boxes around.

### What stays local, and what doesn't

- **Diagram tool calls and checkpoints:** Drawing and editing through the local server don't go through Excalidraw's hosted MCP. The [local server stores checkpoints](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/checkpoint-store.ts) in the Mac's temporary directory. They're working state, not a permanent archive. For a diagram you want to keep, have a filesystem-capable agent write a `.excalidraw` file to a folder that isn't cloud-synced.
- **Sharing:** Skip **Export to Excalidraw** for private diagrams. It [uploads an encrypted copy](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/server.ts) to Excalidraw's service to create a share link, even when the MCP server is local.
- **Model and network:** A cloud model still handles what you send it, and the stock canvas loads [code](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/mcp-app.html) and [fonts](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/global.css) from a CDN. Local MCP removes one recipient for the diagram data; it doesn't make the whole workflow offline. If nothing can leave the Mac, use a local model and an offline editor, and verify the workflow with networking disabled.

## 3. Codex for Claude Code: a second reviewer

When Claude Code writes a change, I want another model to review it without opening a second terminal or copying the diff. OpenAI's [Codex plugin for Claude Code](https://github.com/openai/codex-plugin-cc) gives me that second pass from the same chat. Claude Code stays in charge of the session; the plugin hands the review to the local [Codex app server](https://github.com/openai/codex-plugin-cc#codex-integration), and Codex reviews the same Git checkout and sends its findings back. It doesn't replace the model running Claude Code or apply fixes on a review run.

<figure style="max-width:480px;margin:1.5rem auto;">
  <img src="codex-review-flow.svg" alt="Claude Code sends the review command to the Codex plugin. The plugin passes the Git review target to Codex. Codex reviews the diff read-only and returns its findings through the plugin to Claude Code." width="460" height="420" loading="lazy" style="display:block;width:100%;height:auto;">
  <figcaption style="font-size:0.9rem;margin-top:0.35rem;">The review starts and ends in Claude Code, but Codex does the reviewing.</figcaption>
</figure>

With Node.js 18.18 or newer, run these commands inside Claude Code:

```text
/plugin marketplace add openai/codex-plugin-cc
/plugin install codex@openai-codex
/reload-plugins
/codex:setup
```

Setup checks your local Codex install and sign-in. It can offer to install the CLI if it's missing; if the CLI is installed but isn't signed in, run `!codex login` from Claude Code. The plugin uses your Codex authentication, and the review counts toward your Codex usage. The app server runs locally; that doesn't mean model inference does.

For a branch review against `main`, start the job and come back for its findings:

```text
/codex:review --base main --background
/codex:status
/codex:result
```

Use `/codex:review` without `--base` for uncommitted changes. If you want to challenge a specific decision rather than get a general review, use `/codex:adversarial-review --base main` followed by a question, such as `Could the retry logic trigger the same job twice?` Both review commands are read-only.

My rule of thumb: **Visual Explainer for something I want to read, Excalidraw for something I want to edit, and Codex when I want a second opinion on the code.**

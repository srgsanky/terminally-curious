+++
date = '2026-12-29T12:57:00-08:00'
draft = false
title = 'Must-Use AI Skills and MCPs'
description = 'Turn agent output into readable HTML, run Excalidraw MCP locally on your Mac, and get a second code review with Codex inside Claude Code.'
tags = ['agent-skills', 'mcp', 'visual-explainer', 'excalidraw', 'macos', 'claude-code', 'codex']
categories = ['agents']
toc = true
+++

## Visual Explainer: HTML explanations {#1-visual-explainer-the-first-skill-id-install}

[Visual Explainer](https://github.com/nicobailon/visual-explainer) turns dense terminal output into HTML. I reach for it on big diffs: seeing the old and new request flows side by side gives me a map before I read the code.

Once installed, try: “Use Visual Explainer to review the diff against `main`. Show the request flow before and after, and link findings to their files.” The HTML lands in `~/.agents/diagrams/` by default.

## Excalidraw MCP: editable sketches {#2-excalidraw-mcp-when-the-diagram-is-a-working-sketch}

[Excalidraw MCP](https://github.com/excalidraw/excalidraw-mcp) puts an editable canvas in clients that support [MCP Apps](https://modelcontextprotocol.io/docs/extensions/apps). The default hosted connector sends your scene data, including labels and relationships, to `https://mcp.excalidraw.com`. For private diagrams, use the local server instead.

### Run Excalidraw MCP locally on your Mac

Give your agent this prompt:

> Set up Excalidraw MCP locally on this Mac. Use my current app if it supports MCP Apps; otherwise ask which app to configure. Follow the [official local setup](https://github.com/excalidraw/excalidraw-mcp#local): use the desktop extension if the client supports it, or build from source and run `dist/index.js --stdio` with Node. Don't connect to `https://mcp.excalidraw.com`. If that connector is already enabled, ask before disabling it. Verify the client uses the local server and tell me if I need to restart or approve anything.

To check the setup, ask the local tool to sketch a browser, an API, and a database, then click **Edit** to move the boxes.

### What stays local, and what doesn't

- **Drawing and editing** bypass Excalidraw's hosted MCP. [Checkpoints](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/checkpoint-store.ts) go to the Mac's temporary directory. For a lasting copy, have a filesystem-capable agent save a `.excalidraw` file outside cloud-synced folders.
- **Export to Excalidraw** [uploads an encrypted copy](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/server.ts) to create a share link, even with local MCP. Skip it for private diagrams.
- **Local isn't offline.** A cloud model still processes what you send it, and the canvas loads [code](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/mcp-app.html) and [fonts](https://github.com/excalidraw/excalidraw-mcp/blob/main/src/global.css) from a CDN. If nothing can leave the Mac, use a local model and offline editor and test with networking off.

## Codex for Claude Code: a second reviewer {#3-codex-for-claude-code-a-second-reviewer}

When Claude Code writes a change, I want a second model to review it. OpenAI's [Codex plugin](https://github.com/openai/codex-plugin-cc) sends the request to the [local Codex app server](https://github.com/openai/codex-plugin-cc#codex-integration). Codex reviews the same checkout without editing it and returns findings to Claude Code.

<figure style="max-width:480px;margin:1.5rem auto;">
  <img src="codex-review-flow.svg" alt="Claude Code sends the review request through the plugin to Codex. Codex returns its findings the same way." width="460" height="420" loading="lazy" style="display:block;width:100%;height:auto;">
</figure>

The plugin uses the local Codex CLI and your Codex sign-in or API key. A local app server doesn't mean local inference.

To review your branch against `main`:

```text
/codex:review --base main --background
/codex:status
/codex:result
```

Use `/codex:review` for uncommitted changes. For a focused review, try `/codex:adversarial-review --base main Could the retry logic trigger the same job twice?`

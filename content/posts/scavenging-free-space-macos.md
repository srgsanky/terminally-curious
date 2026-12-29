+++
date = '2026-07-19T00:01:38-07:00'
draft = false
title = 'Scavenging for Free Space on macOS at the Critical Hour'
description = 'Living notes on reclaiming disk space from unexpected sources when a Mac is nearly full.'
tags = ['macos', 'disk-space', 'chrome', 'uv', 'yarn', 'node', 'python', 'rust', 'troubleshooting']
categories = ['tools']
toc = true
+++

When free space disappears at exactly the wrong time, this is my running list of places to inspect and space that may be safe to reclaim.

## Keep an eye on free space with Stats

I use [Stats](https://github.com/exelban/stats), an open source macOS system monitor, to keep free disk space visible in the menu bar. Its Disk module can display either free capacity or the percentage of free space. It does not explain what consumed the space, but it provides an early warning that it is time to investigate with the checks below.

## Chrome `code_sign_clone` disk usage on macOS

Google Chrome may create temporary copies of its full application bundle under:

```text
/private/var/folders/<user-hash>/X/com.google.Chrome.code_sign_clone/
```

Each `code_sign_clone.*` directory can contain a complete Chrome installation and may report roughly 1–1.5 GB of usage. These clones are associated with Chrome’s code-signing, update, and restart process. Normally they should be cleaned up, but failed or interrupted updates can leave many stale copies, causing usage to grow into tens of gigabytes.

### Inspect usage

```bash
CLONE_DIR="$(dirname "${TMPDIR%/}")/X/com.google.Chrome.code_sign_clone"

du -sh "$CLONE_DIR"
du -sh "$CLONE_DIR"/* | sort -h
```

### Clean up

1. Quit Chrome completely.
2. Confirm that no Chrome process is using the directory:

   ```bash
   lsof +D "$CLONE_DIR"
   ```

3. Remove the clones:

   ```bash
   rm -rf -- "$CLONE_DIR"
   ```

Chrome may recreate a clone when it next updates or restarts. Because APFS clones can share storage blocks, the space actually reclaimed may differ from the amount reported by `du`.

## Prune uv’s cache

The [uv cache](https://docs.astral.sh/uv/concepts/cache/) can pile up over time. If it is stored at `~/.cache/uv`, inspect its size with:

```bash
du -sh ~/.cache/uv

# OR

uv cache size --human
```

Ask uv to remove cache entries that are no longer needed:

```bash
uv cache prune
```

Using uv’s pruning command is preferable to deleting the cache manually because it preserves entries uv still considers useful.

## Clean Yarn’s cache

Yarn’s package cache can also pile up over time. Clear it with Yarn’s built-in [`cache clean`](https://yarnpkg.com/cli/cache/clean) command:

```bash
yarn cache clean
```

The cache location and whether it is local or global depend on the Yarn version and configuration, so prefer the built-in command to deleting cache directories manually.

## Sweep old code checkouts for generated directories

Dependencies and build artifacts are easy to forget because they are scattered across repositories, old branches, and worktrees. In particular, look for:

- Node.js `node_modules` directories
- Python virtual environments, regardless of their directory name
- Rust `target` directories

Python virtual environments created by `venv` or `virtualenv` generally contain a `pyvenv.cfg` marker in their root. Finding that file is more reliable than looking for directories named `.venv` or `venv`.

Choose the directory that contains your code checkouts, then inspect matching directories by size:

```bash
CODE_ROOT="$HOME/Code"

{
  find "$CODE_ROOT" -type d \
    \( -name node_modules -o -name target \) \
    -prune -exec du -sh {} + 2>/dev/null

  find "$CODE_ROOT" -type f -name pyvenv.cfg \
    -exec sh -c 'for marker do du -sh "${marker%/*}"; done' sh {} + \
    2>/dev/null
} | sort -h
```

Review the results before deleting anything: `target` is a generic name and may identify directories unrelated to Rust. A `pyvenv.cfg` file is a strong signal, but inspect any unfamiliar directory before removing it. Remove selected directories from inactive checkouts, or use the ecosystem’s cleanup command where available—for example, run `cargo clean` in a Rust repository.

These directories are normally reproducible from `package.json` and its lockfile, Python dependency metadata, or `Cargo.toml`. Recreating them takes time and may require downloading dependencies again, so prioritize abandoned checkouts and the largest results.

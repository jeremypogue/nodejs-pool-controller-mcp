# AGENTS.md

Guide for any coding agent (Claude, ChatGPT/Codex, Copilot or another) or person picking up this repository. Branch from `main`, open a pull request into `main`, and never commit secrets.

## What this is

An MCP server that controls and reads the pool equipment through nodejs-poolController. README.md lists its tools. `.env` holds only the controller's LAN address and a timeout; never put a key in it, because this repository is public.

## State as of 2026-12-01

The WSL copy's uncommitted change was merged on 2026-12-01: `MCP_TRANSPORT=sse` serves over SSE on `MCP_HOST`/`MCP_PORT` (default port 8004); stdio stays the default.

## GitHub Actions: not used

This repository does not use GitHub Actions and never will. Jeremy does not pay for Actions.

- Do not add, enable, re-enable or rely on GitHub Actions workflows.
- Do not report on Actions check runs, including failed or missing checks on pull requests. They are not this project's checks.
- Run tests and checks locally.

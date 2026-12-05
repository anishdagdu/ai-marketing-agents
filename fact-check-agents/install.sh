#!/bin/bash
# Installs the 3 Fact Check agents and the workflow skill into Claude Code.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.claude/agents ~/.claude/skills
cp "$DIR"/agents/*.md ~/.claude/agents/
cp -R "$DIR"/workflow/fact-check ~/.claude/skills/
echo "Installed 3 agents + the /fact-check skill. Start a new Claude Code session to use them."

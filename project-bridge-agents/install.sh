#!/bin/bash
# Installs the Project Bridge agent and the /project-bridge skill into Claude Code.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.claude/agents ~/.claude/skills
cp "$DIR"/agents/*.md ~/.claude/agents/
rm -rf ~/.claude/skills/project-bridge
cp -R "$DIR"/workflow/project-bridge ~/.claude/skills/
echo "Installed the project-bridge agent + the /project-bridge skill. Start a new Claude Code session to use them."

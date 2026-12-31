#!/usr/bin/env bash
# Installs the user's chosen Claude Code plugins, skills and tools (idempotent).
# Used as the cloud environment's setup script; safe to run again.
set -u
export PATH="$PATH:/root/.local/bin:/opt/node22/bin"
SRC=/root/.claude/local-marketplaces; mkdir -p "$SRC" /root/.claude/skills
get() { [ -d "$SRC/$2" ] || git clone -q --depth 1 "https://github.com/$1.git" "$SRC/$2"; }
if command -v claude >/dev/null; then
  for r in sergebulaev/linkedin-skills Jakeschincariol/replica-skill lemomo-ai/lemo-opuscar \
           Leonxlnx/earshot Panniantong/Agent-Reach thedotmack/claude-mem morluto/rea; do
    n=$(echo "$r" | tr / _); get "$r" "$n"; claude plugin marketplace add "$SRC/$n" >/dev/null 2>&1 || true
  done
  claude plugin marketplace add anthropics/claude-plugins-official >/dev/null 2>&1 || true
  for p in linkedin-skills@linkedin-skills replica-skill@replica-skill lemo-opuscar@lemolab \
           earshot@earshot agent-reach@agent-reach claude-mem@thedotmack rea@rea \
           claude-code-setup@claude-plugins-official; do
    timeout 240 claude plugin install "$p" >/dev/null 2>&1 || echo "skip plugin $p"
  done
  claude mcp add --scope user freellmapi -- npx -y freellmapi mcp >/dev/null 2>&1 || true
fi
# standalone skills
get lucasmarkes/hairline lucasmarkes_hairline; get usestrix/strix usestrix_strix; get Clipwing/skills Clipwing_skills
for d in "$SRC"/lucasmarkes_hairline/skills/* "$SRC"/usestrix_strix/skills/* "$SRC"/Clipwing_skills/skills/*; do
  [ -d "/root/.claude/skills/$(basename "$d")" ] || cp -a "$d" /root/.claude/skills/
done
# command-line tools
[ -x /root/.venvs/strix/bin/strix ] || { python3 -m venv /root/.venvs/strix && /root/.venvs/strix/bin/pip install -q strix-agent; }
ln -sf /root/.venvs/strix/bin/strix /usr/local/bin/strix
[ -x /root/.venvs/earshot/bin/earshot ] || { python3 -m venv /root/.venvs/earshot && /root/.venvs/earshot/bin/pip install -q "earshot @ git+https://github.com/Leonxlnx/earshot"; }
ln -sf /root/.venvs/earshot/bin/earshot /usr/local/bin/earshot
command -v uv >/dev/null || pip install -q uv
command -v agent-reach >/dev/null || uv tool install -q https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip || echo "skip agent-reach"
command -v claude-mem >/dev/null || timeout 600 npx -y claude-mem@latest install --setup defer </dev/null >/dev/null 2>&1 || echo "skip claude-mem"
# projects in /home/user
[ -d /home/user/OpenMontage ] || git clone -q --depth 1 https://github.com/calesthio/OpenMontage.git /home/user/OpenMontage
[ -x /home/user/OpenMontage/.venv/bin/python ] || (cd /home/user/OpenMontage && make setup >/tmp/openmontage-setup.log 2>&1) || echo "skip OpenMontage setup"
[ -d /home/user/freellmapi ] || git clone -q --depth 1 https://github.com/tashfeenahmed/freellmapi.git /home/user/freellmapi
[ -d /home/user/freellmapi/server/dist ] || (cd /home/user/freellmapi && npm install >/dev/null 2>&1 && npm run build >/dev/null 2>&1) || echo "skip freellmapi build"
# hairline (npm library) available globally
npm ls -g @lucasmarkes/hairline >/dev/null 2>&1 || npm i -g -s @lucasmarkes/hairline || echo "skip hairline"
echo "install-tools: done"

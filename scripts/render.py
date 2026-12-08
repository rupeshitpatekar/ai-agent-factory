"""Render standalone client kits from the portable content in the Kiro kit."""
import json
from pathlib import Path
from shutil import copyfile, copytree

KITS = Path(__file__).resolve().parents[1] / "kits"
SOURCE = KITS / "kiro"
CLIENTS = {
    "github-copilot": (".github", ".github/copilot-instructions.md"),
    "claude-code": (".claude", ".claude/CLAUDE.md"),
    "codex": (".codex", "AGENTS.md"),
}

def write(root, path, content):
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content)


def copilot_tools(selectors):
    aliases = {"read": ["read", "search"], "write": ["edit"], "shell": ["execute"], "subagent": ["agent"]}
    mapped = []
    for selector in selectors:
        mapped.extend(aliases[selector.split("/", 1)[0]])
    return list(dict.fromkeys(mapped))


def render(client, folder, steering):
    root = KITS / client
    support = f"{folder}/agent-factory"
    copytree(SOURCE / ".kiro/agent-factory", root / support, dirs_exist_ok=True)
    copyfile(Path(__file__).with_name("stop.py"), root / support / "stop.py")
    skill_root = ".agents" if client == "codex" else folder
    copytree(SOURCE / ".kiro/skills", root / skill_root / "skills", dirs_exist_ok=True)
    rules = (SOURCE / ".kiro/steering/factory.md").read_text().split("---\n", 2)[2]
    write(root, steering, rules)
    for source in sorted((SOURCE / ".kiro/agents").glob("*.md")):
        _, header, body = source.read_text().split("---\n", 2)
        fields = dict(line.split(": ", 1) for line in header.splitlines())
        name, description = fields["name"], fields["description"]
        selectors = json.loads(fields["tools"])
        read_only = selectors == ["read"]
        agent = Path(folder, "agents", name)
        if client == "codex":
            values = {"name": name, "description": description, "developer_instructions": body.strip()}
            if read_only:
                values["sandbox_mode"] = "read-only"
            write(root, agent.with_suffix(".toml"), "".join(f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in values.items()))
        else:
            capabilities = ""
            if client == "github-copilot":
                if name == "squad-lead":
                    selectors = [*selectors, "shell"]
                capabilities = f"tools: {json.dumps(copilot_tools(selectors))}\n"
            elif read_only:
                capabilities = 'tools: ["Read", "Grep", "Glob"]\n'
            suffix = ".md" if client == "claude-code" else ".agent.md"
            write(root, agent.with_suffix(suffix), f"---\nname: {name}\ndescription: {description}\n{capabilities}---\n{body}")

    command = f"sh .kiro/agent-factory/memory.sh {steering}"
    if client == "github-copilot":
        config = {"version": 1, "hooks": {"sessionEnd": [{"type": "command", "bash": command, "cwd": "."}]}}
        config["hooks"]["agentStop"] = [{"type": "command", "bash": "python3 .kiro/agent-factory/stop.py", "cwd": "."}]
        path = ".github/hooks/factory.json"
    else:
        if client == "claude-code":
            command = 'sh "$CLAUDE_PROJECT_DIR/.kiro/agent-factory/memory.sh" .claude/CLAUDE.md'
        config = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": command}]}]}}
        stop = 'python3 "$CLAUDE_PROJECT_DIR/.kiro/agent-factory/stop.py"' if client == "claude-code" else "python3 .kiro/agent-factory/stop.py"
        config["hooks"]["Stop"][0]["hooks"].append({"type": "command", "command": stop, "timeout": 20})
        path = folder + ("/settings.json" if client == "claude-code" else "/hooks.json")
    write(root, path, json.dumps(config, indent=2) + "\n")

    for directory in {root / folder, root / skill_root}:
        for file in directory.rglob("*"):
            if file.is_file() and file.suffix in {".md", ".toml", ".json", ".py", ".sh"}:
                generated = file.read_text()
                updated = generated.replace(".kiro/agent-factory/", support + "/")
                if updated != generated:
                    file.write_text(updated)
    if client == "codex":
        write(root, steering, rules.replace(".kiro/agent-factory/", support + "/"))


if __name__ == "__main__":
    for client, (folder, steering) in CLIENTS.items():
        render(client, folder, steering)

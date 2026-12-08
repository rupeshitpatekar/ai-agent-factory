"""Offline install, hook and verification checks. Requires Python 3.11+."""
import json
from pathlib import Path
from shutil import copytree
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib

from render import CLIENTS, KITS


def run(args, cwd, expected=0, stdin="", errors=False):
    result = subprocess.run(args, cwd=cwd, input=stdin, text=True, capture_output=True)
    assert result.returncode == expected, (args, result)
    return result.stderr if errors else result.stdout


def check(client, project):
    install = [sys.executable, str(Path(__file__).with_name("install.py").resolve()), client, str(project)]
    folder, rules = CLIENTS.get(client, (".kiro", ".kiro/steering/factory.md"))
    support = f"{folder}/agent-factory"
    kit = KITS / client
    entries = {folder, ".agents", "AGENTS.md"} if client == "codex" else {folder}
    assert {path.name for path in kit.iterdir()} == entries
    copytree(kit, project)
    context_path = f"{support}/project-context.md"
    assert context_path in (project / rules).read_text()
    lead = next((project / folder / "agents").glob("squad-lead.*"))
    assert context_path in lead.read_text()
    assert "to the tester if selected, otherwise to the developer" in lead.read_text()
    developer = next((project / folder / "agents").glob("developer.*"))
    assert "Own the full gate unless the lead assigns it to a tester" in developer.read_text()
    repair = next(project.rglob("verify-repair/SKILL.md"))
    assert "Repair only when the task authorizes edits" in repair.read_text()
    assert "Installed 0 files" in run(install, project.parent)
    for f in project.rglob("*.json"):
        json.loads(f.read_text())
    for f in project.rglob("*.toml"):
        assert tomllib.loads(f.read_text())["developer_instructions"]
    assert len(list(project.glob(".*/agents/*"))) == 10
    assert len(list(project.rglob("SKILL.md"))) == 2

    if client == "github-copilot":
        shell_roles = {"developer", "tester", "devops-engineer", "tech-writer"}
        for profile in project.glob(".github/agents/*.agent.md"):
            header = profile.read_text().split("---\n", 2)[1]
            fields = dict(line.split(": ", 1) for line in header.splitlines())
            expected = {"read", "search"}
            if fields["name"] == "squad-lead":
                expected.update(["edit", "agent", "execute"])
            elif fields["name"] in {"architect", "business-analyst", "ui-ux-designer"}:
                expected.add("edit")
            elif fields["name"] in shell_roles:
                expected.update(["edit", "execute"])
            assert set(json.loads(fields["tools"])) == expected, profile

    gate = ["sh", f"{support}/check.sh"]
    run(gate + ["fast"], project, 3)
    run(gate + ["full"], project, 3)
    for mode, code in [("fast", 1), ("full", 0)]:
        (project / f"{support}/{mode}.sh").write_text(f"exit {code}\n")
        run(gate + [mode], project, code)
    if client != "kiro":
        hook = [sys.executable, f"{support}/stop.py"]
        review_event = json.dumps({
            "stop_hook_active": False,
            "last_assistant_message": "Read-only review complete. No changes made.",
        })
        assert json.loads(run(hook, project, stdin=review_event)) == {}
        assert "Fast gate failed (exit 1)." in run(hook, project, stdin=review_event, errors=True)
        assert json.loads(run(hook, project, stdin='{"stop_hook_active": true}')) == {}
        (project / f"{support}/fast.sh").write_text("exit 0\n")
        assert json.loads(run(hook, project, stdin=review_event)) == {}
        assert not run(hook, project, stdin=review_event, errors=True)
    else:
        hooks = json.loads((project / ".kiro/hooks/factory.json").read_text())["hooks"]
        assert len(hooks) == 1 and "/memory.sh" in hooks[0]["action"]["command"]

    memory = ["sh", f"{support}/memory.sh", rules]
    run(memory, project)
    context = project / context_path
    context.write_text("x" * 3073)
    assert "project-context.md" in run(memory, project, 1, errors=True)
    context.write_text("x" * 3072)
    topics = list((project / support / "topics").glob("*.md"))
    topics[0].write_text("x" * 3073)
    assert topics[0].name in run(memory, project, 1, errors=True)
    for topic in topics:
        topic.write_text("x" * 3072)
    assert "Combined topic budget exceeded" in run(memory, project, 1, errors=True)
    (project / rules).write_text("x" * 4097)
    assert rules in run(memory, project, 1, errors=True)
    missing = project / f"{support}/check.sh"
    missing.unlink()
    run(install, project.parent, 1)
    assert not missing.exists() and (project / rules).stat().st_size == 4097
    print(f"{client}: passed")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        for kit in sorted(KITS.iterdir()):
            if kit.is_dir():
                check(kit.name, Path(temp) / (kit.name + " project"))

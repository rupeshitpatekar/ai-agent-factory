"""Count factory instruction payloads without running an agent."""
import argparse
from pathlib import Path

SCENARIOS = {
    "Same roles: lead, developer, tester, reviewer": (
        ("squad-lead", "developer", "tester", "code-reviewer"),
    ) * 2,
    "Small fix: current developer session": (("squad-lead", "developer"), ("developer",)),
    "Full feature: same seven roles": (
        ("squad-lead", "business-analyst", "architect", "developer", "tester", "code-reviewer", "tech-writer"),
    ) * 2,
}


def payloads(root, roles):
    def body(path):
        return (root / path).read_text().split("---\n", 2)[2].strip()

    steering = body("steering/factory.md")
    skills = {
        "squad-lead": "compact-handoff",
        "developer": "verify-repair",
    }
    for role in roles:
        parts = [steering, body(f"agents/{role}.md")]
        if role in skills:
            parts.append(body(f"skills/{skills[role]}/SKILL.md"))
        yield "\n\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Path to the earlier kit's .kiro directory")
    parser.add_argument("--encoding", action="append", default=[], help="Optional tiktoken encoding")
    args = parser.parse_args()
    current = Path(__file__).resolve().parents[1] / "kits/kiro/.kiro"
    metrics = {"UTF-8 bytes": lambda value: len(value.encode("utf-8"))}
    if args.encoding:
        import tiktoken

        for name in args.encoding:
            encoder = tiktoken.get_encoding(name)
            metrics[name] = lambda value, encoder=encoder: len(encoder.encode_ordinary(value))

    for name, (old_roles, new_roles) in SCENARIOS.items():
        print(name)
        current_payloads = list(payloads(current, new_roles))
        previous_payloads = list(payloads(args.baseline, old_roles)) if args.baseline else []
        for unit, measure in metrics.items():
            after = sum(map(measure, current_payloads))
            if previous_payloads:
                before = sum(map(measure, previous_payloads))
                print(f"  {unit}: {before:,} → {after:,} ({(after / before - 1):.1%})")
            else:
                print(f"  {unit}: {after:,}")


if __name__ == "__main__":
    main()

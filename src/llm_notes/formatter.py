"""Render structured study notes as Markdown."""

from __future__ import annotations


def to_markdown(notes: dict) -> str:
    lines = [f"# {notes['title']}", "", "## Summary", "", notes["summary"], "", "## Lecture outline", ""]
    lines.extend(f"- {item}" for item in notes["outline"])
    lines.extend(["", "## Key concepts", ""])
    for concept in notes["key_concepts"]:
        if isinstance(concept, dict):
            lines.append(f"- **{concept.get('term', 'Concept')}**: {concept.get('explanation', '')}")
        else:
            lines.append(f"- {concept}")
    lines.extend(["", "## Quiz", ""])
    for index, item in enumerate(notes["quiz"], start=1):
        if isinstance(item, dict):
            lines.extend([f"{index}. {item.get('question', '')}", f"   - Answer: {item.get('answer', '')}"])
        else:
            lines.append(f"{index}. {item}")
    return "\n".join(lines) + "\n"

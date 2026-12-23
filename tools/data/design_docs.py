"""Reads the markdown design documents: front matter, sections, tables and YAML blocks.

The documents win over every file generated from them, so the converter reads the
documents and uses island_data.json and characters_data.yaml only as a cross-check.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
STORY = ROOT / "story"


@dataclass
class Table:
    section: str
    sub: str | None
    rows: list[dict[str, str]]


@dataclass
class Doc:
    path: Path
    meta: dict
    tables: list[Table] = field(default_factory=list)
    yaml_blocks: list[tuple[str, dict]] = field(default_factory=list)
    text: str = ""

    @property
    def rel(self) -> str:
        return self.path.relative_to(ROOT).as_posix()

    def table(self, section: str, key: str, sub: str | None = None) -> Table:
        """The one table whose section starts with `section` and has a `key` column."""
        found = self.tables_with(section, key, sub)
        if len(found) != 1:
            raise ValueError(f"{self.rel}: expected one table with '{key}' in '{section}', found {len(found)}")
        return found[0]

    def tables_with(self, section: str, key: str, sub: str | None = None) -> list[Table]:
        return [
            t for t in self.tables
            if t.section.startswith(section) and t.rows and key in t.rows[0]
            and (sub is None or (t.sub or "").startswith(sub))
        ]


def clean(cell: str) -> str:
    """A cell that is only a code-quoted id loses its quotes; prose keeps them."""
    cell = cell.strip()
    m = re.fullmatch(r"`([^`]+)`", cell)
    return m.group(1) if m else cell


def split_row(line: str) -> list[str]:
    return [clean(c) for c in line.strip().strip("|").split("|")]


def read(path: Path) -> Doc:
    text = path.read_text(encoding="utf-8")
    meta: dict = {}
    body = text
    if text.startswith("---\n"):
        _, front, body = text.split("---\n", 2)
        meta = yaml.safe_load(front)
    doc = Doc(path=path, meta=meta, text=body)

    section, sub = "", None
    lines = body.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```yaml"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            doc.yaml_blocks.append((sub or section, yaml.safe_load("\n".join(lines[i + 1:j]))))
            i = j + 1
            continue
        if line.startswith("### "):
            sub = line[4:].strip()
        elif re.match(r"#{1,2} ", line):
            section, sub = line.lstrip("#").strip(), None
        elif line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1]):
            head = split_row(line)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                cells = split_row(lines[j])
                if len(cells) != len(head):
                    raise ValueError(f"{path}: row has {len(cells)} cells, header has {len(head)}: {lines[j]}")
                rows.append(dict(zip(head, cells)))
                j += 1
            doc.tables.append(Table(section, sub, rows))
            i = j
            continue
        i += 1
    return doc


def load_all() -> dict[str, Doc]:
    docs: dict[str, Doc] = {}
    islands = STORY / "islands"
    for path in sorted(islands.glob("*.md")) + sorted((islands / "villages").glob("*.md")):
        if path.name != "README.md":
            doc = read(path)
            docs[doc.meta["id"]] = doc
    for path in sorted((STORY / "characters").glob("*.md")):
        doc = read(path)
        docs["character:" + path.stem] = doc
    docs["canon"] = read(STORY / "story_canon.md")
    return docs

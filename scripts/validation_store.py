"""Local human-validation decisions, keyed independently of workbook row order."""
import json
import os
import tempfile
from pathlib import Path

from human_validation import (
    FACT_VERDICTS, NAME_VERDICTS, PATTERN_VERDICTS, OUT, PBLIND, read_sheet,
)

PATH = OUT / "decisions.json"
SHEETS = {
    "names": ("names.xlsx", "By name", ("Class", "Written name"),
              {"Your verdict": NAME_VERDICTS, "Expected name (corrected)": None, "Comment": None}),
    "name_works": ("names.xlsx", "By work", ("Class", "Written name", "Item"),
                   {"Your verdict": NAME_VERDICTS, "Comment": None}),
    "facts": ("facts.xlsx", "Checks", ("Fact", "Item"),
              {"Your verdict": FACT_VERDICTS, "Right value": None, "Comment": None}),
    "disagreements": ("facts.xlsx", "Disagreements", ("Item", "Question"),
                      {"Your verdict (right values)": PATTERN_VERDICTS, "Comment": None}),
    "blind": ("facts.xlsx", "Blind", ("Item",),
              {"Your verdict (engagement)": ["E0", "E1", "E2", "E3", "E4", "E5"],
               "Version used": ["ssn-xg", "sosa-ssn-2017", "ssn-2023", "mixed", "unknown"],
               "Comment": None}),
    # the blind coding of the modelling choices: a field with several values allowed is
    # ("several", values), saved as the values joined by ", "
    "patterns_blind": ("patterns-blind.json", "rows", ("Item",),
                       {**{field: (("several", values) if several else values)
                           for field, (_, values, several) in PBLIND.items()},
                        "Status": ["done"], "Comment": None}),
    # the adjudication of the choices where the blind code differs from the kept code: the right
    # value, any value of the question
    "patterns_adjudicate": ("patterns-adjudicate.json", "rows", ("Item", "Question"),
                            {"Right value": sorted({v for _, values, _ in PBLIND.values() for v in values}) + ["unsure"],
                             "Comment": None}),
}


def allowed(spec, value):
    """Whether a value is allowed by a field's spec (None: free text)."""
    if spec is None or not value:
        return True
    if isinstance(spec, tuple):
        parts = value.split(", ")
        return len(set(parts)) == len(parts) and all(part in spec[1] for part in parts)
    return value in spec


def key(row, columns):
    values = [row.get(column) for column in columns]
    if any(not isinstance(value, str) or not value for value in values):
        raise ValueError(f"Missing identity {columns}: {values}")
    return json.dumps(values, ensure_ascii=False, separators=(",", ":"))


def workbook_rows():
    return {name: read_sheet(OUT / filename, sheet)
            for name, (filename, sheet, _, _) in SHEETS.items()}


def import_workbooks(rows):
    decisions = {}
    for name, (_, _, columns, fields) in SHEETS.items():
        decisions[name] = {}
        for row in rows[name]:
            identity = key(row, columns)
            values = {field: str(row[field]) for field in fields if row.get(field) not in (None, "")}
            if identity in decisions[name]:
                raise ValueError(f"Duplicate identity in {name}: {identity}")
            if values:
                decisions[name][identity] = values
    return {"version": 1, "revision": 0, "decisions": decisions}


def validate(state):
    if not isinstance(state, dict) or state.get("version") != 1 or type(state.get("revision")) is not int:
        raise ValueError("Invalid decisions file version or revision")
    tables = state.get("decisions")
    if not isinstance(tables, dict) or set(tables) != set(SHEETS):
        raise ValueError("Invalid decisions tables")
    for name, entries in tables.items():
        if not isinstance(entries, dict):
            raise ValueError(f"Invalid table {name}")
        fields = SHEETS[name][3]
        for identity, values in entries.items():
            try:
                parts = json.loads(identity)
            except (TypeError, json.JSONDecodeError) as exc:
                raise ValueError(f"Invalid identity in {name}") from exc
            if (not isinstance(parts, list) or len(parts) != len(SHEETS[name][2])
                    or any(not isinstance(x, str) or not x for x in parts)):
                raise ValueError(f"Invalid identity in {name}: {identity}")
            if not isinstance(values, dict) or set(values) - set(fields):
                raise ValueError(f"Invalid fields in {name}: {identity}")
            for field, value in values.items():
                if not isinstance(value, str) or not allowed(fields[field], value):
                    raise ValueError(f"Invalid value for {field} in {name}: {identity}")
    return state


def load(path=None):
    path = PATH if path is None else Path(path)
    with path.open(encoding="utf-8") as file:
        state = json.load(file)
    # a table added after the file was written starts empty
    if isinstance(state, dict) and isinstance(state.get("decisions"), dict):
        for name in SHEETS:
            state["decisions"].setdefault(name, {})
    return validate(state)


def save(state, path=None):
    path = PATH if path is None else Path(path)
    validate(state)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".decisions-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(state, file, ensure_ascii=False, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def overlay(name, rows, state):
    _, _, columns, fields = SHEETS[name]
    present = set()
    result = []
    for row in rows:
        identity = key(row, columns)
        if identity in present:
            raise ValueError(f"Duplicate identity in {name}: {identity}")
        present.add(identity)
        values = state["decisions"][name].get(identity, {})
        result.append({**row, **{field: values.get(field, "") for field in fields}})
    missing = set(state["decisions"][name]) - present
    if missing:
        raise ValueError(f"{name}: {len(missing)} saved decision(s) do not exist in the workbook")
    return result

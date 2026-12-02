"""The order of the affiliations must be the same at every run (issue #55).

PersonData.affiliations is a set: its order changes with the hash seed of Python.
Each check runs in a new process with a different PYTHONHASHSEED.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

SCRIPT = """
import json
from meow.models.local.event.final_proceedings.event_factory import event_person_factory
from meow.tasks.local.doi.models import EditorDOI

AFFS = ["Zeta Lab", "Alpha Institute", "Mu University", "Beta Centre", "Omega Lab", "Delta Lab"]
person = event_person_factory({
    "id": "1", "email": "a@example.org", "first_name": "Anna", "last_name": "Rossi",
    "affiliation": "", "multiple_affiliations": AFFS,
})
doi = EditorDOI(first_name="Anna", last_name="Rossi", affiliations=set(AFFS))
print(json.dumps({
    "str": person.affiliations_str,
    "long": person.long,
    "doi_str": doi.format(),
    "dict": person.as_dict()["affiliations"],
}))
"""


def run_with_seed(seed: int) -> dict:
    env = {**os.environ, "PYTHONHASHSEED": str(seed), "PYTHONPATH": str(REPO_ROOT)}
    out = subprocess.run(
        [sys.executable, "-c", SCRIPT], env=env, cwd=REPO_ROOT,
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_affiliations_are_sorted_and_stable_across_hash_seeds():
    results = [run_with_seed(seed) for seed in (1, 2, 3, 4, 5)]
    expected = "Alpha Institute, Beta Centre, Delta Lab, Mu University, Omega Lab, Zeta Lab"
    for result in results:
        assert result["str"] == expected
        assert result["long"] == f"Anna Rossi ({expected})"
        assert result["doi_str"] == f"Anna Rossi ({expected})"
        assert result["dict"] == expected.split(", ")

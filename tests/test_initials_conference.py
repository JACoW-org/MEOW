"""Synthetic conference with many kinds of names, built through proceedings_data_factory.

The setting `initials_style` comes from PURR: it can be missing (PURR not updated),
empty, wrong, "single" or "multiple". Missing, empty and wrong must give "multiple".
"""

import pytest

from meow.models.local.event.final_proceedings.proceedings_data_factory import (
    proceedings_data_factory,
)

DT = {"date": "2026-05-10", "time": "09:00:00", "tz": "Europe/Rome"}

# (first name, last name, expected "multiple", expected "single")
NAMES = [
    ("Anna", "Rossi", "A. Rossi", "A. Rossi"),
    ("Anna Maria", "Rossi", "A.M. Rossi", "A. Rossi"),
    ("Anna Maria Luisa", "Rossi", "A.M.L. Rossi", "A. Rossi"),
    ("Jean-Luc", "Dupont", "J.-L. Dupont", "J. Dupont"),
    ("Jean-Luc Pierre", "Dupont", "J.-L.P. Dupont", "J. Dupont"),
    ("Thomas", "Mueller", "T. Mueller", "T. Mueller"),
    ("Charles", "Smith", "C. Smith", "C. Smith"),
    ("Philip", "Jones", "P. Jones", "P. Jones"),
    ("an-ping", "Lee", "A.-P. Lee", "A. Lee"),
    ("Zoë", "Müller-Žďárský", "Z. Müller-Žďárský", "Z. Müller-Žďárský"),
    ("Łukasz", "Nowak", "Ł. Nowak", "Ł. Nowak"),
    ("Hsin-Pai", "Hsueh", "H.-P. Hsueh", "H. Hsueh"),
    ("A.", "Smith", "A. Smith", "A. Smith"),
    ("J.-L.", "Dupont", "J.-L. Dupont", "J. Dupont"),
    ("G.A.P.", "Cirrone", "G.A.P. Cirrone", "G. Cirrone"),
]


def person(i: int, first: str, last: str) -> dict:
    return {
        "id": str(i),
        "email": f"person{i}@example.org",
        "first_name": first,
        "last_name": last,
        "affiliation": "Test Laboratory",
        "multiple_affiliations": [],
    }


def build(style_setting: dict):
    people = [person(i, f, l) for i, (f, l, _, _) in enumerate(NAMES, start=1)]
    sessions = [
        {
            "id": 1,
            "code": "MOA",
            "title": "Session",
            "url": "u",
            "session": {"code": "MOA", "is_poster": False},
            "start_dt": DT,
            "end_dt": DT,
            "conveners": people[:2],
        }
    ]
    contribution = {
        "id": 1,
        "code": "MOA01",
        "title": "Title",
        "description": "Abstract",
        "url": "u",
        "session_id": 1,
        "session_code": "MOA",
        "start_dt": DT,
        "end_dt": DT,
        "duration": 30,
        "speakers": people[:1],
        "primary_authors": people[:7],
        "coauthors": people[7:],
        "editables": [],
        "field_values": [],
        "institutes": [],
        "keywords": [],
        "custom_fields": [],
        "room_name": "",
        "location": "",
        "type": "Oral",
        "track": None,
        "paper": None,
        "is_poster": False,
        "board_number": "",
    }
    event = {"id": 1, "timezone": "Europe/Rome", "title": "MOCK", "start_dt": DT, "end_dt": DT}
    settings = {"cat_publish_alias": "", "editorial_json": "[]", **style_setting}
    return proceedings_data_factory(event, sessions, [contribution], [], settings)


def shorts(data) -> dict[str, str]:
    contribution = data.contributions[0]
    people = [*contribution.authors, *contribution.coauthors]
    return {p.id: p.short for p in people}


def expected(index: int) -> tuple[str, str]:
    _, _, multiple, single = NAMES[index]
    return multiple, single


MISSING = {}


@pytest.mark.parametrize(
    "setting",
    [
        MISSING,
        {"initials_style": None},
        {"initials_style": ""},
        {"initials_style": "nonsense"},
        {"initials_style": "multiple"},
        {"initials_style": " Multiple "},
    ],
    ids=["missing", "none", "empty", "invalid", "multiple", "multiple-spaces"],
)
def test_conference_is_multiple_by_default(setting):
    data = build(setting)
    result = shorts(data)
    for i in range(len(NAMES)):
        assert result[f"person{i + 1}-example-org"] == expected(i)[0]


def test_conference_single():
    data = build({"initials_style": "single"})
    result = shorts(data)
    for i in range(len(NAMES)):
        assert result[f"person{i + 1}-example-org"] == expected(i)[1]


@pytest.mark.parametrize("setting, index", [(MISSING, 0), ({"initials_style": "single"}, 1)])
def test_conveners_follow_the_setting(setting, index):
    data = build(setting)
    conveners = data.sessions[0].conveners
    assert [c.short for c in conveners] == [expected(i)[index] for i in range(2)]

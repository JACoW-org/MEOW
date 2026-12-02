"""Initials of the authors: default style is "multiple", decided in one place."""

import inspect

import pytest

from meow.models.local.event.final_proceedings.contribution_factory import (
    contribution_data_factory,
)
from meow.models.local.event.final_proceedings.event_factory import (
    event_person_factory,
)
from meow.models.local.event.final_proceedings.event_model import PersonData
from meow.models.local.event.final_proceedings.extract_initials import (
    DEFAULT_INITIALS_STYLE,
    extract_initials,
    resolve_initials_style,
)
from meow.models.local.event.final_proceedings.session_factory import (
    session_data_factory,
)


@pytest.mark.parametrize(
    "name, expected",
    [
        ("John", "J."),
        ("john", "J."),
        ("Anna Maria", "A.M."),
        ("Jean-Luc", "J.-L."),
        ("Jean-Luc Pierre", "J.-L.P."),
        ("Thomas", "T."),  # no digraphs: Th is not one initial
        ("Charles", "C."),
        ("Philip", "P."),
        ("  Anna   Maria  ", "A.M."),
        ("G.A.P.", "G.A.P."),
        ("V.V.V.", "V.V.V."),
        ("J.-L.", "J.-L."),
        ("J.A.-L.", "J.A.-L."),
        ("A. Maria", "A.M."),
        ("C.", "C."),
        ("", ""),
        (None, ""),
    ],
)
def test_extract_initials(name, expected):
    assert extract_initials(name) == expected


def test_extract_initials_without_compound_hyphen():
    assert extract_initials("Jean-Luc", keep_compound_hyphen=False) == "J.L."


def test_extract_initials_separator():
    assert extract_initials("Anna Maria", separator="") == "AM"


def test_default_style_is_multiple():
    assert DEFAULT_INITIALS_STYLE == "multiple"


@pytest.mark.parametrize(
    "value, expected",
    [
        ("multiple", "multiple"),
        ("single", "single"),
        ("Single ", "single"),
        (" MULTIPLE", "multiple"),
        (None, "multiple"),
        ("", "multiple"),
        ("   ", "multiple"),
        ("other", "multiple"),
        (1, "multiple"),
    ],
)
def test_resolve_initials_style(value, expected):
    assert resolve_initials_style(value) == expected


def person(**kwargs) -> PersonData:
    return PersonData(
        id="1", first="Anna Maria", last="Rossi", affiliations=set(), email="a@b.it", **kwargs
    )


def test_person_short_default_is_multiple():
    assert person().short == "A.M. Rossi"


def test_person_short_multiple():
    assert person(initials_style="multiple").short == "A.M. Rossi"


def test_person_short_single():
    assert person(initials_style="single").short == "A. Rossi"


def test_person_short_without_first_name():
    p = PersonData(id="1", first="", last="Rossi", affiliations=set(), email="")
    assert p.short.strip() == "Rossi"
    assert PersonData(
        id="1", first="", last="Rossi", affiliations=set(), email="", initials_style="single"
    ).short.strip() == "Rossi"


def test_as_dict_has_short_and_no_style():
    data = person().as_dict()
    assert data["short"] == "A.M. Rossi"
    assert "initials_style" not in data


RAW_PERSON = {
    "person_id": 1,
    "first_name": "Anna Maria",
    "last_name": "Rossi",
    "affiliation": "Elettra",
    "email": "a@b.it",
}


def test_event_person_factory_default_is_multiple():
    assert event_person_factory(RAW_PERSON).short == "A.M. Rossi"


def test_event_person_factory_single():
    assert event_person_factory(RAW_PERSON, "single").short == "A. Rossi"


@pytest.mark.parametrize("factory", [event_person_factory, contribution_data_factory, session_data_factory])
def test_factories_default_to_the_resolver_default(factory):
    default = inspect.signature(factory).parameters["initials_style"].default
    assert default == DEFAULT_INITIALS_STYLE

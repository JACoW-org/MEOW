import logging as lg

from typing import Any

from meow.models.local.event.final_proceedings.track_factory import track_data_factory

from meow.models.local.event.final_proceedings.contribution_model import preprint_marking

from meow.models.local.event.final_proceedings.extract_initials import DEFAULT_INITIALS_STYLE
from meow.models.local.event.final_proceedings.event_factory import (
    event_affiliation_factory,
    event_person_factory,
)
from meow.models.local.event.final_proceedings.contribution_model import (
    ContributionData,
    ContributionFieldData,
    EditableData,
    FileData,
    RevisionCommentData,
    RevisionData,
    TagData,
    UserData,
)
from meow.models.local.event.final_proceedings.event_model import (
    AffiliationData,
    PersonData,
)

from meow.utils.list import find

from meow.utils.datetime import (
    datedict_to_tz_datetime,
    datetime_localize,
    datetime_now,
    format_datetime_sec,
)


logger = lg.getLogger(__name__)


def contribution_editable_factory(
    editable: Any, event_timezone: str
) -> EditableData | None:
    if not editable:
        return None

    all_revisions = [
        contribution_revision_factory(revision, event_timezone)
        for revision in editable.get("all_revisions", [])
        if revision
    ]

    all_revisions.sort(key=lambda x: (format_datetime_sec(x.creation_date), x.id))

    latest_revision = (
        contribution_revision_factory(
            editable.get("latest_revision", None), event_timezone
        )
        if editable.get("latest_revision", None)
        else None
    )

    return EditableData(
        id=editable.get("id", None),
        type=editable.get("type", None),
        state=editable.get("state", None),
        all_revisions=all_revisions,
        latest_revision=latest_revision,
    )


def contribution_data_factory(
    contribution: Any, editors: list[PersonData], event_timezone: str,
    preprint_marking_alias: str | None = None, preprint_request_alias: str | None = None,
    initials_style: str = DEFAULT_INITIALS_STYLE
) -> ContributionData:
    logger.info(f"contribution_code: {contribution.get('code')}")

    contrib_editables: list = contribution.get("editables", [])

    papers_editable: Any = find(
        contrib_editables,
        lambda x: x.get("type", 0) == EditableData.EditableType.papers,
    )
    slides_editable: Any = find(
        contrib_editables,
        lambda x: x.get("type", 0) == EditableData.EditableType.slides,
    )
    poster_editable: Any = find(
        contrib_editables,
        lambda x: x.get("type", 0) == EditableData.EditableType.posters,
    )

    papers_data = contribution_editable_factory(papers_editable, event_timezone)
    slides_data = contribution_editable_factory(slides_editable, event_timezone)
    posters_data = contribution_editable_factory(poster_editable, event_timezone)

    logger.info(
        "papers_data=%s",
        papers_data.as_json() if papers_data is not None else "Undefined",
    )
    logger.info(
        "slides_data=%s",
        slides_data.as_json() if slides_data is not None else "Undefined",
    )
    logger.info(
        "posters_data=%s",
        posters_data.as_json() if posters_data is not None else "Undefined",
    )

    reception_revisions = (
        [r for r in papers_data.all_revisions if len(r.files) > 0]
        if papers_data
        else []
    )

    reception_revision = reception_revisions[0] if len(reception_revisions) else None

    revisitation_revisions = (
        [r for r in papers_data.all_revisions if r.is_accepted] if papers_data else []
    )

    revisitation_revision = (
        revisitation_revisions[0] if len(revisitation_revisions) else None
    )

    acceptance_revisions = (
        [r for r in papers_data.all_revisions if r.is_qa_approved]
        if papers_data
        else []
    )

    acceptance_revision = acceptance_revisions[0] if len(acceptance_revisions) else None

    """ """

    reception = reception_revision.creation_date if reception_revision else None

    revisitation = (
        revisitation_revision.creation_date if revisitation_revision else None
    )

    acceptance = acceptance_revision.qa_approved_date if acceptance_revision else None

    issuance = datetime_now(event_timezone)

    """ """

    # logger.info(f"reception: {reception}")
    # logger.info(f"revisitation: {revisitation}")
    # logger.info(f"acceptance: {acceptance}")
    # logger.info(f"issuance: {issuance}")

    # contribution_code: MOA03
    # reception: 2022-08-17 13:51:09+00:00
    # revisitation: 2022-08-24 07:00:13+00:00
    # acceptance: 2022-08-24 07:00:13+00:00
    # issuance: 2024-01-29 16:40:34.277376

    """ """

    # - #28 WEXB2 - Green only
    # - #226 TUOAA226 - Green & QA
    # - #222 TUOAB222 - Green & QA
    # - #44 WEXB1 - Green & QA & QA failed

    # [WEXB2]
    # Green Only:
    # TAG {
    #     "code": "QA02",
    #     "color": "yellow",
    #     "system": true,
    #     "title": "QA Pending"
    # }

    # [TUOAA226]
    # Green & QA:
    # TAG {
    #   "code": "QA01",
    #   "color": "green",
    #   "system": true,
    #   "title": "QA Approved"
    # }

    # [TUOAB222]
    # Green & QA:
    # TAG {
    #   "code": "QA01",
    #   "color": "green",
    #   "system": true,
    #   "title": "QA Approved"
    # }

    # [WEXB1]
    # Green & QA:
    # NO TAG

    # logger.info(f"contribution_code: {contribution.get('code')}")

    # logger.info(paper_data.all_revisions if paper_data else [])

    # if paper_data and len(paper_data.valid_revisions) == 0:
    #     logger.error(f"code: {contribution.get('code')}")

    """ """

    is_slides_included: bool = False

    if slides_data and slides_data.state:
        if (
            slides_data.state == EditableData.EditableState.accepted
            or slides_data.state == EditableData.EditableState.accepted_by_submitter
        ):
            for r in slides_data.all_revisions:
                if r.is_qa_approved:
                    is_slides_included = True
                    break

    logger.info(f"is_slides_included: {is_slides_included}")

    """ """

    is_posters_included: bool = False

    if posters_data and posters_data.state:
        if (
            posters_data.state == EditableData.EditableState.accepted
            or posters_data.state == EditableData.EditableState.accepted_by_submitter
        ):
            for r in posters_data.all_revisions:
                if r.is_qa_approved:
                    is_posters_included = True
                    break

    logger.info(f"is_posters_included: {is_posters_included}")

    """ """

    is_included_in_proceedings: bool = False
    is_included_in_prepress: bool = False
    is_included_in_pdf_check: bool = False
    is_included_in_references: bool = False

    if papers_data and papers_data.state:
        is_included_in_references = (
            papers_data.state != EditableData.EditableState.rejected
        )

        is_paper_data_accepted = (
            papers_data.state == EditableData.EditableState.accepted
            or papers_data.state == EditableData.EditableState.accepted_by_submitter
        )

        # is_paper_data_accepted = paper_data.state == EditableData.EditableState.accepted

        is_paper_data_waiting = (
            papers_data.state == EditableData.EditableState.needs_submitter_confirmation
        )

        if is_paper_data_accepted:
            is_included_in_prepress = True

            for r in papers_data.all_revisions:
                if r.is_qa_approved:
                    is_included_in_proceedings = True
                    break

            is_included_in_pdf_check = True

        elif is_paper_data_waiting:
            is_included_in_pdf_check = True

        logger.debug(f"paper_data.state: {papers_data.state}")

    logger.info(f"is_prepress: {is_included_in_prepress}")
    logger.info(f"is_proceedings: {is_included_in_proceedings}")
    logger.info(f"is_pdf_check: {is_included_in_pdf_check}")

    """ """

    peer_reviewing_accepted: bool = False

    contrib_paper: dict = contribution.get("paper", None)

    if contrib_paper:
        logger.info(f"contrib_paper.state: {contrib_paper.get('state', 0)}")
        peer_reviewing_accepted = contrib_paper.get("state", 0) == 2

    logger.info(f"peer_reviewing_accepted: {peer_reviewing_accepted}")

    logger.info(f"checking preprint marking request:")
    logger.info(f"preprint_marking_alias {preprint_marking_alias}")
    logger.info(f"preprint_request_alias {preprint_request_alias}")
    preprint_marking_requested=preprint_marking(contribution, preprint_marking_alias, preprint_request_alias)
    logger.info(f"preprint_marking_requested {preprint_marking_requested}")

    """ """

    # if is_included_in_proceedings != editable_is_included_in_proceedings:
    #     logger.warning(f"{contribution.get('code')}: in_proceedings ERROR")
    #
    # logger.debug(f"in_pdf_check: {is_included_in_pdf_check} {editable_is_included_in_pdf_check}")
    #
    # if is_included_in_pdf_check != editable_is_included_in_pdf_check:
    #     logger.warning(f"{contribution.get('code')}: in_pdf_check ERROR")
    #
    # is_not_included = len([
    #     r for r in revisions
    #     if r.is_black
    # ]) > 0
    #
    # if not is_not_included:
    #     is_included_in_proceedings = len([
    #         r for r in revisions
    #         if r.is_green
    #     ]) > 0
    #
    # if not is_not_included and not is_included_in_proceedings:
    #
    #     is_included_in_pdf_check = len([
    #         r for r in revisions
    #         if r.is_yellow
    #     ] if paper_data else []) > 0
    #
    # logger.info(f"is_qa_approved: {is_qa_approved}")
    #
    # logger.info("\n\n")

    """ """

    contribution_url = contribution.get("url", "")

    contribution_url = (
        contribution_url
        if not contribution_url.endswith("/")
        else contribution_url[:-1]
    )

    """ """

    authors = [
        event_person_factory(person, initials_style)
        for person in (
            contribution.get("primary_authors", []) + contribution.get("coauthors", [])
        )
    ]

    """ """

    # received: paper uploded ($revision['created_dt'])
    # revised: paper edited ($revision['final_state']['name'] == "accepted")
    # accepted: qa ok
    # issue: date of proceedings

    name_papers_after_code(papers_data, contribution.get("code"))

    contribution_data = ContributionData(
        id=contribution.get("id"),
        code=contribution.get("code"),
        type=contribution.get("type"),
        url=contribution_url,
        title=contribution.get("title"),
        duration=contribution.get("duration"),
        description=contribution.get("description"),
        session_id=contribution.get("session_id"),
        session_code=contribution.get("session_code"),
        track=track_data_factory(contribution.get("track")),
        keywords=list(set([])),
        authors=list(set(authors)),
        institutes=contribution_institutes_factory(
            contribution.get("institutes", []), authors
        ),
        room=contribution.get("room"),
        location=contribution.get("location"),
        field_values=[
            contribution_field_factory(field)
            for field in contribution.get("field_values")
        ],
        start=datetime_localize(
            datedict_to_tz_datetime(contribution.get("start_dt")), event_timezone
        ),
        end=datetime_localize(
            datedict_to_tz_datetime(contribution.get("end_dt")), event_timezone
        ),
        is_slides_included=is_slides_included,
        is_posters_included=is_posters_included,
        is_included_in_proceedings=is_included_in_proceedings,
        is_included_in_prepress=is_included_in_prepress,
        is_included_in_pdf_check=is_included_in_pdf_check,
        is_included_in_references=is_included_in_references,
        peer_reviewing_accepted=peer_reviewing_accepted,
        preprint_marking_requested=preprint_marking_requested,
        papers=papers_data,
        slides=slides_data,
        posters=posters_data,
        reception=reception,
        revisitation=revisitation,
        acceptance=acceptance,
        issuance=issuance,
        speakers=[
            event_person_factory(person, initials_style) for person in contribution.get("speakers", [])
        ],
        primary_authors=[
            event_person_factory(person, initials_style)
            for person in contribution.get("primary_authors", [])
        ],
        coauthors=[
            event_person_factory(person, initials_style) for person in contribution.get("coauthors", [])
        ],
        editors=editors,
    )

    # logger.info("")
    # logger.info("CONTRIBUTION")
    # logger.info(json_encode(contribution_data.as_dict()))
    #
    # logger.info("")
    # logger.info("CONTRIBUTION - track")
    # logger.info(json_encode(contribution_data.track))
    #
    # logger.info("")
    # logger.info("CONTRIBUTION - authors")
    # logger.info(json_encode(contribution_data.authors))
    #
    # logger.info("")
    # logger.info("CONTRIBUTION - institutes")
    # logger.info(json_encode(contribution_data.institutes))
    #
    # logger.info("")
    # logger.info("")

    return contribution_data


def contribution_revision_factory(revision: Any, event_timezone: str) -> RevisionData:
    return RevisionData(
        id=revision.get("id"),
        comments=[
            contribution_revision_comment_factory(comment, event_timezone)
            for comment in revision.get("comments", [])
        ],
        initial_state=revision.get("initial_state"),
        final_state=revision.get("final_state"),
        creation_date=datetime_localize(
            datedict_to_tz_datetime(revision.get("created_dt")), event_timezone
        ),
        files=[contribution_file_factory(file) for file in revision.get("files", [])],
        tags=[contribution_tag_factory(tag) for tag in revision.get("tags", [])],
    )


def contribution_revision_comment_factory(
    comment: Any, event_timezone: str
) -> RevisionCommentData:
    return RevisionCommentData(
        id=comment.get("id"),
        internal=comment.get("internal"),
        system=comment.get("system"),
        text=comment.get("text"),
        created_dt=datetime_localize(
            datedict_to_tz_datetime(comment.get("created_dt")), event_timezone
        ),
        user=contribution_user_factory(comment.get("user", None)),
    )


def contribution_user_factory(user: Any) -> UserData | None:
    return (
        UserData(
            id=user.get("id"),
            first_name=user.get("first_name"),
            last_name=user.get("last_name"),
            affiliation=user.get("affiliation"),
            is_admin=user.get("is_admin"),
            is_system=user.get("is_system"),
        )
        if user
        else None
    )


def contribution_institutes_factory(
    institutes: list[dict], authors: list[PersonData]
) -> list[AffiliationData]:
    """Institutes of a contribution: the affiliations of its authors.

    PURR sends the institutes of the primary authors only, and for each of them
    both the linked affiliations and the free text of the affiliation as it is.
    The free text is not what the authors use when they have linked
    affiliations ("Paul Scherrer Institut" vs "Paul Scherrer Institute"), and
    "A; B" is the free text of an author with two affiliations: they would be
    institutes without authors (CAT#42, CAT#43). The institute of a coauthor is
    missing (CAT#41).

    The institutes are the affiliations of all the authors, the same used for
    the author pages and indexes. The data sent by PURR for the same institute
    (name spelling, city, country...) is kept when there is any; the names sent
    by PURR are split on ``;``. If no author has an affiliation, the institutes
    sent by PURR are used as they are.
    """
    purr: dict[str, AffiliationData] = {}

    for institute in institutes:
        data = event_affiliation_factory(institute)
        for name in (n.strip() for n in data.name.split(";")):
            if name:
                candidate = event_affiliation_factory({**institute, "name": name})
                purr.setdefault(candidate.id, candidate)

    result: dict[str, AffiliationData] = {}

    for author in authors:
        for name in sorted(author.affiliations) if author else []:
            name = name.strip()
            if name:
                institute_id = event_affiliation_factory({"name": name}).id
                result.setdefault(
                    institute_id,
                    purr.get(institute_id) or event_affiliation_factory({"name": name}),
                )

    return list(result.values()) or list(purr.values())


def name_papers_after_code(papers: EditableData | None, code: str | None) -> None:
    """Name the paper files ``{CODE}.pdf``, whatever the uploaded name.

    Indico names the paper after the code at upload time: if the code changes
    afterwards the file keeps the old one. The paper is always named after the
    contribution code, so that the site, the DOI landing page and the
    references use the same name (JACoW-org/MEOW#37). The uploaded name is
    kept in ``original_filename``.
    """
    if not papers or not code:
        return

    revisions = list(papers.all_revisions)
    if papers.latest_revision:
        revisions.append(papers.latest_revision)

    for revision in revisions:
        for file in revision.files:
            if file.file_type == FileData.FileType.paper and not file.original_filename:
                file.original_filename = file.filename
                file.filename = f"{code.strip().upper()}.pdf"


def contribution_file_factory(file: Any) -> FileData:
    file_type: int = (
        file.get("file_type", None).get("type") if file.get("file_type", None) else 0
    )

    return FileData(
        file_type=file_type,
        uuid=file.get("uuid"),
        md5sum=file.get("md5sum"),
        filename=file.get("filename"),
        content_type=file.get("content_type"),
        download_url=file.get("download_url"),
        external_download_url=file.get("external_download_url"),
    )


def contribution_tag_factory(tag: Any) -> TagData:
    return TagData(
        code=tag.get("code"),
        color=tag.get("color"),
        system=tag.get("system"),
        title=tag.get("title"),
    )


def contribution_field_factory(field: Any) -> ContributionFieldData:
    return ContributionFieldData(
        name=field.get("name"),
        value=field.get("value"),
    )

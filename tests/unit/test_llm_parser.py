"""Tests for the `LLM` base parser, driven through `OpenAIParser` with the LLM call mocked out."""

import copy
import hashlib
import logging
from unittest.mock import patch

import pytest

from circuit_maintenance_parser.errors import ParserError
from circuit_maintenance_parser.output import CircuitImpact, Impact, Status
from circuit_maintenance_parser.parser import LLM
from circuit_maintenance_parser.parsers.openai import OpenAIParser

# 2024-03-01T22:00:00Z / 2024-03-02T04:00:00Z and the backup window a week later.
MAIN_START = 1709330400
MAIN_END = 1709352000
BACKUP_START = 1709935200
BACKUP_END = 1709956800

# A response shaped like the JSON schema in `LLM._llm_question`.
GENERATED_JSON = {
    "start": "2024-03-01T22:00:00Z",
    "end": "2024-03-02T04:00:00+00:00",
    "account": "Example Customer",
    "summary": "Fiber repair on the Example route",
    "maintenance_id": "MNT-1234",
    "status": "Confirmed",
    "impact": "Outage",
    "circuit_ids": ["CID-0001", "CID-0002"],
    "backup_windows": [
        {"start": "2024-03-08T22:00:00Z", "end": "2024-03-09T04:00:00Z"},
        {"start": "2024-03-15T22:00:00Z"},
    ],
}


@pytest.fixture(name="parser")
def fixture_parser():
    """Return an `OpenAIParser`; tests that need a response patch `get_llm_response`."""
    return OpenAIParser()


def generated(**overrides):
    """Return a fresh copy of `GENERATED_JSON` with any field overridden."""
    data = copy.deepcopy(GENERATED_JSON)
    data.update(overrides)
    return data


def mock_llm(response):
    """Patch `OpenAIParser.get_llm_response` so no request leaves the test."""
    return patch.object(OpenAIParser, "get_llm_response", return_value=response)


def test_base_llm_requires_get_llm_response():
    """The base class leaves the LLM call to subclasses."""
    with pytest.raises(NotImplementedError):
        LLM().get_llm_response("content")


@pytest.mark.parametrize(
    "dictionary, string, expected",
    [
        ({"start": 1, "end": 2}, "end", "end"),
        ({"circuit_ids": []}, "circuit", "circuit_ids"),
        ({"maintenance_id": "X"}, "impact", None),
    ],
)
def test_get_key_with_string(dictionary, string, expected):
    """The first key containing the string is returned, or `None`."""
    assert LLM.get_key_with_string(dictionary, string) == expected


@pytest.mark.parametrize(
    "generated_json, expected",
    [
        ({"impact": "No impact expected"}, Impact.NO_IMPACT),
        ({"impact": "NO IMPACT"}, Impact.NO_IMPACT),
        ({"impact": "Partial"}, Impact.DEGRADED),
        ({"expected_impact": "partial loss of redundancy"}, Impact.DEGRADED),
        ({"impact": "outage"}, Impact.OUTAGE),
        ({"impact": "something unexpected"}, Impact.OUTAGE),
        ({"status": "confirmed"}, Impact.OUTAGE),
    ],
)
def test_get_impact(parser, generated_json, expected):
    """Impact keys are matched loosely and anything unrecognised, or missing, is an outage."""
    assert parser._get_impact(generated_json) == expected  # pylint: disable=protected-access


@pytest.mark.parametrize(
    "generated_json, expected_ids",
    [
        ({"circuit_ids": ["CID-0001", "CID-0002"]}, ["CID-0001", "CID-0002"]),
        ({"circuits": [{"circuit_id": "CID-0003"}, {"circuit": "CID-0004"}]}, ["CID-0003", "CID-0004"]),
        ({"circuit_ids": ["CID-0005", {"circuit_id": "CID-0006"}, 42, None]}, ["CID-0005", "CID-0006"]),
        ({"circuit_ids": []}, []),
    ],
)
def test_get_circuit_ids(parser, generated_json, expected_ids):
    """Circuit IDs may be strings or dicts; other entries are skipped, and every circuit gets the shared impact."""
    circuits = parser._get_circuit_ids(generated_json, Impact.DEGRADED)  # pylint: disable=protected-access

    assert circuits == [CircuitImpact(circuit_id=circuit_id, impact=Impact.DEGRADED) for circuit_id in expected_ids]


@pytest.mark.parametrize(
    "time_str, expected",
    [
        ("2024-03-01T22:00:00Z", MAIN_START),
        ("2024-03-01T22:00:00+00:00", MAIN_START),
        ("2024-03-01T16:00:00-06:00", MAIN_START),
        ("2024-03-02T04:00:00", None),
    ],
)
def test_convert_str_datetime_to_epoch(parser, time_str, expected):
    """ISO 8601 strings convert to UTC epoch seconds, honouring any offset."""
    epoch = parser._convert_str_datetime_to_epoch(time_str)  # pylint: disable=protected-access

    if expected is None:
        # A naive timestamp is read in the machine's local time zone, so only check that it parses.
        assert isinstance(epoch, int)
    else:
        assert epoch == expected


@pytest.mark.parametrize("time_str", ["next Tuesday", "", None])
def test_convert_str_datetime_to_epoch_error(parser, time_str, caplog):
    """Unparseable dates raise `ParserError` and are logged."""
    with caplog.at_level(logging.ERROR, logger="circuit_maintenance_parser.parser"):
        with pytest.raises(ParserError):
            parser._convert_str_datetime_to_epoch(time_str)  # pylint: disable=protected-access

    assert "Error parsing dates" in caplog.text


@pytest.mark.parametrize(
    "status, expected",
    [
        ("Confirmed", Status.CONFIRMED),
        ("RESCHEDULED", Status.RE_SCHEDULED),
        ("cancelled by provider", Status.CANCELLED),
        ("Ongoing", Status.IN_PROCESS),
        ("completed", Status.COMPLETED),
        ("tentative", Status.CONFIRMED),
    ],
)
def test_get_status(parser, status, expected):
    """Status text maps onto the `Status` enum, defaulting to CONFIRMED."""
    assert parser._get_status({"status": status}) == expected  # pylint: disable=protected-access


@pytest.mark.parametrize("account, expected", [("Example Customer", "Example Customer"), ("", "Not found")])
def test_get_account(parser, account, expected):
    """An empty account falls back to a placeholder."""
    assert parser._get_account({"account": account}) == expected  # pylint: disable=protected-access


def test_get_maintenance_id_uses_provided_id(parser):
    """A maintenance ID from the LLM is used as is."""
    maintenance_id = parser._get_maintenance_id(generated(), MAIN_START, MAIN_END)  # pylint: disable=protected-access

    assert maintenance_id == "MNT-1234"


@pytest.mark.parametrize(
    "generated_json",
    [
        generated(maintenance_id="N/A"),
        {key: value for key, value in GENERATED_JSON.items() if key != "maintenance_id"},
    ],
)
def test_get_maintenance_id_hashes_window_and_circuits(parser, generated_json):
    """Without a usable ID, the ID is a SHA-256 of the window and the circuit IDs."""
    expected = hashlib.sha256(f"{MAIN_START}{MAIN_END}_CID-0001-CID-0002".encode("utf-8")).hexdigest()

    maintenance_id = parser._get_maintenance_id(generated_json, MAIN_START, MAIN_END)  # pylint: disable=protected-access

    assert maintenance_id == expected


def test_parse_content(parser):
    """The main window and each complete backup window become maintenances; incomplete windows are skipped."""
    parser.tokens_used = 321
    circuits = [
        CircuitImpact(circuit_id="CID-0001", impact=Impact.OUTAGE),
        CircuitImpact(circuit_id="CID-0002", impact=Impact.OUTAGE),
    ]

    with mock_llm(generated()) as mock_get_llm_response:
        result = parser.parse_content("notification text")

    mock_get_llm_response.assert_called_once_with("notification text")
    assert result == [
        {
            "circuits": circuits,
            "start": MAIN_START,
            "end": MAIN_END,
            "summary": "Fiber repair on the Example route",
            "status": Status.CONFIRMED,
            "account": "Example Customer",
            "_llm_tokens_used": 321,
            "maintenance_id": "MNT-1234",
        },
        {
            "circuits": circuits,
            "start": BACKUP_START,
            "end": BACKUP_END,
            "summary": "Fiber repair on the Example route",
            "status": Status.CONFIRMED,
            "account": "Example Customer",
            "maintenance_id": "MNT-1234",
        },
    ]


def test_parse_content_hashes_backup_window_ids(parser):
    """Without a usable ID, the main and backup windows get distinct generated IDs."""
    with mock_llm(generated(maintenance_id="N/A")):
        result = parser.parse_content("notification text")

    main_id, backup_id = (maintenance["maintenance_id"] for maintenance in result)
    assert main_id == hashlib.sha256(f"{MAIN_START}{MAIN_END}_CID-0001-CID-0002".encode("utf-8")).hexdigest()
    assert backup_id == hashlib.sha256(f"{BACKUP_START}{BACKUP_END}_CID-0001-CID-0002".encode("utf-8")).hexdigest()


def test_parse_content_without_backup_windows(parser):
    """A response with no `backup_windows` key yields only the main maintenance."""
    response = generated(impact="No impact", status="Completed")
    del response["backup_windows"]

    with mock_llm(response):
        result = parser.parse_content("notification text")

    assert len(result) == 1
    assert result[0]["status"] == Status.COMPLETED
    assert {circuit.impact for circuit in result[0]["circuits"]} == {Impact.NO_IMPACT}


@pytest.mark.parametrize("response", [None, {}])
def test_parse_content_without_llm_response(parser, response):
    """No usable response from the LLM means no maintenances."""
    with mock_llm(response):
        assert not parser.parse_content("notification text")


def test_parse_content_bad_date(parser):
    """A date the LLM returns in an unparseable form raises `ParserError`."""
    with mock_llm(generated(start="sometime on Friday")):
        with pytest.raises(ParserError):
            parser.parse_content("notification text")


def test_parse_html_content(parser):
    """HTML is quoted-printable decoded and reduced to its text before it is sent to the LLM."""
    raw = b"<html><body><p>Maintenance for CID-0001 on 2024-03-01 at caf=C3=A9 site</p></body></html>"

    with mock_llm(generated()) as mock_get_llm_response:
        result = parser.parse(raw, "text/html")

    mock_get_llm_response.assert_called_once_with("Maintenance for CID-0001 on 2024-03-01 at café site")
    assert [maintenance["start"] for maintenance in result] == [MAIN_START, BACKUP_START]


def test_parse_plain_text_content(parser):
    """Plain text is decoded with `get_text_hook` before it is sent to the LLM."""
    with mock_llm(generated()) as mock_get_llm_response:
        result = parser.parse(b"Maintenance for CID-0001 at caf=C3=A9 site", "text/plain")

    mock_get_llm_response.assert_called_once_with("Maintenance for CID-0001 at café site")
    assert len(result) == 2


def test_parser_hook_ignores_other_content_types(parser):
    """Content types the LLM parser does not handle produce no maintenances and no LLM call."""
    with mock_llm(generated()) as mock_get_llm_response:
        assert not parser.parser_hook(b"\x00\x01", "application/octet-stream")

    mock_get_llm_response.assert_not_called()


@pytest.mark.parametrize(
    "raw, expected",
    [
        (b"caf=C3=A9 au lait, cr=C3=A8me br=C3=BBl=C3=A9e", "café au lait, crème brûlée"),
        (b"plain ascii", "plain ascii"),
        (b"", ""),
    ],
)
def test_get_text_hook(raw, expected):
    """Quoted-printable is decoded and the charset detected."""
    assert LLM.get_text_hook(raw) == expected


def test_get_text_hook_falls_back_to_latin1():
    """When no charset can be detected, the bytes are decoded as latin-1."""
    with patch("circuit_maintenance_parser.parser.from_bytes") as mock_from_bytes:
        mock_from_bytes.return_value.best.return_value = None
        assert LLM.get_text_hook(b"caf\xe9") == "café"


def test_get_text_hook_falls_back_to_utf8_on_error():
    """If decoding fails outright, the raw bytes are decoded as UTF-8 with replacement."""
    with patch("circuit_maintenance_parser.parser.from_bytes", side_effect=ValueError("bad bytes")):
        assert LLM.get_text_hook(b"caf\xc3\xa9 \xff") == "café �"


def test_llm_question_default(parser, monkeypatch):
    """Without overrides, the built-in question is used."""
    monkeypatch.delenv("PARSER_LLM_QUESTION_STR", raising=False)
    monkeypatch.delenv("PARSER_LLM_QUESTION_FILEPATH", raising=False)

    assert parser.llm_question == parser._llm_question  # pylint: disable=protected-access


def test_llm_question_from_env_string(parser, monkeypatch, tmp_path):
    """`PARSER_LLM_QUESTION_STR` wins over `PARSER_LLM_QUESTION_FILEPATH`."""
    question_file = tmp_path / "question.txt"
    question_file.write_text("question from file", encoding="utf-8")
    monkeypatch.setenv("PARSER_LLM_QUESTION_STR", "question from env")
    monkeypatch.setenv("PARSER_LLM_QUESTION_FILEPATH", str(question_file))

    assert parser.llm_question == "question from env"


def test_llm_question_from_file(parser, monkeypatch, tmp_path):
    """`PARSER_LLM_QUESTION_FILEPATH` points at a file holding the question."""
    question_file = tmp_path / "question.txt"
    question_file.write_text("question from file", encoding="utf-8")
    monkeypatch.delenv("PARSER_LLM_QUESTION_STR", raising=False)
    monkeypatch.setenv("PARSER_LLM_QUESTION_FILEPATH", str(question_file))

    assert parser.llm_question == "question from file"


def test_llm_question_unreadable_file(parser, monkeypatch, tmp_path, caplog):
    """An unreadable question file is logged and the built-in question is used."""
    missing_file = tmp_path / "missing.txt"
    monkeypatch.delenv("PARSER_LLM_QUESTION_STR", raising=False)
    monkeypatch.setenv("PARSER_LLM_QUESTION_FILEPATH", str(missing_file))

    with caplog.at_level(logging.WARNING, logger="circuit_maintenance_parser.parser"):
        question = parser.llm_question

    assert question == parser._llm_question  # pylint: disable=protected-access
    assert f"The file {missing_file} can't be read" in caplog.text


def test_tokens_used(parser):
    """`tokens_used` starts at zero and can be set."""
    assert parser.tokens_used == 0

    parser.tokens_used = 1500

    assert parser.tokens_used == 1500

"""CLI integration tests using Click's CliRunner."""

import json
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from foi_cli.cli import cli
from tests.conftest import (
    SAMPLE_AUTHORITIES_CSV,
    SAMPLE_FEED_EVENT,
    SAMPLE_FEED_EVENT_RESPONSE,
)


def _mock_search_feed(query, page=1):
    """Return sample data on page 1, empty on page 2."""
    if page == 1:
        return [SAMPLE_FEED_EVENT, SAMPLE_FEED_EVENT_RESPONSE]
    return []


@patch("foi_cli.cli.WDTKClient")
@patch("foi_cli.cli.Cache")
def test_search_json_output(mock_cache_cls, mock_client_cls):
    mock_client = MagicMock()
    mock_client.search_feed = _mock_search_feed
    mock_client._cache = None
    mock_client_cls.return_value = mock_client
    mock_cache_cls.return_value = MagicMock()

    runner = CliRunner()
    result = runner.invoke(cli, ["search", "ESEA hate crimes"])
    assert result.exit_code == 0, result.output

    data = json.loads(result.output)
    assert data["total_requests"] == 1
    assert data["total_events"] == 2
    assert data["requests"][0]["authority"] == "Northamptonshire Police"
    assert len(data["requests"][0]["events"]) == 2


@patch("foi_cli.cli.WDTKClient")
@patch("foi_cli.cli.Cache")
def test_search_summary_output(mock_cache_cls, mock_client_cls):
    mock_client = MagicMock()
    mock_client.search_feed = _mock_search_feed
    mock_client._cache = None
    mock_client_cls.return_value = mock_client
    mock_cache_cls.return_value = MagicMock()

    runner = CliRunner()
    result = runner.invoke(cli, ["search", "ESEA", "--format", "summary"])
    assert result.exit_code == 0
    assert "Found 1 requests" in result.output
    assert "Northamptonshire Police" in result.output


@patch("foi_cli.cli.WDTKClient")
@patch("foi_cli.cli.Cache")
def test_search_csv_output(mock_cache_cls, mock_client_cls):
    mock_client = MagicMock()
    mock_client.search_feed = _mock_search_feed
    mock_client._cache = None
    mock_client_cls.return_value = mock_client
    mock_cache_cls.return_value = MagicMock()

    runner = CliRunner()
    result = runner.invoke(cli, ["search", "ESEA", "--format", "csv"])
    assert result.exit_code == 0
    assert "title" in result.output  # CSV header
    assert "Northamptonshire Police" in result.output


@patch("foi_cli.cli.WDTKClient")
@patch("foi_cli.cli.Cache")
def test_search_with_status_filter(mock_cache_cls, mock_client_cls):
    mock_client = MagicMock()
    mock_client.search_feed = MagicMock(side_effect=_mock_search_feed)
    mock_client._cache = None
    mock_client_cls.return_value = mock_client
    mock_cache_cls.return_value = MagicMock()

    runner = CliRunner()
    result = runner.invoke(cli, ["search", "ESEA", "--status", "successful"])
    assert result.exit_code == 0
    call_args = mock_client.search_feed.call_args_list[0]
    assert "latest_status:successful" in call_args[0][0]


@patch("foi_cli.cli.WDTKClient")
@patch("foi_cli.cli.Cache")
def test_authorities_search_keeps_quoted_fields_whole(mock_cache_cls, mock_client_cls):
    mock_client = MagicMock()
    mock_client.all_authorities_csv.return_value = SAMPLE_AUTHORITIES_CSV
    mock_client_cls.return_value = mock_client
    mock_cache_cls.return_value = MagicMock()

    runner = CliRunner()
    result = runner.invoke(cli, ["authorities", "--search", "police"])
    assert result.exit_code == 0, result.output

    data = json.loads(result.output)
    assert data == [
        {
            "Internal ID": "29",
            "Name": "Metropolitan Police Service (MPS)",
            "Short name": "The Met",
            "URL name": "the_met",
            "Tags": "police",
            "Home page": "https://www.met.police.uk/",
            "Publication scheme": "",
            "Disclosure log": "",
            "Notes": "Police service for Greater London,\nexcept the City of London.",
            "Created at": "2008-02-25 15:43:54 +0000",
            "Updated at": "2026-11-26 04:09:39 +0000",
            "Version": "23",
        },
    ]


@patch("foi_cli.cli.WDTKClient")
@patch("foi_cli.cli.Cache")
def test_authorities_search_matches_names_only(mock_cache_cls, mock_client_cls):
    # Liverpool's notes mention Merseyside Police, but its name does not.
    mock_client = MagicMock()
    mock_client.all_authorities_csv.return_value = SAMPLE_AUTHORITIES_CSV
    mock_client_cls.return_value = mock_client
    mock_cache_cls.return_value = MagicMock()

    runner = CliRunner()
    result = runner.invoke(cli, ["authorities", "--search", "police"])
    assert result.exit_code == 0, result.output

    names = [row["Name"] for row in json.loads(result.output)]
    assert names == ["Metropolitan Police Service (MPS)"]

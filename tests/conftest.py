"""Shared test fixtures."""

import json

import pytest

SAMPLE_FEED_EVENT = {
    "id": 12345,
    "event_type": "sent",
    "created_at": "2025-06-05T02:16:22+01:00",
    "described_state": "waiting_response",
    "calculated_state": "waiting_response",
    "last_described_at": "2025-06-05T02:16:22+01:00",
    "display_status": "Awaiting response.",
    "snippet": "Dear FOI Officer, I would like to request...",
    "incoming_message_id": None,
    "outgoing_message_id": 101,
    "comment_id": None,
    "info_request": {
        "id": 999,
        "url_title": "east_and_southeast_asian_esea_ha_63",
        "title": "East and Southeast Asian (ESEA) Hate Crimes/Incidents Data 2020-25",
        "created_at": "2025-06-05T02:16:22+01:00",
        "updated_at": "2025-12-09T10:30:00+00:00",
        "described_state": "successful",
        "display_status": "Successful.",
        "awaiting_description": False,
        "prominence": "normal",
        "law_used": "foi",
        "tags": [],
    },
    "public_body": {
        "id": 50,
        "url_name": "northamptonshire_police",
        "name": "Northamptonshire Police",
        "short_name": "",
        "created_at": "2010-01-01T00:00:00+00:00",
        "updated_at": "2020-01-01T00:00:00+00:00",
        "home_page": "https://www.northants.police.uk",
        "notes": "",
        "publication_scheme": "",
        "disclosure_log": "",
        "tags": [],
        "info": {
            "requests_count": 500,
            "requests_successful_count": 200,
            "requests_not_held_count": 50,
            "requests_overdue_count": 10,
            "requests_visible_classified_count": 450,
        },
    },
    "user": {
        "id": 77,
        "url_name": "a_wong",
        "name": "A Wong",
        "ban_text": "",
        "about_me": "",
    },
}

SAMPLE_FEED_EVENT_RESPONSE = {
    **SAMPLE_FEED_EVENT,
    "id": 12346,
    "event_type": "response",
    "created_at": "2025-12-09T10:30:00+00:00",
    "described_state": "successful",
    "calculated_state": "successful",
    "display_status": "Successful.",
    "snippet": "Good morning RE: FREEDOM OF INFORMATION ACT 2000...",
    "incoming_message_id": 201,
    "outgoing_message_id": None,
}

# Shaped like /body/all-authorities.csv: the Notes field is quoted and holds
# commas and line breaks.
SAMPLE_AUTHORITIES_CSV = (
    "Internal ID,Name,Short name,URL name,Tags,Home page,Publication scheme,"
    "Disclosure log,Notes,Created at,Updated at,Version\n"
    "3,Liverpool City Council,,liverpool_city_council,local_council,"
    'https://www.liverpool.gov.uk/,,,"Runs schools, roads and libraries.\n'
    'Works with Merseyside Police, the fire service and the NHS.",'
    "2008-02-25 15:43:54 +0000,2026-11-28 04:11:41 +0000,5\n"
    "29,Metropolitan Police Service (MPS),The Met,the_met,police,"
    'https://www.met.police.uk/,,,"Police service for Greater London,\n'
    'except the City of London.",'
    "2008-02-25 15:43:54 +0000,2026-11-26 04:09:39 +0000,23\n"
    "113,Manchester City Council,,manchester_city_council,local_council,"
    'https://www.manchester.gov.uk/,,,"Runs schools, roads and libraries.",'
    "2008-03-03 18:42:05 +0000,2026-11-28 04:11:41 +0000,15\n"
)


@pytest.fixture
def sample_event():
    return SAMPLE_FEED_EVENT.copy()


@pytest.fixture
def sample_event_response():
    return SAMPLE_FEED_EVENT_RESPONSE.copy()


@pytest.fixture
def sample_feed_page(sample_event, sample_event_response):
    return [sample_event, sample_event_response]


@pytest.fixture
def sample_feed_page_json(sample_feed_page):
    return json.dumps(sample_feed_page)

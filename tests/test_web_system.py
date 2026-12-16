import time
import uuid
from datetime import datetime
from pathlib import Path

import pytest

from explainer_client import ExplainerClient, ExplainerClientError
from conftest import DEMO_PPTX, TEST_POLL_INTERVAL_SECONDS, requires_api_key, wait_for

PROCESSING_TIMEOUT_SECONDS = 120
EXPECTED_SLIDES = [1, 2, 4]


def test_upload_returns_uid(api: ExplainerClient):
    uid = api.upload(DEMO_PPTX)

    assert uuid.UUID(uid)


def test_upload_creates_file_with_uid_and_timestamp(api: ExplainerClient, data_dir: Path):
    uid = api.upload(DEMO_PPTX)

    uploads = list((data_dir / "uploads").iterdir())
    assert len(uploads) == 1
    file_uid, timestamp, original_name = uploads[0].name.split("_", 2)
    assert file_uid == uid
    assert datetime.strptime(timestamp, "%Y%m%dT%H%M%S")
    assert original_name == DEMO_PPTX.name


def test_upload_rejects_non_pptx(api: ExplainerClient, tmp_path: Path):
    text_file = tmp_path / "notes.txt"
    text_file.write_text("not a presentation")

    with pytest.raises(ExplainerClientError) as error:
        api.upload(text_file)

    assert error.value.status_code == 400


def test_status_is_pending_right_after_upload(api: ExplainerClient):
    uid = api.upload(DEMO_PPTX)

    status = api.status(uid)

    assert status.is_pending()
    assert not status.is_done()
    assert status.filename == DEMO_PPTX.name
    assert isinstance(status.timestamp, datetime)
    assert status.explanation is None


@pytest.mark.parametrize("uid", ["not-a-real-uid", str(uuid.uuid4())])
def test_status_of_unknown_uid_raises(api: ExplainerClient, uid: str):
    with pytest.raises(ExplainerClientError) as error:
        api.status(uid)

    assert error.value.status_code == 404


@requires_api_key
def test_full_flow_upload_until_done(api: ExplainerClient, explainer_service):
    uid = api.upload(DEMO_PPTX)

    assert wait_for(lambda: api.status(uid).is_done(), PROCESSING_TIMEOUT_SECONDS)
    status = api.status(uid)
    assert [slide["slide"] for slide in status.explanation] == EXPECTED_SLIDES
    assert all(slide["explanation"] for slide in status.explanation)


@requires_api_key
def test_explainer_only_processes_new_files(api: ExplainerClient, explainer_service, data_dir: Path):
    uid = api.upload(DEMO_PPTX)
    output_path = data_dir / "outputs" / f"{uid}.json"
    assert wait_for(output_path.is_file, PROCESSING_TIMEOUT_SECONDS)
    first_write_time = output_path.stat().st_mtime

    time.sleep(TEST_POLL_INTERVAL_SECONDS * 3)

    assert output_path.stat().st_mtime == first_write_time
    assert len(list((data_dir / "outputs").iterdir())) == 1

import asyncio
import logging
import time
from pathlib import Path

from explainer.config import (
    OUTPUT_SUFFIX,
    OUTPUTS_DIR,
    POLL_INTERVAL_SECONDS,
    UPLOAD_NAME_SEPARATOR,
    UPLOAD_SUFFIX,
    UPLOADS_DIR,
)
from explainer.explainer import explain_presentation

logger = logging.getLogger("explainer.service")

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def run_forever() -> None:
    UPLOADS_DIR.mkdir(exist_ok=True)
    OUTPUTS_DIR.mkdir(exist_ok=True)
    failed_uids: set[str] = set()
    logger.info("Explainer started, watching %s every %d seconds", UPLOADS_DIR, POLL_INTERVAL_SECONDS)

    while True:
        _process_pending_uploads(failed_uids)
        time.sleep(POLL_INTERVAL_SECONDS)


def _process_pending_uploads(failed_uids: set[str]) -> None:
    for upload_path in _find_pending_uploads(failed_uids):
        try:
            _process_upload(upload_path)
        except Exception as error:
            uid = _uid_of(upload_path)
            failed_uids.add(uid)
            logger.error("Upload %s failed and will be skipped: %s", uid, error)


def _find_pending_uploads(failed_uids: set[str]) -> list[Path]:
    return [
        path
        for path in sorted(UPLOADS_DIR.glob(f"*{UPLOAD_SUFFIX}"))
        if _uid_of(path) not in failed_uids and not _output_path(_uid_of(path)).exists()
    ]


def _process_upload(upload_path: Path) -> None:
    uid, timestamp, original_name = upload_path.name.split(UPLOAD_NAME_SEPARATOR, 2)
    output_path = _output_path(uid)
    logger.info("Processing upload %s (%s, uploaded %s)", uid, original_name, timestamp)

    start = time.monotonic()
    asyncio.run(explain_presentation(upload_path, output_path))
    logger.info("Finished upload %s in %.1f s -> %s", uid, time.monotonic() - start, output_path.name)


def _uid_of(upload_path: Path) -> str:
    return upload_path.name.split(UPLOAD_NAME_SEPARATOR, 1)[0]


def _output_path(uid: str) -> Path:
    return OUTPUTS_DIR / f"{uid}{OUTPUT_SUFFIX}"


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format=LOG_FORMAT)
    logging.getLogger("explainer").setLevel(logging.INFO)
    try:
        run_forever()
    except KeyboardInterrupt:
        logger.info("Explainer stopped")


if __name__ == "__main__":
    main()

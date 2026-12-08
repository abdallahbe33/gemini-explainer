"""Command line interface for the Gemini explainer.

Usage:
    python -m explainer.main path/to/presentation.pptx [-o output.json] [-v]
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from explainer.explainer import explain_presentation

logger = logging.getLogger(__name__)

PPTX_SUFFIX = ".pptx"
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def _build_parser() -> argparse.ArgumentParser:
    """Create the parser for the command line arguments."""
    parser = argparse.ArgumentParser(description="Explain PowerPoint slides using Gemini.")
    parser.add_argument("pptx_path", type=Path, help="Path of the .pptx file to explain")
    parser.add_argument(
        "-o", "--output", type=Path,
        help="Output JSON path (default: next to the presentation)",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Show detailed logs")
    return parser


def _configure_logging(verbose: bool) -> None:
    """Show this project's logs; show third-party library logs only when verbose."""
    logging.basicConfig(level=logging.DEBUG if verbose else logging.WARNING, format=LOG_FORMAT)
    logging.getLogger("explainer").setLevel(logging.DEBUG if verbose else logging.INFO)


def main(argv: list[str] | None = None) -> int:
    """Explain a PowerPoint presentation and save the results as JSON.

    Returns the process exit code: 0 on success, 1 on failure.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    if not args.pptx_path.is_file():
        parser.error(f"File not found: {args.pptx_path}")
    if args.pptx_path.suffix.lower() != PPTX_SUFFIX:
        parser.error(f"Input must be a {PPTX_SUFFIX} file")

    _configure_logging(args.verbose)

    try:
        output_path = asyncio.run(explain_presentation(args.pptx_path, args.output))
    except Exception as error:
        logger.error("Failed to explain %s: %s", args.pptx_path, error)
        return 1

    print(f"Explanations saved to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

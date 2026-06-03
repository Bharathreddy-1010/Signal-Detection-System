"""CLI and serverless entry point for the mass hiring signal detector."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from signals.detector import detect_from_items, detect_signals
from signals.fetcher import load_fixture_items


def _companies_from_args(args: argparse.Namespace) -> list[str]:
    companies = list(args.companies or [])
    if args.input_file:
        lines = Path(args.input_file).read_text(encoding="utf-8").splitlines()
        companies.extend(line.strip() for line in lines if line.strip())
    return companies


def run_detector(args: argparse.Namespace) -> list[dict[str, Any]]:
    if args.fixture:
        records = detect_from_items(load_fixture_items(args.fixture), args.per_company_limit)
    else:
        companies = _companies_from_args(args)
        if not companies:
            raise SystemExit("Provide company names as arguments or with --input-file.")
        records = detect_signals(
            companies,
            rss_limit=args.rss_limit,
            per_company_limit=args.per_company_limit,
            enrich_articles=args.enrich_articles,
        )
    return [record.to_dict() for record in records]


def lambda_handler(event: dict[str, Any], context: Any = None) -> dict[str, Any]:
    companies = event.get("companies") or []
    if isinstance(companies, str):
        companies = [companies]
    records = detect_signals(
        companies,
        rss_limit=int(event.get("rss_limit", 8)),
        per_company_limit=int(event.get("per_company_limit", 3)),
        enrich_articles=bool(event.get("enrich_articles", False)),
    )
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps([record.to_dict() for record in records], indent=2),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Detect public mass hiring signals.")
    parser.add_argument("companies", nargs="*", help="Company names to search for.")
    parser.add_argument("--input-file", help="Text file with one company per line.")
    parser.add_argument("--output", default="signals_output.json", help="JSON output path.")
    parser.add_argument("--rss-limit", type=int, default=8, help="RSS items to inspect per company.")
    parser.add_argument(
        "--per-company-limit",
        type=int,
        default=3,
        help="Maximum records retained per company.",
    )
    parser.add_argument(
        "--enrich-articles",
        action="store_true",
        help="Fetch article pages in addition to RSS titles/descriptions.",
    )
    parser.add_argument(
        "--fixture",
        help="Use a local fixture JSON file instead of live public fetching.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    output = run_detector(args)
    output_path = Path(args.output)
    output_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))
    print(f"\nWrote {len(output)} signal records to {output_path}")


if __name__ == "__main__":
    main()

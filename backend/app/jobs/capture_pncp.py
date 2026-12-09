"""Run the official PNCP publication capture from a scheduled worker."""
import argparse
import json
from datetime import date

from app.api.routes import capture_pncp
from app.collectors import pncp
from app.db.database import SessionLocal, check_schema_revision


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('busca', 'varredura'), default='busca')
    parser.add_argument('--days', type=int, default=2)
    parser.add_argument('--max-pages', type=int, default=2)
    parser.add_argument('--page-budget', type=int, default=60)
    parser.add_argument('--time-budget-seconds', type=int, default=540)
    parser.add_argument('--term-group', type=int, choices=(0, 1), default=None,
                        help='Search one half of the terms; default alternates daily')
    parser.add_argument('--probe', action='store_true', help='Read PNCP only; no database access or writes')
    args = parser.parse_args(argv)
    if (not 1 <= args.days <= 30 or not 1 <= args.max_pages <= 60
            or not 6 <= args.page_budget <= 120 or not 30 <= args.time_budget_seconds <= 900):
        parser.error('days must be 1..30, max-pages 1..60, page-budget 6..120 '
                     'and time-budget-seconds 30..900')
    if args.probe:
        from app.collectors.pncp import scan_publications
        result = scan_publications(days=args.days, max_pages=args.max_pages,
                                   page_budget=args.page_budget,
                                   time_budget_seconds=args.time_budget_seconds)
        print(json.dumps({key: result[key] for key in (
            'pages_read', 'records_read', 'total_available', 'coverage_complete', 'date_from', 'date_to'
        )} | {'database_written': False, 'errors_count': len(result['errors'])}), flush=True)
        if not result['coverage_complete']:
            raise SystemExit(2 if result['pages_read'] else 1)
        return
    check_schema_revision()
    term_group = args.term_group if args.term_group is not None else pncp.scheduled_term_group(date.today())
    with SessionLocal() as db:
        result = capture_pncp(
            mode=args.mode, only_open=True, include_review=True,
            max_pages=args.max_pages, days=args.days, page_budget=args.page_budget,
            time_budget_seconds=args.time_budget_seconds,
            term_group=term_group if args.mode == 'busca' else None, db=db,
        )
    print(json.dumps({key: result[key] for key in (
        "run_id", "status", "pages_read", "created", "updated", "proven", "elapsed_seconds",
        "term_group", "term_count",
    )}), flush=True)
    # A scheduler must observe partial coverage as a non-successful run.
    if result['status'] != 'completed':
        raise SystemExit(2 if result['status'] == 'partial' else 1)


if __name__ == "__main__":
    main()

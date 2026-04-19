#!/usr/bin/env python3.11
"""
SEC Filing Download Script
Uses sec-edgar-downloader to download 10-K/10-Q/8-K/DEF 14A/20-F/6-K filings from SEC EDGAR.
Auto-cleans HTML tags and binary data after download.

Default output to: <project_root>/investment-research/{TICKER}/tmp/sec_filings/

Workflow B (Weekly News Summary) commonly downloads 8-K filings inside a
specific date window — use --after / --before for that.
"""
import argparse
import os
import sys
from pathlib import Path


def get_default_output_dir(ticker: str, project_root: str = None) -> str:
    """Default: <project_root>/investment-research/{TICKER}/tmp/sec_filings"""
    root = Path(project_root) if project_root else Path.cwd()
    return str(root / "investment-research" / ticker / "tmp" / "sec_filings")

try:
    from sec_edgar_downloader import Downloader
except ImportError:
    print("Error: Please install sec-edgar-downloader first")
    print("Run: pip install sec-edgar-downloader")
    sys.exit(1)

try:
    from clean_sec_filing import clean_sec_filing
except ImportError:
    script_dir = Path(__file__).parent
    sys.path.insert(0, str(script_dir))
    from clean_sec_filing import clean_sec_filing


def download_filings(
    ticker: str,
    filing_type: str = "10-K",
    limit: int = 1,
    output_dir: str = None,
    auto_clean: bool = True,
    project_root: str = None,
    after: str = None,
    before: str = None,
) -> list[Path]:
    """
    Download SEC filings.

    Args:
        ticker: Stock ticker (e.g., AAPL, MSFT)
        filing_type: Filing type (10-K, 10-Q, 8-K, DEF 14A, 20-F, 6-K)
        limit: Maximum number of filings to download
        output_dir: Output directory (default: <project_root>/investment-research/{TICKER}/tmp/sec_filings)
        auto_clean: Whether to auto-clean HTML and binary data (default True)
        project_root: Explicit project root directory (defaults to cwd)
        after: Only filings filed on or after this date (YYYY-MM-DD)
        before: Only filings filed on or before this date (YYYY-MM-DD)

    Returns:
        List of downloaded file paths (cleaned if auto_clean=True).
    """
    if output_dir is None:
        output_dir = get_default_output_dir(ticker, project_root)

    company_name = os.getenv("SEC_EDGAR_COMPANY_NAME", "InvestmentResearch")
    email = os.getenv("SEC_EDGAR_EMAIL", "research@example.com")

    print(f"Downloading {ticker} {filing_type} filings...")
    if after or before:
        print(f"Date window: after={after or '(none)'} before={before or '(none)'}")
    print(f"SEC EDGAR identity: {company_name} <{email}>")

    dl = Downloader(company_name, email, output_dir)

    # sec-edgar-downloader supports after / before kwargs since 5.x
    get_kwargs = {"limit": limit}
    if after:
        get_kwargs["after"] = after
    if before:
        get_kwargs["before"] = before
    dl.get(filing_type, ticker, **get_kwargs)

    # sec-edgar-downloader uses a sanitized form name in the directory layout
    # (e.g. "DEF 14A" → "DEF 14A"). Match the original.
    filing_dir = Path(output_dir) / "sec-edgar-filings" / ticker / filing_type

    if not filing_dir.exists():
        print(f"Warning: Downloaded file directory not found {filing_dir}")
        return []

    raw_files = list(filing_dir.glob("**/full-submission.txt"))
    if not raw_files:
        raw_files = list(filing_dir.glob("**/*.txt"))

    print(f"Successfully downloaded {len(raw_files)} files")

    if auto_clean and raw_files:
        print("\nCleaning files...")
        cleaned_files = []
        for raw_file in raw_files:
            try:
                cleaned_path = raw_file.parent / "cleaned.txt"
                clean_sec_filing(str(raw_file), str(cleaned_path))
                cleaned_files.append(cleaned_path)
            except Exception as e:
                print(f"Cleaning failed {raw_file}: {e}")
                cleaned_files.append(raw_file)
        return cleaned_files

    return raw_files


def main():
    parser = argparse.ArgumentParser(
        description="Download SEC filings (10-K/10-Q/8-K/etc.); auto-clean HTML and binary data."
    )
    parser.add_argument(
        "--ticker",
        required=True,
        help="Stock ticker (e.g., AAPL, MSFT, GOOGL)",
    )
    parser.add_argument(
        "--type",
        default="10-K",
        choices=["10-K", "10-Q", "8-K", "DEF 14A", "20-F", "6-K"],
        help="Filing type (default: 10-K)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Maximum number of filings to download (default: 1)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output directory (default: <project_root>/investment-research/{TICKER}/tmp/sec_filings)",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Don't auto-clean files (keep original HTML and binary data)",
    )
    parser.add_argument(
        "--project-root",
        default=None,
        help="Project root directory for default output path (default: current working directory)",
    )
    parser.add_argument(
        "--after",
        default=None,
        help="Only download filings filed on or after this date (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--before",
        default=None,
        help="Only download filings filed on or before this date (YYYY-MM-DD).",
    )

    args = parser.parse_args()

    files = download_filings(
        ticker=args.ticker,
        filing_type=args.type,
        limit=args.limit,
        output_dir=args.output,
        auto_clean=not args.no_clean,
        project_root=args.project_root,
        after=args.after,
        before=args.before,
    )

    if files:
        print("\nOutput files:")
        for f in files:
            print(f"  - {f}")
    else:
        print("\nNo files found")
        sys.exit(1)


if __name__ == "__main__":
    main()

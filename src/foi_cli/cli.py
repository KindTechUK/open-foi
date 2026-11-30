"""CLI entry point for open-foi."""

import csv
import io
import logging
import sys

import click

from foi_cli.cache import Cache
from foi_cli.client import WDTKClient, WDTKError
from foi_cli.config import load_config
from foi_cli.output import (
    detect_format_from_path,
    format_authorities_csv,
    format_authorities_json,
    format_csv,
    format_json,
    format_summary,
    write_output,
)
from foi_cli.search import build_query, search_all


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable debug logging.")
@click.pass_context
def cli(ctx, verbose):
    """FOI CLI — search Freedom of Information requests on WhatDoTheyKnow."""
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
        stream=sys.stderr,
    )
    ctx.ensure_object(dict)
    config = load_config()
    cache = Cache() if config.cache.enabled else None
    ctx.obj["config"] = config
    ctx.obj["cache"] = cache
    ctx.obj["client"] = WDTKClient(config=config, cache=cache)


@cli.command()
@click.argument("query")
@click.option("--status", default=None, help="Filter by latest_status (e.g., successful, rejected).")
@click.option("--authority", default=None, help="Filter by authority url_name.")
@click.option("--user", default=None, help="Filter by requester url_name.")
@click.option("--filetype", default=None, help="Filter by attachment type (e.g., pdf, xlsx).")
@click.option("--tag", default=None, help="Filter by request tag.")
@click.option("--max-pages", default=20, type=int, help="Max feed pages to fetch (default: 20).")
@click.option("--format", "fmt", type=click.Choice(["json", "summary", "csv"]), default=None, help="Output format.")
@click.option("--output", "output_path", default=None, help="Write to file (format from extension).")
@click.option("--no-cache", is_flag=True, help="Bypass cache for this request.")
@click.pass_context
def search(ctx, query, status, authority, user, filetype, tag, max_pages, fmt, output_path, no_cache):
    """Search FOI requests on WhatDoTheyKnow.

    Each result includes the request URL — open it in your browser to read
    the full correspondence and download any attachments.
    """
    client: WDTKClient = ctx.obj["client"]
    if no_cache:
        client._cache = None

    full_query = build_query(query, status=status, authority=authority, user=user, filetype=filetype, tag=tag)

    try:
        result = search_all(client, full_query, max_pages=max_pages)
    except WDTKError as e:
        raise click.ClickException(str(e))

    if output_path and fmt is None:
        fmt = detect_format_from_path(output_path)
    fmt = fmt or "json"

    if fmt == "json":
        content = format_json(result)
    elif fmt == "summary":
        content = format_summary(result)
    elif fmt == "csv":
        content = format_csv(result)
    else:
        content = format_json(result)

    write_output(content, output_path)


@cli.command()
@click.option("--search", "search_term", default=None, help="Search authorities by name.")
@click.option("--format", "fmt", type=click.Choice(["json", "csv"]), default=None, help="Output format.")
@click.option("--output", "output_path", default=None, help="Write to file.")
@click.pass_context
def authorities(ctx, search_term, fmt, output_path):
    """List or search public authorities."""
    client: WDTKClient = ctx.obj["client"]

    try:
        csv_text = client.all_authorities_csv()
    except WDTKError as e:
        raise click.ClickException(str(e))

    if search_term:
        csv_text = _filter_authorities(csv_text, search_term)

    if output_path and fmt is None:
        fmt = detect_format_from_path(output_path)
    fmt = fmt or "json"

    if fmt == "json":
        content = format_authorities_json(csv_text)
    else:
        content = format_authorities_csv(csv_text)

    write_output(content, output_path)


NAME_COLUMNS = ("Name", "Short name")


def _filter_authorities(csv_text: str, search_term: str) -> str:
    """Keep the header and each authority with search_term in its name.

    The name and the short name are searched, not the notes or tags. Parse
    the CSV rather than split it into lines: quoted fields such as Notes can
    hold commas and line breaks.
    """
    rows = csv.reader(io.StringIO(csv_text))
    header = next(rows, None)
    if header is None:
        return csv_text
    columns = [i for i, column in enumerate(header) if column in NAME_COLUMNS]
    term = search_term.lower()
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(
        row for row in rows if any(i < len(row) and term in row[i].lower() for i in columns)
    )
    return buf.getvalue()


@cli.group(invoke_without_command=True)
@click.pass_context
def cache(ctx):
    """Manage the local cache."""
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cache.command("clear")
@click.pass_context
def cache_clear(ctx):
    """Clear all cached data."""
    c: Cache | None = ctx.obj["cache"]
    if c is None:
        click.echo("Cache is disabled.")
        return
    count = c.clear()
    click.echo(f"Cleared {count} cached entries.")


@cache.command("stats")
@click.pass_context
def cache_stats(ctx):
    """Show cache statistics."""
    c: Cache | None = ctx.obj["cache"]
    if c is None:
        click.echo("Cache is disabled.")
        return
    import json
    stats = c.stats()
    click.echo(json.dumps(stats, indent=2))

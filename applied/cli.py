"""CLI entry point for applied."""

from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from . import config, db, scraper, storage, summarizer

console = Console()

VALID_STATUSES = ["applied", "interviewing", "rejected", "offer"]


@click.group()
@click.pass_context
def main(ctx):
    """Track your job applications."""
    db.init_db()
    ctx.ensure_object(dict)


@main.result_callback()
@click.pass_context
def print_quote(ctx, result):
    """Print a philosophical quote after each command."""
    if not config.get("quotes", True):
        return
    quote = summarizer.get_philosophical_quote()
    if quote:
        console.print()
        console.print(f"[dim italic]{quote}[/dim italic]")


@main.command()
@click.argument("url", required=False)
@click.option("--employer", "-e", help="Employer name")
@click.option("--title", "-t", help="Job title")
@click.option("--resume", "-r", type=click.Path(exists=True), help="Path to resume file")
@click.option("--cover", "-c", type=click.Path(exists=True), help="Path to cover letter")
def add(url: str | None, employer: str | None, title: str | None, resume: str | None, cover: str | None):
    """Add a new job application."""
    if not url and not employer:
        console.print("[red]Provide a URL or at least --employer.[/red]")
        raise SystemExit(1)

    raw_content = None
    auto_employer = None
    auto_title = None
    summary_text = None

    if url:
        console.print(f"[blue]Fetching job posting from {url}...[/blue]")
        try:
            raw_content = scraper.fetch_job_page(url)
        except Exception as e:
            console.print(f"[yellow]Warning: Could not fetch page: {e}[/yellow]")

        if raw_content:
            console.print("[blue]Analyzing job posting with Ollama...[/blue]")
            job_summary = summarizer.summarize_job(raw_content)
            auto_employer = job_summary.employer
            auto_title = job_summary.title
            summary_text = job_summary.summary

            if not any([auto_employer, auto_title, summary_text]):
                console.print("[yellow]Note: Ollama summarization unavailable or returned no results[/yellow]")

    # Use provided values, fall back to auto-detected
    final_employer = employer or auto_employer
    final_title = title or auto_title

    # Store files
    resume_path = None
    resume_name = None
    cover_path = None
    cover_name = None

    if resume:
        try:
            resume_path = storage.store_file(resume)
            resume_name = Path(resume).name
            console.print(f"[green]Stored resume[/green]")
        except Exception as e:
            console.print(f"[red]Error storing resume: {e}[/red]")

    if cover:
        try:
            cover_path = storage.store_file(cover)
            cover_name = Path(cover).name
            console.print(f"[green]Stored cover letter[/green]")
        except Exception as e:
            console.print(f"[red]Error storing cover letter: {e}[/red]")

    # Add to database
    app_id = db.add_application(
        url=url or "",
        employer=final_employer,
        title=final_title,
        summary=summary_text,
        raw_content=raw_content,
        resume_path=resume_path,
        resume_name=resume_name,
        cover_letter_path=cover_path,
        cover_letter_name=cover_name,
    )

    console.print(f"\n[green]Added application #{app_id}[/green]")
    if final_employer:
        console.print(f"  Employer: {final_employer}")
    if final_title:
        console.print(f"  Title: {final_title}")


@main.command("list")
def list_apps():
    """List all job applications."""
    apps = db.get_all_applications()

    if not apps:
        console.print("[yellow]No applications found.[/yellow]")
        return

    table = Table(show_header=True, header_style="bold")
    table.add_column("ID", style="dim", width=4)
    table.add_column("Date", width=10)
    table.add_column("Employer", width=20)
    table.add_column("Title", width=20)
    table.add_column("Status", width=12)
    table.add_column("Resume", width=15)
    table.add_column("Cover", width=15)

    status_colors = {
        "applied": "blue",
        "interviewing": "yellow",
        "rejected": "red",
        "offer": "green",
    }

    for app in apps:
        date_str = app["applied_date"][:10] if app["applied_date"] else ""
        employer = app["employer"] or "[dim]Unknown[/dim]"
        title = app["title"] or "[dim]Unknown[/dim]"
        status = app["status"] or "applied"
        color = status_colors.get(status, "white")
        resume = app["resume_name"] or ("-" if not app["resume_path"] else "[dim]unnamed[/dim]")
        cover = app["cover_letter_name"] or ("-" if not app["cover_letter_path"] else "[dim]unnamed[/dim]")

        table.add_row(
            str(app["id"]),
            date_str,
            employer,
            title,
            f"[{color}]{status}[/{color}]",
            resume,
            cover,
        )

    console.print(table)


@main.command()
@click.argument("app_id", type=int)
@click.option("-v", "--verbose", is_flag=True, help="Show job posting preview")
def show(app_id: int, verbose: bool):
    """Show details of an application."""
    app = db.get_application(app_id)

    if not app:
        console.print(f"[red]Application #{app_id} not found.[/red]")
        raise SystemExit(1)

    console.print(f"\n[bold]Application #{app['id']}[/bold]")
    console.print(f"  URL: {app['url']}")
    console.print(f"  Employer: {app['employer'] or 'Unknown'}")
    console.print(f"  Title: {app['title'] or 'Unknown'}")
    console.print(f"  Status: {app['status']}")
    console.print(f"  Applied: {app['applied_date']}")
    console.print(f"  Updated: {app['updated_date']}")

    if app["resume_path"]:
        name = app["resume_name"] or "stored"
        console.print(f"  Resume: [green]{name}[/green]")
    if app["cover_letter_path"]:
        name = app["cover_letter_name"] or "stored"
        console.print(f"  Cover Letter: [green]{name}[/green]")

    if app["summary"]:
        console.print(f"\n[bold]Summary:[/bold]")
        console.print(f"  {app['summary']}")

    if verbose and app["raw_content"]:
        console.print(f"\n[bold]Job Posting Preview:[/bold]")
        preview = app["raw_content"][:500]
        if len(app["raw_content"]) > 500:
            preview += "..."
        console.print(f"  {preview}")


@main.command()
@click.argument("app_id", type=int)
@click.argument("status", type=click.Choice(VALID_STATUSES))
def status(app_id: int, status: str):
    """Update the status of an application."""
    if db.update_status(app_id, status):
        console.print(f"[green]Updated application #{app_id} to '{status}'[/green]")
    else:
        console.print(f"[red]Application #{app_id} not found.[/red]")
        raise SystemExit(1)


@main.command()
@click.argument("app_id", type=int)
@click.option("--employer", "-e", help="Employer name")
@click.option("--title", "-t", help="Job title")
@click.option("--resume", "-r", type=click.Path(exists=True), help="Path to resume file")
@click.option("--cover", "-c", type=click.Path(exists=True), help="Path to cover letter")
@click.option("--date", "-d", help="Applied date (YYYY-MM-DD)")
def update(app_id: int, employer: str | None, title: str | None, resume: str | None, cover: str | None, date: str | None):
    """Update an application's details."""
    if not any([employer, title, resume, cover, date]):
        console.print("[yellow]Specify --employer, --title, --resume, --cover, and/or --date to update.[/yellow]")
        raise SystemExit(1)

    # Validate date format
    applied_date = None
    if date:
        try:
            from datetime import datetime as dt
            parsed = dt.strptime(date, "%Y-%m-%d")
            applied_date = parsed.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            console.print("[red]Invalid date format. Use YYYY-MM-DD.[/red]")
            raise SystemExit(1)

    # Store new files
    new_resume_path = None
    new_resume_name = None
    new_cover_path = None
    new_cover_name = None

    if resume:
        try:
            new_resume_path = storage.store_file(resume)
            new_resume_name = Path(resume).name
        except Exception as e:
            console.print(f"[red]Error storing resume: {e}[/red]")
            raise SystemExit(1)

    if cover:
        try:
            new_cover_path = storage.store_file(cover)
            new_cover_name = Path(cover).name
        except Exception as e:
            # Clean up resume if we already stored it
            if new_resume_path:
                storage.delete_file(new_resume_path)
            console.print(f"[red]Error storing cover letter: {e}[/red]")
            raise SystemExit(1)

    # Update database
    old_row = db.update_application(
        app_id,
        employer=employer,
        title=title,
        resume_path=new_resume_path,
        resume_name=new_resume_name,
        cover_letter_path=new_cover_path,
        cover_letter_name=new_cover_name,
        applied_date=applied_date,
    )

    if not old_row:
        # Clean up stored files since update failed
        if new_resume_path:
            storage.delete_file(new_resume_path)
        if new_cover_path:
            storage.delete_file(new_cover_path)
        console.print(f"[red]Application #{app_id} not found.[/red]")
        raise SystemExit(1)

    # Clean up old files
    if new_resume_path and old_row["resume_path"]:
        storage.delete_file(old_row["resume_path"])
    if new_cover_path and old_row["cover_letter_path"]:
        storage.delete_file(old_row["cover_letter_path"])

    console.print(f"[green]Updated application #{app_id}[/green]")
    if employer:
        console.print(f"  Employer: {employer}")
    if title:
        console.print(f"  Title: {title}")
    if new_resume_path:
        console.print("  Resume: updated")
    if new_cover_path:
        console.print("  Cover letter: updated")
    if applied_date:
        console.print(f"  Applied date: {date}")


@main.command()
@click.argument("app_id", type=int)
@click.option("--resume", "-r", type=click.Path(), help="Path to save resume")
@click.option("--cover", "-c", type=click.Path(), help="Path to save cover letter")
def export(app_id: int, resume: str | None, cover: str | None):
    """Export resume and/or cover letter from an application."""
    if not resume and not cover:
        console.print("[yellow]Specify --resume and/or --cover path to export.[/yellow]")
        raise SystemExit(1)

    app = db.get_application(app_id)
    if not app:
        console.print(f"[red]Application #{app_id} not found.[/red]")
        raise SystemExit(1)

    if resume:
        if not app["resume_path"]:
            console.print(f"[red]No resume stored for application #{app_id}.[/red]")
            raise SystemExit(1)
        try:
            storage.retrieve_file(app["resume_path"], resume)
            console.print(f"[green]Exported resume to {resume}[/green]")
        except Exception as e:
            console.print(f"[red]Error exporting resume: {e}[/red]")
            raise SystemExit(1)

    if cover:
        if not app["cover_letter_path"]:
            console.print(f"[red]No cover letter stored for application #{app_id}.[/red]")
            raise SystemExit(1)
        try:
            storage.retrieve_file(app["cover_letter_path"], cover)
            console.print(f"[green]Exported cover letter to {cover}[/green]")
        except Exception as e:
            console.print(f"[red]Error exporting cover letter: {e}[/red]")
            raise SystemExit(1)


@main.command()
@click.argument("app_id", type=int)
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation")
def delete(app_id: int, yes: bool):
    """Delete an application."""
    app = db.get_application(app_id)

    if not app:
        console.print(f"[red]Application #{app_id} not found.[/red]")
        raise SystemExit(1)

    employer = app["employer"] or "Unknown"
    date_str = app["applied_date"][:10] if app["applied_date"] else "Unknown"

    if not yes:
        if not click.confirm(f"Delete application for {employer} ({date_str})?"):
            console.print("Cancelled.")
            raise SystemExit(0)

    db.delete_application(app_id)

    # Clean up stored files
    if app["resume_path"]:
        storage.delete_file(app["resume_path"])
    if app["cover_letter_path"]:
        storage.delete_file(app["cover_letter_path"])

    console.print(f"[green]Deleted application #{app_id}[/green]")


@main.command()
def quote():
    """Show an inspirational quote."""
    pass  # The result callback will print the quote


@main.command("config")
@click.argument("key")
@click.argument("value")
def set_config(key: str, value: str):
    """Set a configuration option (e.g., applied config quotes off)."""
    # Normalize boolean values
    if value.lower() in ("on", "true", "yes", "1"):
        parsed_value = True
    elif value.lower() in ("off", "false", "no", "0"):
        parsed_value = False
    else:
        parsed_value = value

    config.set(key, parsed_value)
    console.print(f"[green]Set {key} = {parsed_value}[/green]")


if __name__ == "__main__":
    main()

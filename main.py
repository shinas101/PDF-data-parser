"""
Command Line Interface (CLI) for the Resume Information Extraction System.
Supports single-file extraction, batch directory processing, and JSON output export.
"""

import argparse
import sys
import json
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax

from src.parser import ResumeParser
from src.ui.app import app  # Top-level FastAPI application export for serverless deployments (e.g. Vercel)

console = Console()


def display_resume_summary(resume_data, file_name: str):
    """Prints a beautiful summary table to the terminal using rich."""
    console.print(f"\n[bold cyan]=== Extraction Results for: {file_name} ===[/bold cyan]")
    
    grid = Table.grid(expand=True, padding=(0, 2))
    grid.add_column(style="bold yellow", width=16)
    grid.add_column()

    grid.add_row("Full Name:", f"[bold white]{resume_data.name or 'N/A'}[/bold white]")
    grid.add_row("Email:", f"[green]{resume_data.email or 'N/A'}[/green]")
    grid.add_row("Phone:", f"[green]{resume_data.phone or 'N/A'}[/green]")
    grid.add_row("LinkedIn:", f"[blue]{resume_data.linkedin or 'N/A'}[/blue]")
    grid.add_row("GitHub:", f"[blue]{resume_data.github or 'N/A'}[/blue]")
    
    skills_preview = ", ".join(resume_data.skills[:12])
    if len(resume_data.skills) > 12:
        skills_preview += f" (+{len(resume_data.skills) - 12} more)"
    grid.add_row("Skills Detected:", f"[magenta]{skills_preview or 'None'}[/magenta]")

    edu_preview = " | ".join([f"{e.degree or 'Degree'} at {e.institution or 'Unknown'}" for e in resume_data.education])
    grid.add_row("Education:", edu_preview or "None detected")

    exp_preview = " | ".join([f"{ex.title or 'Role'} at {ex.company or 'Company'}" for ex in resume_data.experience])
    grid.add_row("Experience:", exp_preview or "None detected")
    grid.add_row("Total Exp:", f"[bold green]{resume_data.total_experience_years or 0} years[/bold green]")

    console.print(Panel(grid, title="[bold]Candidate Profile[/bold]", border_style="cyan"))


def main():
    parser = argparse.ArgumentParser(
        description="Resume Information Extraction System (Non-LLM Rule-Based & NLP Engine)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --file sample_resumes/sample_resume_1_software_engineer.pdf
  python main.py --file sample_resumes/sample_resume_1_software_engineer.docx --output result.json
  python main.py --dir sample_resumes/ --output-dir sample_outputs/
  python main.py --file sample_resumes/sample_resume_1_software_engineer.pdf --minimal
  python main.py --file sample_resumes/sample_resume_1_software_engineer.pdf --summary
        """
    )

    parser.add_argument("--file", "-f", type=str, help="Path to single resume file (.pdf or .docx)")
    parser.add_argument("--dir", "-d", type=str, help="Path to directory containing resume files to batch process")
    parser.add_argument("--output", "-o", type=str, help="Path to save output JSON file")
    parser.add_argument("--output-dir", type=str, help="Directory to save batch JSON results")
    parser.add_argument("--minimal", action="store_true", help="Output minimal JSON matching assignment sample")
    parser.add_argument("--summary", action="store_true", help="Output aggregated career summary dictionary")
    parser.add_argument("--quiet", "-q", action="store_true", help="Suppress visual summary table in terminal")

    args = parser.parse_args()

    if not args.file and not args.dir:
        parser.print_help()
        sys.exit(1)

    resume_parser = ResumeParser()

    # Process Single File
    if args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            console.print(f"[bold red]Error:[/bold red] File '{file_path}' does not exist.")
            sys.exit(1)

        try:
            with console.status(f"[bold green]Parsing {file_path.name}..."):
                data = resume_parser.parse(file_path)
                
            if not args.quiet:
                display_resume_summary(data, file_path.name)

            if args.summary:
                json_str = json.dumps(data.to_summary_dict(), indent=2)
            else:
                json_str = resume_parser.parse_to_json(file_path, minimal=args.minimal)

            if args.output:
                out_path = Path(args.output)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(json_str)
                console.print(f"[bold green][+][/bold green] Saved structured JSON to: [bold]{out_path}[/bold]")
            elif args.quiet:
                print(json_str)

        except Exception as e:
            console.print(f"[bold red]Error parsing {file_path.name}:[/bold red] {e}")
            sys.exit(1)

    # Process Directory in Batch
    if args.dir:
        dir_path = Path(args.dir)
        if not dir_path.exists() or not dir_path.is_dir():
            console.print(f"[bold red]Error:[/bold red] Directory '{dir_path}' does not exist.")
            sys.exit(1)

        supported_files = list(dir_path.glob("*.pdf")) + list(dir_path.glob("*.docx"))
        if not supported_files:
            console.print(f"[yellow]No .pdf or .docx files found in '{dir_path}'.[/yellow]")
            sys.exit(0)

        console.print(f"[bold cyan]Found {len(supported_files)} resume(s) to process in batch...[/bold cyan]")
        
        out_dir = Path(args.output_dir) if args.output_dir else None
        if out_dir:
            out_dir.mkdir(parents=True, exist_ok=True)

        success_count = 0
        for f in supported_files:
            try:
                data = resume_parser.parse(f)
                success_count += 1
                display_resume_summary(data, f.name)

                if out_dir:
                    out_file = out_dir / f"{f.stem}.json"
                    json_str = resume_parser.parse_to_json(f, minimal=args.minimal)
                    with open(out_file, "w", encoding="utf-8") as out_f:
                        out_f.write(json_str)
                    console.print(f"  [green][+] Exported to {out_file.name}[/green]")

            except Exception as e:
                console.print(f"[bold red]Failed to parse {f.name}:[/bold red] {e}")

        console.print(f"\n[bold green]Batch processing complete: {success_count}/{len(supported_files)} parsed successfully.[/bold green]")


if __name__ == "__main__":
    main()

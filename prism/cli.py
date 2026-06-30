import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer()
console = Console()

@app.command()
def lint(provider: str = "openai-strict"):
    """Lint a tool function for provider compatibility."""
    from linter import lint_tool
    
    console.print("\n[bold cyan]Paste your function. Press Enter twice when done.[/bold cyan]\n")
    
    lines = []
    while True:
        line = input()
        if line == "" and lines and lines[-1] == "":
            break
        lines.append(line)
    
    code = "\n".join(lines)
    namespace = {}
    
    try:
        exec(code, namespace)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit()

    func = None
    for name, obj in namespace.items():
        if callable(obj) and not name.startswith("_"):
            func = obj
            break

    if not func:
        console.print("[red]No function found.[/red]")
        raise typer.Exit()

    warnings = lint_tool(func, providers=[provider])

    if not warnings:
        console.print(f"\n[green]✅ No issues found.[/green]\n")
        return

    table = Table(title=f"Prism — {provider}", show_lines=True)
    table.add_column("Level", style="red", width=8)
    table.add_column("Param", style="yellow", width=15)
    table.add_column("Issue", width=40)
    table.add_column("Fix", style="green", width=30)

    for w in warnings:
        table.add_row(w["level"], w["param"], w["issue"], w["fix"])

    console.print(table)

def main():
    app()

if __name__ == "__main__":
    main()  
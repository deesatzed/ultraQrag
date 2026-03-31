import typer

app = typer.Typer(help="UltraQ: MFRS Intelligent Local LLM Runner")

@app.command()
def run(model: str):
    """Run an interactive model session."""
    typer.echo(f"Running {model}...")

@app.command()
def serve(port: int = 11434):
    """Start the UltraQ proxy server."""
    typer.echo(f"Starting server on port {port}...")

@app.command()
def create(name: str, file: str = "Modelfile"):
    """Create a new packaged model from a Modelfile."""
    typer.echo(f"Creating {name} from {file}...")

if __name__ == "__main__":
    app()

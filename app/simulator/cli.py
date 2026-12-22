import json
import typer
from app.simulator.scenario_loader import load_scenarios
from app.simulator.runner import run_scenario, reset_service

cli = typer.Typer(help="Run controlled production incident simulations.")

@cli.command("list")
def list_scenarios():
    for scenario_id, scenario in load_scenarios().items():
        typer.echo(f"{scenario_id}: {scenario['description']}")

@cli.command("run")
def run(scenario_id: str):
    try:
        typer.echo(json.dumps(run_scenario(scenario_id), indent=2))
    except Exception as exc:
        typer.echo(f"Simulation failed: {exc}", err=True)
        raise typer.Exit(code=1)

@cli.command("reset")
def reset(service: str):
    try:
        typer.echo(json.dumps(reset_service(service), indent=2))
    except Exception as exc:
        typer.echo(f"Reset failed: {exc}", err=True)
        raise typer.Exit(code=1)

if __name__ == "__main__":
    cli()

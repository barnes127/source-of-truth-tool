from cli import run_cli
from storage import initialize_storage


def main() -> None:
    """Initialize storage and run the CLI."""
    initialize_storage()
    run_cli()


if __name__ == "__main__":
    main()

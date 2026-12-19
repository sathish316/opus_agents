"""
Magnum Agent Base - Core framework for building AI agents.
"""

__version__ = "0.1.0"


def main() -> None:
    """Entry point for magnum-agent-base CLI."""
    # Lazy import to avoid circular dependencies
    from magnum_agent_base.cli.cli import create_cli_app

    app = create_cli_app(
        agent_name="Magnum Agent Base",
        agent_description="Base framework for Magnum AI Agents",
        agent_version=__version__,
    )
    app()


__all__ = ["main", "__version__"]

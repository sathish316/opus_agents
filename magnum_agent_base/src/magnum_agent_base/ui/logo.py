"""
ASCII art logo display for Magnum Agents.
"""

from rich.console import Console


def display_logo(console: Console) -> None:
    """
    Display the Magnum Agents ASCII art logo with aqua blue and grey colors.

    Args:
        console: Rich console instance for colored output
    """
    console.print("[bold light_sky_blue1]MAGNUM AGENTS[/]")

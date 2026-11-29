"""paperkit -- a manuscript whose numbers and claims are traceable."""
from . import model, verify_paper, render_paper  # noqa: F401

__all__ = ["model", "verify_paper", "render_paper"]
__version__ = "1.0.0"

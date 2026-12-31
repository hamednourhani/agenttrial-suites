"""In-memory B2B retail library.

Public entry point::

    import b2b_retail
    system = b2b_retail.create_system()
    response = system.handle({"op": "...", ...})
"""

from .system import System, create_system

__all__ = ["System", "create_system"]

"""Native implicit solids and optional OpenCASCADE sessions."""

from ._version import __version__
from .model import CAD
from .solid import Solid, box, cylinder, extrude, revolve, sphere

__all__ = ["CAD", "Solid", "box", "cylinder", "extrude", "revolve", "sphere", "__version__"]

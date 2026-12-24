"""Build parametric OpenCASCADE solids and generate conforming meshes with Gmsh."""

from ._version import __version__
from .model import CAD

__all__ = ["CAD", "__version__"]

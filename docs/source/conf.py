"""Build the Scientific-CAD guide using the shared scientific documentation theme."""

from pathlib import Path
import tomllib
from martinpdes_docs import configure

source = Path(__file__).resolve().parent
metadata = tomllib.loads((source.parents[1] / "pyproject.toml").read_text())["project"]
globals().update(
    configure(
        project="Scientific CAD",
        package="scientific_cad",
        version=metadata["version"],
        repository="MartinPdeS/Scientific-CAD",
        docs_root=source,
        profile="tutorial-first",
        include_gallery=False,
    )
)
html_logo = None
html_favicon = None

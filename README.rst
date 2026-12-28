Scientific-CAD
==============

|mps-pypi| |mps-downloads| |mps-pypi-release|

|mps-conda| |mps-conda-downloads| |mps-conda-release|

Build implicit solids in C++20 with NumPy. Install the optional Gmsh backend for OpenCASCADE and CAD file exchange.
Measure shared face areas with contact_areas, recover rescaled face selections with match_face and remove small cylindrical features with simplify under a volume budget.
For local sizing on newly created interfaces, pass a size_fields callback to CAD.generate. It receives the session and final solid ownership after fragmentation. Return live Gmsh field tags to combine with region and gap controls.
Inspect close solid pairs before fragmentation with ``CAD.clearances(regions=parts, cutoff=0.2)``. Distances and witness coordinates use model units.
Pass ``gap_intervals=3, local_gaps=True`` to generate to concentrate refinement near opposing surfaces. A zero distance can mean contact or overlap.

|mps-docs| |mps-python|

Installation
------------

Requires Python ``>=3.12``.

**PyPI**

.. code-block:: bash

   python -m pip install Scientific-CAD

**Conda · martinpdes channel**

.. code-block:: bash

   conda install -c martinpdes scientific-cad

Documentation
-------------

Use the `Scientific-CAD documentation <https://martinpdes.github.io/Scientific-CAD/docs/latest/>`__ to work through
examples and look up the inputs and return values of individual functions.

Getting started
---------------

.. code-block:: console

   python -m pip install Scientific-CAD

The native API uses metres. A negative field value is inside the solid.
Here the origin lies in a drilled hole and the second point lies in the plate.

.. code-block:: python

   from scientific_cad import box, cylinder

   plate = box(origin=(-1e-3, -1e-3, -0.1e-3), size=(2e-3, 2e-3, 0.2e-3))
   drill = cylinder(center=(0, 0, 0), radius=0.25e-3, height=0.4e-3)
   part = plate - drill
   print(part.field(points=[[0, 0, 0], [0.5e-3, 0, 0]]) < 0)

Use ``part.sizing_windows(chord_error=1e-6)`` to locate curved features
after a cut or translation. Scientific-Mesh can use these windows to
refine a circular bore across its diameter while retaining axial spacing.

Combine solids with ``|`` (union), ``&`` (intersection) and ``-`` (difference).
Use ``part.translated(offset=(x, y, z))`` to position a copy.
``extrude`` accepts an XY polygon and a positive height along z.
``revolve`` turns a radius–z polygon through a full revolution.
Use simple polygons and omit the repeated closing vertex.
Boolean fields preserve the sign convention but may underestimate distances.
Pass native solids to ``scientific_mesh.generate`` for linear tetrahedra.

For STEP, IGES and the session-based CAD API install ``Scientific-CAD[gmsh]``. Linux also requires libGLU.

To recover a contact across STEP reimport, save
``cad.face_signature(solid=body, face=contact)`` and call
``cad.match_face(solid=body, signature=saved)`` on the reimported body.
Use the correct model units for each session. The match checks area,
surface type and centroid relative to the body. Review selections after
edits. Split or ambiguous faces can require manual reassignment.

Contributing
------------

|mps-ci| |mps-coverage|

For an editable source installation:

.. code-block:: bash

   git clone https://github.com/MartinPdeS/Scientific-CAD.git
   cd Scientific-CAD
   python -m pip install -e .

For development setup, tests, and pull requests, see the `contributing guide <https://github.com/MartinPdeS/Scientific-CAD/blob/HEAD/CONTRIBUTING.md>`__.

Contact
-------

For questions, contact Martin Poinsinet de Sivry-Houle.

License
-------

Scientific-CAD is licensed under `MIT <https://github.com/MartinPdeS/Scientific-CAD/blob/HEAD/LICENSE>`__.

.. |mps-python| image:: https://img.shields.io/pypi/pyversions/scientific-cad.svg?style=flat&labelColor=282D35&logoColor=white&label=Python&logo=python&color=505E70
   :height: 22px
   :alt: Supported Python versions
   :target: https://pypi.org/project/scientific-cad/

.. |mps-pypi| image:: https://img.shields.io/pypi/v/scientific-cad.svg?style=flat&labelColor=282D35&logoColor=white&label=PyPI&logo=pypi&color=23679C
   :width: 110px
   :height: 22px
   :alt: PyPI version
   :target: https://pypi.org/project/scientific-cad/

.. |mps-downloads| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpepy.tech%2Fbadge%2Fscientific-cad&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Total+downloads&logo=simpleanalytics&color=23679C
   :width: 165px
   :height: 22px
   :alt: Total PyPI downloads
   :target: https://pepy.tech/projects/scientific-cad

.. |mps-pypi-release| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpypi.org%2Frss%2Fproject%2Fscientific-cad%2Freleases.xml&query=substring%28%2Frss%2Fchannel%2Fitem%5B1%5D%2FpubDate%2C+6%2C+11%29&style=flat&labelColor=282D35&logoColor=white&label=Released&logo=pypi&color=23679C
   :width: 167px
   :height: 22px
   :alt: Latest PyPI release date
   :target: https://pypi.org/project/scientific-cad/#history

.. |mps-docs| image:: https://img.shields.io/github/actions/workflow/status/MartinPdeS/Scientific-CAD/deploy_documentation.yml?style=flat&labelColor=282D35&logoColor=white&label=Docs&logo=readthedocs
   :height: 22px
   :alt: Documentation
   :target: https://martinpdes.github.io/Scientific-CAD/docs/latest/

.. |mps-ci| image:: https://img.shields.io/github/actions/workflow/status/MartinPdeS/Scientific-CAD/tests.yml?style=flat&labelColor=282D35&logoColor=white&label=Tests&logo=githubactions
   :height: 22px
   :alt: Tests
   :target: https://github.com/MartinPdeS/Scientific-CAD/actions/workflows/tests.yml

.. |mps-coverage| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fraw.githubusercontent.com%2FMartinPdeS%2FScientific-CAD%2Fpython-coverage-comment-action-data%2Fbadge.svg&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Coverage&logo=codecov&color=505E70
   :height: 22px
   :alt: Test coverage
   :target: https://htmlpreview.github.io/?https://github.com/MartinPdeS/Scientific-CAD/blob/python-coverage-comment-action-data/htmlcov/index.html

.. |mps-conda| image:: https://img.shields.io/conda/vn/martinpdes/scientific-cad?style=flat&labelColor=282D35&logoColor=white&label=Conda&logo=anaconda&color=286A50
   :width: 110px
   :height: 22px
   :alt: Conda version
   :target: https://anaconda.org/martinpdes/scientific-cad

.. |mps-conda-downloads| image:: https://img.shields.io/conda/dn/martinpdes/scientific-cad?style=flat&labelColor=282D35&logoColor=white&label=Total+downloads&logo=simpleanalytics&color=286A50
   :width: 165px
   :height: 22px
   :alt: Total Conda downloads
   :target: https://anaconda.org/martinpdes/scientific-cad

.. |mps-conda-release| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fanaconda.org%2Fmartinpdes%2Fscientific-cad%2Fbadges%2Flatest_release_date.svg&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Released&logo=anaconda&color=286A50
   :width: 167px
   :height: 22px
   :alt: Latest Conda release date
   :target: https://anaconda.org/martinpdes/scientific-cad

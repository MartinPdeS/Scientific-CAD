Scientific CAD
==============

Build implicit solids in C++20 with NumPy. Install the optional Gmsh backend for OpenCASCADE and CAD file exchange.

The native API uses metres. A negative field value is inside the solid.
Here the origin lies in a drilled hole and the second point lies in the plate.

.. code-block:: python

   from scientific_cad import box, cylinder

   plate = box(origin=(-1e-3, -1e-3, -0.1e-3), size=(2e-3, 2e-3, 0.2e-3))
   drill = cylinder(center=(0, 0, 0), radius=0.25e-3, height=0.4e-3)
   part = plate - drill
   print(part.field(points=[[0, 0, 0], [0.5e-3, 0, 0]]) < 0)

Combine solids with ``|`` (union), ``&`` (intersection) and ``-`` (difference).
Use ``part.translated(offset=(x, y, z))`` to position a copy.
``extrude`` accepts an XY polygon and a positive height along z.
``revolve`` turns a radius–z polygon through a full revolution.
Use simple polygons and omit the repeated closing vertex.
Boolean fields preserve the sign convention but may underestimate distances.
Pass native solids to ``scientific_mesh.generate`` for linear tetrahedra.

OpenCASCADE sessions
--------------------

Install ``python -m pip install "Scientific-CAD[gmsh]"`` for STEP and IGES,
lofts, fillets and quadratic Gmsh meshes. Linux systems need libGLU.
The session API below uses model units. Its default unit is one micrometre.
Read the generated model inside the context. Pass it to Scientific-Mesh
with ``scale=cad.unit`` for an independent SI snapshot. Use a separate
process for each concurrent Gmsh session.

.. code-block:: python

   from scientific_cad import CAD

   with CAD(unit=1e-6) as cad:
       block = cad.occ.addBox(0, 0, 0, 2, 1, 1)
       model = cad.generate(regions={'block': [block]}, spacing=0.25)
       print(len(model.mesh.getNodes()[0]))

Automatic clearances and quality
--------------------------------

Set ``gap_intervals=3`` in ``generate`` for three target intervals
across narrow separations between solids in different regions.
Bounding boxes exclude distant pairs before the exact distance query.
See ``cad.detected_gaps`` for the region names and separations in model
units. Touching and overlapping solids are skipped. The smallest target
applies along both regions' surfaces, so inspect tiny gaps before using
this on large assemblies. The setting is a target, not a cell count guarantee.

For linear tetrahedra, ``minimum_quality=0.1`` checks the minimum signed
inverse condition number. With optimization enabled a failing mesh gets
one Netgen pass followed by a fresh check. Failure raises an exception.
Inspect ``cad.minimum_quality`` before closing the session.

Use CAD.import_iges with tolerance in model units to sew imported shells. Check the dimensions before meshing. Quadratic generation checks the Gmsh minimum Jacobian determinant after curving and rejects nonpositive values.


Geometry edits
--------------

Measure shared face areas with contact_areas, recover rescaled face selections with match_face and remove small cylindrical features with simplify under a volume budget.

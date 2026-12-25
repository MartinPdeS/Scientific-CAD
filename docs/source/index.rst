Scientific CAD
==============

Build parametric OpenCASCADE solids and generate conforming meshes with Gmsh.

All lengths use the model unit. Read the generated model inside the context. Pass it to Scientific-Mesh with scale=cad.unit for an independent SI snapshot. Run Gmsh in a dedicated process for concurrent jobs. Linux systems need libGLU.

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

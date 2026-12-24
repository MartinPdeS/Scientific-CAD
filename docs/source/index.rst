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

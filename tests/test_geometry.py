"""Analytical volume and topology checks."""

import pytest
from scientific_cad import CAD

pytest.importorskip("gmsh")


def test_loft_and_gap():
    """Two mirrored unit prisms share a controlled gap."""
    with CAD() as cad:
        first = cad.loft(profiles=[[(0, 0, z), (1, 0, z), (1, 1, z), (0, 1, z)] for z in (0, 1)], ruled=True)
        other = cad.mirror(solids=first, normal=(1, 0, 0), offset=-1.25)
        assert cad.occ.getMass(3, first[0]) == pytest.approx(1)
        assert cad.occ.getDistance(3, first[0], 3, other[0])[0] == pytest.approx(0.5)
        assert cad.face(solid=first[0], direction="+z") > 0
        model = cad.generate(regions={"a": first, "b": other}, spacing=0.4, gaps=[("a", "b", 3)], workers=2)
        assert len(model.mesh.getNodes()[0]) > 20
        assert len(model.getPhysicalGroups(3)) == 2


@pytest.mark.parametrize("threshold", [0.001, 1.0])
def test_automatic_spacing(threshold):
    """Check a narrow clearance, a contact and an unattainable quality floor."""
    with CAD() as cad:
        regions = {name: [cad.occ.addBox(x, 0, 0, 1, 1, 1)] for name, x in zip("abc", [0, 1.25, 2.25])}
        if threshold == 1:
            with pytest.raises(ValueError, match="Worst tetrahedron"):
                cad.generate(regions=regions, spacing=0.4, gap_intervals=2, minimum_quality=threshold)
        else:
            cad.generate(regions=regions, spacing=0.4, gap_intervals=2, minimum_quality=threshold)
            assert cad.minimum_quality >= threshold
        assert cad.detected_gaps == [("a", "b", 0.25)]


def test_curved_sphere():
    """Check that the generated quadratic sphere has positive element Jacobians."""
    with CAD() as cad:
        solid = cad.occ.addSphere(0, 0, 0, 1)
        cad.generate(regions={"sphere": [solid]}, spacing=0.4, curvature=12, order=2)
        assert cad.minimum_jacobian > 0


def test_iges(tmp_path):
    """Sew an IGES box and recover its volume."""
    path = tmp_path / "block.igs"
    with CAD() as cad:
        cad.occ.addBox(0, 0, 0, 2, 1, 3)
        cad.occ.synchronize()
        cad.gmsh.write(str(path))
    with CAD() as cad:
        solids = cad.import_iges(path=path, tolerance=1e-6)
        assert sum(cad.occ.getMass(3, tag) for tag in solids) == pytest.approx(6)


def test_recover_step_face(tmp_path):
    """Match the same contact after STEP exchange and translation."""
    path = tmp_path / "contacts.step"
    with CAD() as cad:
        block = cad.occ.addBox(0, 0, 0, 1, 2, 3)
        signature = cad.face_signature(solid=block, face=cad.face(solid=block, direction="+x"))
        cad.export_step(path=path)
    with CAD(unit=1e-3) as cad:
        block, = cad.import_step(path=path)
        cad.occ.translate([(3, block)], 3, 5, 6)
        assert cad.match_face(solid=block, signature=signature) == cad.face(solid=block, direction="+x")
        with pytest.raises(ValueError, match="ambiguous"):
            cad.match_face(solid=block, signature=signature, tolerance=10)
        with pytest.raises(ValueError, match="absent"):
            cad.match_face(solid=block, signature=dict(signature, area=100))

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
        (block,) = cad.import_step(path=path)
        cad.occ.translate([(3, block)], 3, 5, 6)
        assert cad.match_face(solid=block, signature=signature) == cad.face(solid=block, direction="+x")
        with pytest.raises(ValueError, match="ambiguous"):
            cad.match_face(solid=block, signature=signature, tolerance=10)
        with pytest.raises(ValueError, match="absent"):
            cad.match_face(solid=block, signature=dict(signature, area=100))


def test_resize_and_contacts():
    with CAD() as cad:
        first = cad.occ.addBox(0, 0, 0, 1, 1, 1)
        other = cad.occ.addBox(1, 0, 0, 1, 0.5, 1)
        edge = cad.occ.addBox(1, 1, 0, 1, 1, 1)
        face = cad.face(solid=first, direction="-x")
        saved = cad.face_signature(solid=first, face=face)
        contacts = cad.contact_areas(groups=[[first], [other], [edge]])
        assert len(contacts) == 1 and contacts[0] == pytest.approx((0, 1, 0.5))
        cad.occ.dilate([(3, first)], 1, 0, 0, 2, 1.3, 1)
        assert cad.match_face(solid=first, signature=saved, resized=True) == cad.face(solid=first, direction="-x")
        with pytest.raises(ValueError):
            cad.match_face(solid=first, signature=saved)


def test_small_hole_budget():
    with CAD() as cad:
        base = cad.occ.addBox(0, 0, 0, 1, 1, 1)
        bore = cad.occ.addCylinder(0.5, 0.5, -1, 0, 0, 3, 0.01)
        part = cad.occ.cut([(3, base)], [(3, bore)])[0][0][1]
        with pytest.raises(ValueError):
            cad.simplify(solid=part, diameter=0.03, max_fraction=1e-6)
        filled = cad.simplify(solid=part, diameter=0.03)
        assert cad.occ.getMass(3, filled) == pytest.approx(1)


def test_changed_support_area():
    """A centered bore preserves the face bounds and centroid but removes area."""
    with CAD() as cad:
        block = cad.occ.addBox(0, 0, 0, 1, 1, 1)
        signature = cad.face_signature(solid=block, face=cad.face(solid=block, direction="+z"))
        drill = cad.occ.addCylinder(0.5, 0.5, -1, 0, 0, 3, 0.1)
        drilled = cad.occ.cut([(3, block)], [(3, drill)])[0][0][1]
        with pytest.raises(ValueError, match="absent"):
            cad.match_face(solid=drilled, signature=signature, resized=True)


def test_named_products(tmp_path):
    path = tmp_path / "mechanism.step"
    with CAD() as cad:
        cad.occ.addBox(0, 0, 0, 2, 1, 1)
        cad.export_step(path=path)
    with CAD() as cad:
        parts = cad.import_assembly(path=path)
        assert len(parts) == 1
    with CAD() as cad:
        with pytest.raises(ValueError, match="products changed"):
            cad.import_assembly(path=path, expected=["absent"])


def test_post_fragment_fields():
    """Restrict the circular contact created by a bonded cylinder."""
    def contact(cad, owner):
        assert set(owner.values()) == {"plate", "post"}
        shared = [t for _, t in cad.model.getEntities(2) if len(cad.model.getAdjacencies(2, t)[0]) == 2]
        assert len(shared) == 1
        field = cad.model.mesh.field
        f = field.add("Constant")
        field.setNumber(f, "VIn", 0.045)
        field.setNumber(f, "VOut", 1.0)
        field.setNumbers(f, "SurfacesList", shared)
        field.setNumber(f, "IncludeBoundary", 1)
        return [f]

    counts = []
    for callback in (None, contact):
        with CAD() as cad:
            plate = cad.occ.addBox(-1, -1, 0, 2, 2, 0.5)
            post = cad.occ.addCylinder(0, 0, 0.5, 0, 0, 1, 0.4)
            m = cad.generate(regions={"plate": [plate], "post": [post]}, spacing=0.4, curvature=12, sizes={"plate":0.3}, size_fields=callback)
            face, = [t for _, t in m.getEntities(2) if len(m.getAdjacencies(2, t)[0]) == 2]
            counts.append(len(m.mesh.getElementsByType(2, face)[0]))
    assert counts[1] > 2 * counts[0]


def test_reject_unknown_size_field():
    with CAD() as cad:
        solid = cad.occ.addBox(0, 0, 0, 1, 1, 1)
        with pytest.raises(ValueError, match="live Gmsh"):
            cad.generate(regions={"a":[solid]}, spacing=0.3, size_fields=lambda cad, owner: [999])


def test_local_clearances():
    """Target the opposing ends of two long conductors, not all exterior faces."""
    import numpy as np

    counts = []
    for local in (False, True):
        with CAD() as cad:
            tags = [cad.occ.addBox(x, 0, 0, 3, 1, 1) for x in (3.25, 0, 12)]
            regions = dict(right=[tags[0]], left=[tags[1]], remote=[tags[2]])
            pair, = cad.clearances(regions=regions, cutoff=0.6)
            assert pair["solids"] == tuple(tags[:2])
            assert pair["distance"] == pytest.approx(0.25)
            a, b = pair["points"]
            assert np.linalg.norm(np.subtract(a, b)) == pytest.approx(0.25)
            assert cad.clearances(regions=regions, cutoff=0.1) == []
            with pytest.raises(ValueError):
                cad.clearances(regions=regions, cutoff=0)
            model = cad.generate(regions=regions, spacing=0.4, gap_intervals=3, local_gaps=local)
            xyz = model.mesh.getNodes()[1].reshape(-1, 3)
            counts.append((len(xyz), int(np.isclose(xyz[:, 0], 3).sum())))
            assert sum(cad.occ.getMass(3, t) for _, t in model.getEntities(3)) == pytest.approx(9)
    print("whole and local nodes, facing nodes:", counts)
    assert counts[1][0] < counts[0][0]
    assert counts[1][1] > 80

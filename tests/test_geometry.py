"""Analytical volume and topology checks."""

import pytest
from scientific_cad import CAD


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

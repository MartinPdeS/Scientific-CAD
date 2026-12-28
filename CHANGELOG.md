# Changelog

## [Unreleased]

## [0.6.0] - 2026-12-28

- Measure assembly clearances and refine opposing surfaces locally.

- Compose user sizing fields on final assembly faces with automatic clearance and region controls.

## [0.5.0] - 2026-12-26

- Measure assembly contact areas, recover rescaled face selections and simplify small cylindrical features under a volume budget.

## [0.4.0] - 2026-12-25

- Track curved features and recover geometric face selections after STEP exchange.

## [0.3.1] - 2026-12-25

- Bind the native solid factories by name to avoid an MSVC compiler crash. Check the installed Windows wheel on Python 3.12.

## [0.3.0] - 2026-12-25

- Build native implicit solids with C++20, including Boolean operations, translations, extrusions and revolutions.
- Install Scientific-CAD[gmsh] for the existing OpenCASCADE sessions and STEP or IGES exchange.

## [0.2.0] - 2026-12-25

- Read IGES solids and screen curved tetrahedra for invalid Jacobians.

- Detect narrow clearances and check linear tetrahedron quality after optimization.

## [0.1.0] - 2026-12-24

- Build parametric OpenCASCADE solids and generate conforming meshes with Gmsh.

[Unreleased]: https://github.com/MartinPdeS/Scientific-CAD/compare/v0.6.0...HEAD
[0.6.0]: https://github.com/MartinPdeS/Scientific-CAD/releases/tag/v0.6.0
[0.5.0]: https://github.com/MartinPdeS/Scientific-CAD/releases/tag/v0.5.0
[0.4.0]: https://github.com/MartinPdeS/Scientific-CAD/releases/tag/v0.4.0
[0.3.1]: https://github.com/MartinPdeS/Scientific-CAD/releases/tag/v0.3.1
[0.3.0]: https://github.com/MartinPdeS/Scientific-CAD/releases/tag/v0.3.0
[0.2.0]: https://github.com/MartinPdeS/Scientific-CAD/releases/tag/v0.2.0
[0.1.0]: https://github.com/MartinPdeS/Scientific-CAD/releases/tag/v0.1.0

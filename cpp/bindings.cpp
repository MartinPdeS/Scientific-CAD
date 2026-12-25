#include <cstring>
#include <pybind11/numpy.h>
#include <pybind11/stl.h>
#include <algorithm>
#include <cmath>
#include <functional>
#include <vector>

namespace py = pybind11;
using Point = std::array<double, 3>;
using Profile = std::vector<std::array<double, 2>>;
// Each expression owns its children. No Python references survive a call.
using Field = std::function<double(Point)>;

struct Solid {
    Field field;
    py::array_t<double>
    evaluate(py::array_t<double, py::array::c_style | py::array::forcecast> points) const {
        if (points.ndim() != 2 || points.shape(1) != 3)
            throw std::invalid_argument("Expected (N,3) coordinates");
        py::array_t<double> out(points.shape(0));
        auto input = points.unchecked<2>();
        auto result = out.mutable_unchecked<1>();
        {
            py::gil_scoped_release release;
            for (py::ssize_t i = 0; i < input.shape(0); ++i) {
                Point p;
                // Unaligned NumPy buffers are valid inputs.
                std::memcpy(p.data(), input.data(i, 0), 3 * sizeof(double));
                result(i) = field(p);
            }
        }
        return out;
    }
};

double corner(double x, double y) {
    return std::hypot(std::max(x, 0.), std::max(y, 0.)) + std::min(0., std::max(x, y));
}

double polygon(const Profile &vertices, double x, double y) {
    double distance = INFINITY;
    bool inside = false;
    for (size_t i = 0, j = vertices.size() - 1; i < vertices.size(); j = i++) {
        auto [a, b] = vertices[j];
        auto [u, v] = vertices[i];
        double dx = u - a, dy = v - b;
        double t = std::clamp(((x - a) * dx + (y - b) * dy) / (dx * dx + dy * dy), 0., 1.);
        distance = std::min(distance, std::hypot(x - a - t * dx, y - b - t * dy));
        if ((b > y) != (v > y) && x < a + (y - b) * dx / dy)
            inside = !inside;
    }
    return inside ? -distance : distance;
}

PYBIND11_MODULE(_native, m) {
    py::class_<Solid>(m, "Solid")
        .def("evaluate", &Solid::evaluate)
        .def("translate",
             [](Solid s, Point delta) {
                 return Solid{[s = std::move(s), delta](Point p) {
                     for (int i = 0; i < 3; i++)
                         p[i] -= delta[i];
                     return s.field(p);
                 }};
             })
        .def("combine", [](Solid a, Solid b, char op) {
            return Solid{[a = std::move(a), b = std::move(b), op](Point p) {
                double x = a.field(p), y = b.field(p);
                return op == '|' ? std::min(x, y) : std::max(x, op == '-' ? -y : y);
            }};
        });
    m.def("box", [](Point lower, Point upper) {
        return Solid{[=](Point p) {
            Point d;
            for (int i = 0; i < 3; i++)
                d[i] = std::max(lower[i] - p[i], p[i] - upper[i]);
            return corner(corner(d[0], d[1]), d[2]);
        }};
    });
    m.def("round_solid", [](Point center, double radius, double half_height) {
        return Solid{[=](Point p) {
            double r = std::hypot(p[0] - center[0], p[1] - center[1]), z = p[2] - center[2];
            return half_height == 0 ? std::hypot(r, z) - radius
                                    : corner(r - radius, std::abs(z) - half_height);
        }};
    });
    m.def("profile", [](Profile vertices, double z, double height) {
        if (vertices.size() < 3)
            throw std::invalid_argument("Expected a polygon");
        return Solid{[vertices = std::move(vertices), z, height](Point p) {
            if (height == 0)
                return polygon(vertices, std::hypot(p[0], p[1]), p[2]);
            return corner(polygon(vertices, p[0], p[1]), std::max(z - p[2], p[2] - z - height));
        }};
    });
}

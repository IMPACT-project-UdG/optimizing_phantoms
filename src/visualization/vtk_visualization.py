from __future__ import annotations

from pathlib import Path
from typing import Sequence

try:
    import pyvista as pv
except ImportError:  # pragma: no cover - handled in notebook with a clear message
    pv = None


def _resolve_vtk_path(path_like: str | Path | None) -> Path:
    if path_like is None:
        raise ValueError("A VTK path or directory is required.")

    candidate = Path(path_like)
    if candidate.is_dir():
        matches = sorted(candidate.glob("*-abreast.vtk")) + sorted(candidate.glob("*.vtk"))
        if not matches:
            raise FileNotFoundError(f"No .vtk files found in directory: {candidate}")
        return matches[0]

    if candidate.is_file():
        return candidate

    raise FileNotFoundError(f"VTK file not found: {path_like}")


def _paired_case_files(file_path: str | Path):
    file_path = Path(file_path)
    if not file_path.is_file():
        raise FileNotFoundError(f"VTK file not found: {file_path}")

    name = file_path.name
    if name.endswith("-abreast.vtk"):
        left = file_path
        right = file_path.with_name(name.replace("-abreast.vtk", ".vtk"))
    else:
        right = file_path
        left = file_path.with_name(file_path.stem + "-abreast.vtk")

    if not left.exists() or not right.exists():
        raise FileNotFoundError(f"Pair not found for {file_path}. Expected both {left.name} and {right.name}.")

    return left, right


def visualize_case_pair_inline(
    vtk_path: str | Path,
    left_color: str = "dodgerblue",
    right_color: str = "tomato",
    point_size: float = 2.0,
    background: str = "white",
    opacity_left: float = 0.85,
    opacity_right: float = 0.35,
):
    """Render the case pair inline in a Jupyter notebook using pyvista.

    This matches the project layout where each case has a mesh file such as
    ``.../KBCT010001R.vtk`` and its corresponding ``.../KBCT010001R-abreast.vtk``.
    """
    if pv is None:
        raise ImportError(
            "pyvista is required for inline 3D notebook rendering. "
            "Install it with: python -m pip install pyvista[jupyter]"
        )

    if hasattr(pv, "set_jupyter_backend"):
        try:
            pv.set_jupyter_backend("trame")
        except ValueError:
            pass

    left_file, right_file = _paired_case_files(vtk_path)
    left_mesh = pv.read(str(left_file))
    right_mesh = pv.read(str(right_file))

    plotter = pv.Plotter(notebook=True)
    plotter.background_color = background
    plotter.camera_position = "iso"

    if isinstance(left_mesh, pv.PolyData):
        plotter.add_mesh(
            left_mesh,
            color=left_color,
            point_size=point_size,
            style="points",
            render_points_as_spheres=True,
            opacity=opacity_left,
        )
    else:
        plotter.add_mesh(
            left_mesh,
            color=left_color,
            opacity=opacity_left,
            show_edges=True,
            smooth_shading=True,
            style="surface",
        )

    if isinstance(right_mesh, pv.PolyData):
        plotter.add_mesh(
            right_mesh,
            color=right_color,
            point_size=point_size,
            style="points",
            render_points_as_spheres=True,
            opacity=opacity_right,
        )
    else:
        plotter.add_mesh(
            right_mesh,
            color=right_color,
            opacity=opacity_right,
            show_edges=True,
            style="wireframe",
        )

    return plotter, (left_file, right_file)


def visualize_points(
    vtk_path: str | Path,
    file_type: str | None = None,
    *,
    color: str = "dodgerblue",
    point_size: float = 2.0,
    background: str = "white",
    opacity: float = 1.0,
    show_edges: bool = False,
    show: bool = True,
):
    """Render a single VTK file statically in a notebook or headless environment.

    This is the compatibility entry point expected by older notebooks when they
    provide a path such as ``.../pca_pdms.vtk`` or ``.../KBCT010001R-abreast.vtk``.
    The function resolves the target path, reads the VTK dataset, and displays it
    as points or surface depending on whether the input is PolyData or a mesh.
    """
    if pv is None:
        raise ImportError(
            "pyvista is required for VTK visualization. "
            "Install it with: python -m pip install pyvista[jupyter]"
        )

    resolved_path = _resolve_vtk_path(vtk_path)
    mesh = pv.read(str(resolved_path))

    plotter = pv.Plotter(notebook=False)
    plotter.background_color = background
    plotter.camera_position = "iso"

    if isinstance(mesh, pv.PolyData):
        plotter.add_mesh(
            mesh,
            color=color,
            point_size=point_size,
            style="points",
            render_points_as_spheres=True,
            opacity=opacity,
        )
    else:
        plotter.add_mesh(
            mesh,
            color=color,
            opacity=opacity,
            show_edges=show_edges,
            smooth_shading=True,
            style="surface",
        )

    if show:
        plotter.show()

    return plotter, resolved_path


visualize_case_pair = visualize_case_pair_inline
compare_case_files = visualize_case_pair_inline

__all__ = [
    "visualize_case_pair",
    "visualize_case_pair_inline",
    "compare_case_files",
    "visualize_points",
    "_paired_case_files",
    "_resolve_vtk_path",
]

"""3D mesh generator for creating relief models from 2D layers."""

import numpy as np
import trimesh
from typing import List, Tuple, Dict
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
import matplotlib.tri as tri


class MeshGenerator:
    """Generator for creating 3D relief meshes from layered 2D polygons."""
    
    def __init__(self, config: Dict):
        """Initialize with configuration."""
        self.config = config
        
        # Relief-specific parameters
        if 'relief' in config:
            self.cut_depth = config['relief']['cut_depth']
            self.base_thickness = config['relief']['base_thickness']
            self.base_margin = config['relief']['base_margin']
            self.smoothing_radius = config['relief']['smoothing_radius']
        else:
            # Fallback to legacy layer settings
            self.cut_depth = config['layer']['height']
            self.base_thickness = config['layer']['base_thickness']
            self.base_margin = 5.0
            self.smoothing_radius = 0.5
        
        # Geometry settings
        self.mesh_resolution = config['geometry']['mesh_resolution']
        self.scale_factor = config['geometry']['scale_factor']
        
        print(f"Relief Generator initialized:")
        print(f"  - Cut depth: {self.cut_depth}mm")
        print(f"  - Base thickness: {self.base_thickness}mm")
        print(f"  - Base margin: {self.base_margin}mm")
    
    def generate_relief_mesh(self, layers: List[Tuple[int, MultiPolygon]]) -> trimesh.Trimesh:
        """Generate complete 3D relief mesh from all layers using OpenSCAD."""
        if not layers:
            raise ValueError("No layers provided")
        
        print(f"Generating relief from {len(layers)} layers using OpenSCAD...")
        
        # Use OpenSCAD for reliable relief generation
        try:
            from generators.openscad_relief import OpenSCADReliefGenerator
            openscad_gen = OpenSCADReliefGenerator(self.config)
            relief_mesh = openscad_gen.generate_relief(layers)
            
            if relief_mesh is not None:
                print("✅ OpenSCAD relief generation successful!")
                
                # Apply scaling if configured
                if self.scale_factor != 1.0:
                    relief_mesh.apply_scale(self.scale_factor)
                
                # Clean up the mesh
                relief_mesh.remove_duplicate_faces()
                relief_mesh.remove_degenerate_faces()
                if hasattr(relief_mesh, 'fill_holes'):
                    relief_mesh.fill_holes()
                
                print(f"Final relief mesh: {len(relief_mesh.vertices)} vertices, {len(relief_mesh.faces)} faces")
                return relief_mesh
            else:
                raise ValueError("OpenSCAD relief generation returned None")
                
        except Exception as e:
            print(f"❌ OpenSCAD relief generation failed: {e}")
            # Fallback to simple base block only if OpenSCAD completely fails
            print("Falling back to simple base block...")
            base_bounds = self._calculate_base_bounds(layers)
            base_mesh = self._create_base_block(base_bounds)
            
            if self.scale_factor != 1.0:
                base_mesh.apply_scale(self.scale_factor)
            
            print("⚠️  Warning: Generated simple base block without relief cuts")
            return base_mesh
    
    def _calculate_base_bounds(self, layers: List[Tuple[int, MultiPolygon]]) -> Tuple[float, float, float, float]:
        """Calculate the bounding box that encompasses all layers with margin."""
        min_x, min_y, max_x, max_y = float('inf'), float('inf'), float('-inf'), float('-inf')
        
        for layer_num, multipolygon in layers:
            if multipolygon.is_empty:
                continue
            
            bounds = multipolygon.bounds  # (minx, miny, maxx, maxy)
            min_x = min(min_x, bounds[0])
            min_y = min(min_y, bounds[1])
            max_x = max(max_x, bounds[2])
            max_y = max(max_y, bounds[3])
        
        # Add margin
        min_x -= self.base_margin
        min_y -= self.base_margin
        max_x += self.base_margin
        max_y += self.base_margin
        
        return (min_x, min_y, max_x, max_y)
    
    def _create_base_block(self, bounds: Tuple[float, float, float, float]) -> trimesh.Trimesh:
        """Create a rectangular base block."""
        min_x, min_y, max_x, max_y = bounds
        
        # Create vertices for a rectangular block
        vertices = np.array([
            # Bottom face
            [min_x, min_y, 0],
            [max_x, min_y, 0],
            [max_x, max_y, 0],
            [min_x, max_y, 0],
            # Top face
            [min_x, min_y, self.base_thickness],
            [max_x, min_y, self.base_thickness],
            [max_x, max_y, self.base_thickness],
            [min_x, max_y, self.base_thickness],
        ])
        
        # Create faces for the box
        faces = np.array([
            # Bottom face (clockwise from below)
            [0, 2, 1], [0, 3, 2],
            # Top face (counter-clockwise from above)
            [4, 5, 6], [4, 6, 7],
            # Side faces
            [0, 1, 5], [0, 5, 4],  # Front
            [1, 2, 6], [1, 6, 5],  # Right
            [2, 3, 7], [2, 7, 6],  # Back
            [3, 0, 4], [3, 4, 7],  # Left
        ])
        
        return trimesh.Trimesh(vertices=vertices, faces=faces)
    
    def _fan_triangulation(self, n_vertices: int) -> np.ndarray:
        """Create a simple fan triangulation for convex polygons."""
        if n_vertices < 3:
            return np.array([])
        
        triangles = []
        for i in range(1, n_vertices - 1):
            triangles.append([0, i, i + 1])
        
        return np.array(triangles)

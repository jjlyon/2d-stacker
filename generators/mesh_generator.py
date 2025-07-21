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
        self.layer_height = config['layer']['height']
        self.layer_spacing = config['layer']['spacing']
        self.base_thickness = config['layer']['base_thickness']
        self.mesh_resolution = config['geometry']['mesh_resolution']
        self.scale_factor = config['geometry']['scale_factor']
    
    def generate_relief_mesh(self, layers: List[Tuple[int, MultiPolygon]]) -> trimesh.Trimesh:
        """Generate complete 3D relief mesh from all layers."""
        if not layers:
            raise ValueError("No layers provided")
        
        # Calculate layer heights
        layer_heights = self._calculate_layer_heights(layers)
        
        # Generate individual layer meshes
        layer_meshes = []
        
        for i, (layer_num, multipolygon) in enumerate(layers):
            if multipolygon.is_empty:
                continue
            
            height = layer_heights[i]
            thickness = self.layer_height
            
            # Generate mesh for this layer
            layer_mesh = self._generate_layer_mesh(multipolygon, height, thickness)
            if layer_mesh:
                layer_meshes.append(layer_mesh)
        
        # Generate base mesh
        if layers:
            base_polygon = self._create_base_polygon(layers)
            if base_polygon and not base_polygon.is_empty:
                base_mesh = self._generate_layer_mesh(
                    MultiPolygon([base_polygon]), 
                    0, 
                    self.base_thickness
                )
                if base_mesh:
                    layer_meshes.insert(0, base_mesh)
        
        # Combine all meshes
        if not layer_meshes:
            raise ValueError("No valid meshes generated")
        
        if len(layer_meshes) == 1:
            combined_mesh = layer_meshes[0]
        else:
            combined_mesh = trimesh.util.concatenate(layer_meshes)
        
        # Apply scaling if configured
        if self.scale_factor != 1.0:
            combined_mesh.apply_scale(self.scale_factor)
        
        # Clean up the mesh
        combined_mesh.remove_duplicate_faces()
        combined_mesh.remove_degenerate_faces()
        combined_mesh.fill_holes()
        
        return combined_mesh
    
    def _calculate_layer_heights(self, layers: List[Tuple[int, MultiPolygon]]) -> List[float]:
        """Calculate the Z-height for each layer."""
        heights = []
        current_height = self.base_thickness
        
        for i, (layer_num, multipolygon) in enumerate(layers):
            heights.append(current_height)
            current_height += self.layer_height + self.layer_spacing
        
        return heights
    
    def _create_base_polygon(self, layers: List[Tuple[int, MultiPolygon]]) -> Polygon:
        """Create a base polygon that encompasses all layers."""
        all_polygons = []
        
        for layer_num, multipolygon in layers:
            for polygon in multipolygon.geoms:
                if polygon.is_valid:
                    all_polygons.append(polygon)
        
        if not all_polygons:
            return None
        
        try:
            # Create convex hull of all polygons as base
            union_polygon = unary_union(all_polygons)
            if isinstance(union_polygon, Polygon):
                return union_polygon.convex_hull
            elif isinstance(union_polygon, MultiPolygon):
                return union_polygon.convex_hull
        except Exception as e:
            print(f"Warning: Could not create base polygon: {e}")
        
        return None
    
    def _generate_layer_mesh(self, multipolygon: MultiPolygon, z_base: float, thickness: float) -> trimesh.Trimesh:
        """Generate 3D mesh for a single layer."""
        if multipolygon.is_empty:
            return None
        
        meshes = []
        
        for polygon in multipolygon.geoms:
            if not polygon.is_valid or polygon.is_empty:
                continue
            
            try:
                # Generate mesh for this polygon
                mesh = self._polygon_to_mesh(polygon, z_base, thickness)
                if mesh:
                    meshes.append(mesh)
            except Exception as e:
                print(f"Warning: Failed to generate mesh for polygon: {e}")
                continue
        
        if not meshes:
            return None
        
        if len(meshes) == 1:
            return meshes[0]
        else:
            return trimesh.util.concatenate(meshes)
    
    def _polygon_to_mesh(self, polygon: Polygon, z_base: float, thickness: float) -> trimesh.Trimesh:
        """Convert a single polygon to a 3D mesh."""
        if not polygon.is_valid or polygon.is_empty:
            print(f"Warning: Invalid or empty polygon, skipping")
            return None
        
        # Get exterior coordinates
        exterior_coords = list(polygon.exterior.coords[:-1])  # Remove duplicate last point
        
        if len(exterior_coords) < 3:
            print(f"Warning: Polygon has less than 3 vertices ({len(exterior_coords)}), skipping")
            return None
        
        # Triangulate the polygon
        try:
            vertices_2d = np.array(exterior_coords)
            
            # For simple convex polygons, use fan triangulation
            if len(vertices_2d) <= 4:
                triangles = self._fan_triangulation(len(vertices_2d))
            else:
                # Use matplotlib triangulation for more complex polygons
                try:
                    triangulation = tri.Triangulation(vertices_2d[:, 0], vertices_2d[:, 1])
                    triangles = triangulation.triangles
                except Exception as tri_error:
                    print(f"Matplotlib triangulation failed: {tri_error}, using fan triangulation")
                    triangles = self._fan_triangulation(len(vertices_2d))
            
            if len(triangles) == 0:
                print(f"Warning: No triangles generated for polygon")
                return None
            
            # Create 3D vertices for top and bottom faces
            vertices_bottom = np.column_stack([vertices_2d, np.full(len(vertices_2d), z_base)])
            vertices_top = np.column_stack([vertices_2d, np.full(len(vertices_2d), z_base + thickness)])
            
            # Combine all vertices
            vertices = np.vstack([vertices_bottom, vertices_top])
            
            # Create faces
            faces = []
            
            # Bottom faces (reversed for correct normal direction)
            for triangle in triangles:
                faces.append([triangle[2], triangle[1], triangle[0]])
            
            # Top faces
            n_verts = len(vertices_2d)
            for triangle in triangles:
                faces.append([triangle[0] + n_verts, triangle[1] + n_verts, triangle[2] + n_verts])
            
            # Side faces
            for i in range(len(exterior_coords)):
                next_i = (i + 1) % len(exterior_coords)
                
                # Two triangles for each side edge
                faces.append([i, next_i, next_i + n_verts])
                faces.append([i, next_i + n_verts, i + n_verts])
            
            faces = np.array(faces)
            
            if len(faces) == 0:
                print(f"Warning: No faces generated for polygon")
                return None
            
            # Create mesh
            mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
            
            # Validate and fix mesh
            if not mesh.is_winding_consistent:
                mesh.fix_normals()
            
            # Additional mesh validation and cleanup
            if hasattr(mesh, 'remove_duplicate_faces'):
                mesh.remove_duplicate_faces()
            if hasattr(mesh, 'remove_degenerate_faces'):
                mesh.remove_degenerate_faces()
            
            print(f"Successfully created mesh with {len(vertices)} vertices and {len(faces)} faces")
            return mesh
            
        except Exception as e:
            print(f"Error creating mesh from polygon: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _fan_triangulation(self, n_vertices: int) -> np.ndarray:
        """Create a simple fan triangulation for convex polygons."""
        if n_vertices < 3:
            return np.array([])
        
        triangles = []
        for i in range(1, n_vertices - 1):
            triangles.append([0, i, i + 1])
        
        return np.array(triangles)
    
    def _triangulate_polygon_with_holes(self, polygon: Polygon) -> Tuple[np.ndarray, np.ndarray]:
        """Triangulate a polygon that may have holes."""
        # This is a simplified version - for complex polygons with holes,
        # you might want to use a more robust triangulation library like Triangle
        
        exterior_coords = list(polygon.exterior.coords[:-1])
        vertices_2d = np.array(exterior_coords)
        
        # Simple triangulation (doesn't handle holes properly)
        triangulation = tri.Triangulation(vertices_2d[:, 0], vertices_2d[:, 1])
        
        return vertices_2d, triangulation.triangles

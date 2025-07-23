#!/usr/bin/env python3
"""
OpenSCAD-based relief generation.
Uses OpenSCAD for reliable boolean operations.
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
import trimesh


class OpenSCADReliefGenerator:
    """Generate relief using OpenSCAD for boolean operations."""
    
    def __init__(self, config: dict):
        self.config = config
        self.cut_depth = config['relief']['cut_depth']
        self.base_thickness = config['relief']['base_thickness']
        self.base_margin = config['relief']['base_margin']
    
    def generate_relief(self, layers: List[Tuple[int, MultiPolygon]]) -> trimesh.Trimesh:
        """Generate relief using OpenSCAD."""
        
        print("Generating relief using OpenSCAD...")
        
        # Calculate base bounds
        bounds = self._calculate_bounds(layers)
        
        # Create OpenSCAD script
        scad_script = self._create_scad_script(layers, bounds)
        
        # Execute OpenSCAD
        stl_data = self._execute_openscad(scad_script)
        
        if stl_data:
            # Load the STL data into trimesh
            with tempfile.NamedTemporaryFile(suffix='.stl', delete=False) as tmp_file:
                tmp_file.write(stl_data)
                tmp_file.flush()
                
                mesh = trimesh.load(tmp_file.name)
                os.unlink(tmp_file.name)
                
                return mesh
        else:
            raise ValueError("OpenSCAD relief generation failed")
    
    def _calculate_bounds(self, layers: List[Tuple[int, MultiPolygon]]) -> Tuple[float, float, float, float]:
        """Calculate bounding box for all layers."""
        min_x, min_y, max_x, max_y = float('inf'), float('inf'), float('-inf'), float('-inf')
        
        for layer_num, multipolygon in layers:
            if multipolygon.is_empty:
                continue
            
            bounds = multipolygon.bounds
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
    
    def _create_scad_script(self, layers: List[Tuple[int, MultiPolygon]], bounds: Tuple[float, float, float, float]) -> str:
        """Create OpenSCAD script for relief generation."""
        
        min_x, min_y, max_x, max_y = bounds
        width = max_x - min_x
        height = max_y - min_y
        
        script = f"""
// Relief Generator OpenSCAD Script
// Base dimensions: {width:.2f} x {height:.2f} x {self.base_thickness:.2f}

// Create base block
module base_block() {{
    translate([{min_x:.2f}, {min_y:.2f}, 0])
        cube([{width:.2f}, {height:.2f}, {self.base_thickness:.2f}]);
}}

"""
        
        # Add polygon modules
        for i, (layer_num, multipolygon) in enumerate(sorted(layers, key=lambda x: x[0])):
            if multipolygon.is_empty:
                continue
            
            cut_depth = self.cut_depth * layer_num
            cut_height = self.base_thickness - cut_depth + 1  # Extra height for clean cut
            cut_z = self.base_thickness - cut_depth
            
            script += f"// Layer {layer_num} - Cut depth: {cut_depth:.2f}mm\n"
            script += f"module layer_{layer_num}_cut() {{\n"
            script += f"    translate([0, 0, {cut_z:.2f}])\n"
            script += f"        linear_extrude(height = {cut_height:.2f}) {{\n"
            script += f"            union() {{\n"
            
            for j, polygon in enumerate(multipolygon.geoms):
                if not polygon.is_valid or polygon.is_empty:
                    continue
                
                # Handle polygon with potential holes
                script += self._generate_polygon_with_holes(polygon, j)
                script += "\n"
            
            script += f"            }}\n"
            script += f"        }}\n"
            script += f"}}\n\n"
        
        # Create the final relief
        script += "// Generate relief\n"
        script += "difference() {\n"
        script += "    base_block();\n"
        
        for layer_num, multipolygon in sorted(layers, key=lambda x: x[0]):
            if not multipolygon.is_empty:
                script += f"    layer_{layer_num}_cut();\n"
        
        script += "}\n"
        
        return script
    
    def _generate_polygon_with_holes(self, polygon: Polygon, polygon_idx: int) -> str:
        """Generate OpenSCAD code for a polygon with potential holes."""
        
        # Get exterior coordinates
        exterior_coords = list(polygon.exterior.coords[:-1])
        if len(exterior_coords) < 3:
            return ""
        
        # Check if polygon has holes
        if not polygon.interiors:
            # Simple polygon without holes
            script = f"                polygon([\n"
            for coord in exterior_coords:
                script += f"                    [{coord[0]:.3f}, {coord[1]:.3f}],\n"
            script += f"                ]);"
            return script
        
        # Polygon with holes - use difference operation
        script = f"                difference() {{\n"
        
        # Add the exterior polygon
        script += f"                    polygon([\n"
        for coord in exterior_coords:
            script += f"                        [{coord[0]:.3f}, {coord[1]:.3f}],\n"
        script += f"                    ]);\n"
        
        # Subtract each hole
        for hole_idx, interior in enumerate(polygon.interiors):
            hole_coords = list(interior.coords[:-1])
            if len(hole_coords) >= 3:
                script += f"                    // Hole {hole_idx + 1}\n"
                script += f"                    polygon([\n"
                for coord in hole_coords:
                    script += f"                        [{coord[0]:.3f}, {coord[1]:.3f}],\n"
                script += f"                    ]);\n"
        
        script += f"                }}"
        return script
    
    def _execute_openscad(self, script: str) -> bytes:
        """Execute OpenSCAD script and return STL data."""
        
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.scad', delete=False) as scad_file:
                scad_file.write(script)
                scad_file.flush()
                
                with tempfile.NamedTemporaryFile(suffix='.stl', delete=False) as stl_file:
                    # Run OpenSCAD
                    cmd = [
                        'openscad',
                        '-o', stl_file.name,
                        scad_file.name
                    ]
                    
                    print(f"Executing: {' '.join(cmd)}")
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)  # Increased to 5 minutes for complex geometry
                    
                    if result.returncode == 0:
                        # Read the STL file
                        with open(stl_file.name, 'rb') as f:
                            stl_data = f.read()
                        
                        print(f"OpenSCAD execution successful, STL size: {len(stl_data)} bytes")
                        return stl_data
                    else:
                        print(f"OpenSCAD execution failed:")
                        print(f"STDOUT: {result.stdout}")
                        print(f"STDERR: {result.stderr}")
                        return None
                
        except Exception as e:
            print(f"OpenSCAD execution error: {e}")
            return None
        
        finally:
            # Clean up temporary files
            try:
                if 'scad_file' in locals():
                    os.unlink(scad_file.name)
                if 'stl_file' in locals():
                    os.unlink(stl_file.name)
            except:
                pass

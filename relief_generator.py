#!/usr/bin/env python3
"""
Relief Generator - Create 3D relief models from layered 2D vector files
"""

import os
import re
import yaml
import click
import numpy as np
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
import matplotlib.pyplot as plt
from tqdm import tqdm

from parsers.svg_parser import SVGParser
from parsers.dxf_parser import DXFParser
from generators.mesh_generator import MeshGenerator


class ReliefGenerator:
    """Main class for generating 3D relief models from 2D layers."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize with configuration."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.svg_parser = SVGParser()
        self.dxf_parser = DXFParser()
        self.mesh_generator = MeshGenerator(self.config)
    
    def find_layer_files(self, input_dir: str) -> List[Tuple[int, str]]:
        """Find and sort layer files by their numeric suffix."""
        layer_files = []
        input_path = Path(input_dir)
        
        # Pattern to match files with numeric suffixes
        pattern = re.compile(r'(.+)_(\d+)\.(svg|dxf)$', re.IGNORECASE)
        
        for file_path in input_path.iterdir():
            if file_path.is_file():
                match = pattern.match(file_path.name)
                if match:
                    base_name, layer_num, extension = match.groups()
                    layer_files.append((int(layer_num), str(file_path)))
        
        # Sort by layer number
        layer_files.sort(key=lambda x: x[0])
        
        if not layer_files:
            raise ValueError(f"No valid layer files found in {input_dir}")
        
        return layer_files
    
    def parse_layer_file(self, file_path: str) -> List[Polygon]:
        """Parse a single layer file and return polygons."""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.svg':
            return self.svg_parser.parse(file_path)
        elif file_ext == '.dxf':
            return self.dxf_parser.parse(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    def process_layer_polygons(self, polygons: List[Polygon]) -> MultiPolygon:
        """Process and clean up polygons for a layer, handling holes with even-odd rule."""
        if not polygons:
            return MultiPolygon()
        
        # Flatten any nested MultiPolygons that might have been created
        flattened_polygons = []
        for poly in polygons:
            if isinstance(poly, MultiPolygon):
                # Extract individual polygons from MultiPolygon
                flattened_polygons.extend(list(poly.geoms))
                print(f"Flattened MultiPolygon with {len(poly.geoms)} components")
            elif isinstance(poly, Polygon):
                flattened_polygons.append(poly)
            else:
                print(f"Warning: Unexpected geometry type: {type(poly)}")
        
        print(f"Processing {len(flattened_polygons)} flattened polygons")
        
        # Filter by minimum area
        min_area = self.config['processing']['min_area_threshold']
        filtered_polygons = [p for p in flattened_polygons if hasattr(p, 'area') and p.area >= min_area]
        
        if not filtered_polygons:
            return MultiPolygon()
        
        # Process holes using even-odd rule if enabled
        if self.config['processing'].get('process_holes', False):
            processed_polygons = self._process_holes_even_odd(filtered_polygons)
        else:
            processed_polygons = filtered_polygons
        
        # Union overlapping polygons if configured (after hole processing)
        if self.config['processing']['union_overlapping'] and len(processed_polygons) > 1:
            try:
                result = unary_union(processed_polygons)
                if isinstance(result, Polygon):
                    return MultiPolygon([result])
                elif isinstance(result, MultiPolygon):
                    return result
                else:
                    print(f"Warning: Unexpected union result type: {type(result)}")
                    return MultiPolygon(processed_polygons)
            except Exception as e:
                print(f"Warning: Failed to union polygons: {e}")
                return MultiPolygon(processed_polygons)
        
        return MultiPolygon(processed_polygons)
    
    def _process_holes_even_odd(self, polygons: List[Polygon]) -> List[Polygon]:
        """Process polygons to handle holes using even-odd rule.
        
        Rules:
        - Outermost shapes define solid regions
        - Shapes directly inside those become holes
        - Shapes inside holes become solid again
        - And so on, alternating between solid and hole
        """
        if len(polygons) <= 1:
            return polygons
        
        print(f"Processing {len(polygons)} polygons for holes...")
        
        # Build containment hierarchy
        hierarchy = self._build_containment_hierarchy(polygons)
        
        # Calculate depth for each polygon
        def calculate_depth(polygon_idx):
            if not hierarchy[polygon_idx]:
                return 0
            parent_idx = hierarchy[polygon_idx][0]
            return 1 + calculate_depth(parent_idx)
        
        # Separate polygons by depth and solid/hole status
        polygon_info = []
        for i, polygon in enumerate(polygons):
            depth = calculate_depth(i)
            is_solid = (depth % 2 == 0)  # Even depth = solid, odd depth = hole
            polygon_info.append({
                'index': i,
                'polygon': polygon,
                'depth': depth,
                'is_solid': is_solid,
                'parent': hierarchy[i][0] if hierarchy[i] else None
            })
        
        # Debug output
        for info in polygon_info:
            print(f"  Polygon {info['index']}: depth={info['depth']}, solid={info['is_solid']}, parent={info['parent']}")
        
        # Build result polygons with holes
        result_polygons = []
        
        # Find all solid polygons (even depth)
        solid_polygons = [info for info in polygon_info if info['is_solid']]
        
        for solid_info in solid_polygons:
            solid_polygon = solid_info['polygon']
            
            # Find all holes that belong to this solid polygon
            holes = []
            for hole_info in polygon_info:
                if (not hole_info['is_solid'] and  # It's a hole
                    hole_info['parent'] == solid_info['index']):  # Direct child of this solid
                    holes.append(list(hole_info['polygon'].exterior.coords))
            
            # Create polygon with holes
            if holes:
                try:
                    polygon_with_holes = Polygon(solid_polygon.exterior.coords, holes)
                    if polygon_with_holes.is_valid:
                        result_polygons.append(polygon_with_holes)
                        print(f"  Created solid polygon with {len(holes)} holes")
                    else:
                        print(f"  Warning: Invalid polygon with holes, using original")
                        result_polygons.append(solid_polygon)
                except Exception as e:
                    print(f"  Warning: Failed to create polygon with holes: {e}")
                    result_polygons.append(solid_polygon)
            else:
                result_polygons.append(solid_polygon)
        
        print(f"Processed into {len(result_polygons)} polygons with holes")
        return result_polygons
    
    def _build_containment_hierarchy(self, polygons: List[Polygon]) -> List[List[int]]:
        """Build hierarchy showing which polygons contain which others.
        
        Returns: List where index i contains list of polygon indices that directly contain polygon i
        """
        n = len(polygons)
        hierarchy = [[] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                if i != j and self._polygon_contains(polygons[j], polygons[i]):
                    hierarchy[i].append(j)
        
        # Remove indirect containments (keep only direct parents)
        for i in range(n):
            if len(hierarchy[i]) > 1:
                # Sort by area (smaller containers are more direct)
                hierarchy[i].sort(key=lambda idx: polygons[idx].area)
                
                # Keep only the smallest container that contains this polygon
                hierarchy[i] = [hierarchy[i][0]]
        
        return hierarchy
    
    def _polygon_contains(self, outer: Polygon, inner: Polygon) -> bool:
        """Check if outer polygon completely contains inner polygon."""
        try:
            # Check if inner polygon is completely within outer
            return outer.contains(inner) or (
                outer.intersects(inner) and 
                inner.within(outer.buffer(1e-10))  # Small buffer for numerical precision
            )
        except:
            return False
    
    def generate_relief(self, input_dir: str, output_path: str):
        """Generate the complete relief model."""
        print("Finding layer files...")
        layer_files = self.find_layer_files(input_dir)
        print(f"Found {len(layer_files)} layer files")
        
        # Parse all layers
        layers = []
        for layer_num, file_path in tqdm(layer_files, desc="Parsing layers"):
            print(f"Processing layer {layer_num}: {Path(file_path).name}")
            polygons = self.parse_layer_file(file_path)
            processed_polygons = self.process_layer_polygons(polygons)
            layers.append((layer_num, processed_polygons))
        
        # Generate 3D mesh
        print("Generating 3D mesh...")
        mesh = self.mesh_generator.generate_relief_mesh(layers)
        
        # Save output
        print(f"Saving to {output_path}...")
        mesh.export(output_path)
        
        # Generate preview if configured
        if self.config['output']['generate_preview']:
            preview_path = Path(output_path).with_suffix('.png')
            self.generate_preview(layers, preview_path)
        
        print("Relief generation complete!")
    
    def generate_preview(self, layers: List[Tuple[int, MultiPolygon]], output_path: str):
        """Generate a 2D preview of all layers."""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(layers)))
        
        for i, (layer_num, multipolygon) in enumerate(layers):
            for polygon in multipolygon.geoms:
                if polygon.exterior:
                    x, y = polygon.exterior.xy
                    ax.fill(x, y, alpha=0.7, color=colors[i], 
                           label=f'Layer {layer_num}' if polygon == list(multipolygon.geoms)[0] else "")
        
        ax.set_aspect('equal')
        ax.legend()
        ax.set_title('Relief Layers Preview')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"Preview saved to {output_path}")


@click.command()
@click.argument('input_dir', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.argument('output_file', type=click.Path())
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
def main(input_dir: str, output_file: str, config: str):
    """Generate a 3D relief model from layered 2D vector files."""
    try:
        generator = ReliefGenerator(config)
        generator.generate_relief(input_dir, output_file)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Abort()


if __name__ == '__main__':
    main()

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
        """Process and clean up polygons for a layer."""
        if not polygons:
            return MultiPolygon()
        
        # Filter by minimum area
        min_area = self.config['processing']['min_area_threshold']
        filtered_polygons = [p for p in polygons if p.area >= min_area]
        
        if not filtered_polygons:
            return MultiPolygon()
        
        # Union overlapping polygons if configured
        if self.config['processing']['union_overlapping']:
            try:
                result = unary_union(filtered_polygons)
                if isinstance(result, Polygon):
                    return MultiPolygon([result])
                elif isinstance(result, MultiPolygon):
                    return result
            except Exception as e:
                print(f"Warning: Failed to union polygons: {e}")
                return MultiPolygon(filtered_polygons)
        
        return MultiPolygon(filtered_polygons)
    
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

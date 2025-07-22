#!/usr/bin/env python3
"""
Test script for hole processing functionality.
Creates test polygons with holes and verifies the even-odd rule processing.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shapely.geometry import Polygon, MultiPolygon
from relief_generator import ReliefGenerator
import yaml

def create_test_polygons():
    """Create test polygons with various hole configurations."""
    
    # Test 1: Simple donut (outer ring with hole)
    outer_ring = Polygon([
        (0, 0), (10, 0), (10, 10), (0, 10), (0, 0)
    ])
    inner_hole = Polygon([
        (3, 3), (7, 3), (7, 7), (3, 7), (3, 3)
    ])
    
    # Test 2: Letter "O" shape (larger outer, smaller inner)
    letter_o_outer = Polygon([
        (15, 0), (25, 0), (25, 10), (15, 10), (15, 0)
    ])
    letter_o_inner = Polygon([
        (18, 2), (22, 2), (22, 8), (18, 8), (18, 2)
    ])
    
    # Test 3: Complex nested - outer with hole, and solid shape inside hole
    complex_outer = Polygon([
        (30, 0), (50, 0), (50, 20), (30, 20), (30, 0)
    ])
    complex_hole = Polygon([
        (33, 3), (47, 3), (47, 17), (33, 17), (33, 3)
    ])
    complex_inner_solid = Polygon([
        (38, 8), (42, 8), (42, 12), (38, 12), (38, 8)
    ])
    
    return [
        # Test 1: Simple donut
        [outer_ring, inner_hole],
        # Test 2: Letter O
        [letter_o_outer, letter_o_inner],
        # Test 3: Complex nesting
        [complex_outer, complex_hole, complex_inner_solid]
    ]

def test_hole_processing():
    """Test the hole processing functionality."""
    
    print("=== Testing Hole Processing ===")
    
    # Create a minimal config
    config = {
        'processing': {
            'min_area_threshold': 0.1,
            'union_overlapping': False
        },
        'relief': {
            'cut_depth': 1.0,
            'base_thickness': 10.0,
            'base_margin': 5.0,
            'smoothing_radius': 0.5
        },
        'geometry': {
            'scale_factor': 1.0,
            'mesh_resolution': 0.1,
            'smoothing_iterations': 2
        },
        'output': {
            'format': 'stl',
            'generate_preview': False
        }
    }
    
    # Create relief generator
    generator = ReliefGenerator.__new__(ReliefGenerator)
    generator.config = config
    
    test_cases = create_test_polygons()
    
    for i, test_polygons in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i}: {len(test_polygons)} polygons ---")
        
        # Print input polygons
        for j, poly in enumerate(test_polygons):
            print(f"  Input polygon {j+1}: area={poly.area:.1f}, bounds={poly.bounds}")
        
        # Process with hole detection
        result = generator._process_holes_even_odd(test_polygons)
        
        print(f"  Result: {len(result)} processed polygons")
        for j, poly in enumerate(result):
            holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
            print(f"    Polygon {j+1}: area={poly.area:.1f}, holes={holes_count}")
            
            if holes_count > 0:
                for k, hole in enumerate(poly.interiors):
                    hole_poly = Polygon(hole)
                    print(f"      Hole {k+1}: area={hole_poly.area:.1f}")

def test_openscad_generation():
    """Test OpenSCAD script generation with holes."""
    
    print("\n=== Testing OpenSCAD Generation with Holes ===")
    
    # Create a simple donut shape
    outer = Polygon([(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)])
    inner = Polygon([(3, 3), (7, 3), (7, 7), (3, 7), (3, 3)])
    
    # Process to create polygon with hole
    config = {
        'processing': {
            'min_area_threshold': 0.1,
            'union_overlapping': False
        }
    }
    
    generator = ReliefGenerator.__new__(ReliefGenerator)
    generator.config = config
    
    processed = generator._process_holes_even_odd([outer, inner])
    
    if processed and len(processed[0].interiors) > 0:
        print("✅ Successfully created polygon with hole")
        print(f"   Exterior area: {processed[0].area:.1f}")
        print(f"   Number of holes: {len(processed[0].interiors)}")
        
        # Test OpenSCAD generation
        from generators.openscad_relief import OpenSCADReliefGenerator
        
        openscad_config = {
            'relief': {
                'cut_depth': 1.0,
                'base_thickness': 10.0,
                'base_margin': 5.0
            }
        }
        
        openscad_gen = OpenSCADReliefGenerator(openscad_config)
        script_part = openscad_gen._generate_polygon_with_holes(processed[0], 0)
        
        print("\n--- Generated OpenSCAD Code ---")
        print(script_part)
        print("--- End Code ---")
        
        # Check if difference() is used for holes
        if "difference()" in script_part:
            print("✅ OpenSCAD correctly uses difference() for holes")
        else:
            print("❌ OpenSCAD should use difference() for holes")
    else:
        print("❌ Failed to create polygon with hole")

if __name__ == "__main__":
    test_hole_processing()
    test_openscad_generation()
    print("\n🎉 Hole processing tests completed!")

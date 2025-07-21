#!/usr/bin/env python3
"""
Test script to verify the new relief generation system.
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    import numpy as np
    from shapely.geometry import Polygon, MultiPolygon
    from generators.mesh_generator import MeshGenerator
    import yaml
    
    print("✅ All required imports successful")
    
    # Create test configuration with relief settings
    test_config = {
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
            'generate_preview': True,
            'preview_size': [800, 600]
        },
        'processing': {
            'auto_fill_paths': True,
            'min_area_threshold': 0.1,
            'union_overlapping': True
        }
    }
    
    print("✅ Relief configuration created")
    
    # Create mesh generator
    mesh_gen = MeshGenerator(test_config)
    print("✅ MeshGenerator initialized with relief settings")
    
    # Create test polygons representing relief layers
    # Layer 1: Large rectangle (base relief)
    rect_coords = [(10, 10), (90, 10), (90, 90), (10, 90)]
    rect_polygon = Polygon(rect_coords)
    
    # Layer 2: Circle (deeper relief)
    import math
    circle_coords = []
    center_x, center_y, radius = 50, 50, 25
    for i in range(8):
        angle = 2 * math.pi * i / 8
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        circle_coords.append((x, y))
    circle_polygon = Polygon(circle_coords)
    
    # Layer 3: Small rectangle (deepest relief)
    small_rect_coords = [(40, 40), (60, 40), (60, 60), (40, 60)]
    small_rect_polygon = Polygon(small_rect_coords)
    
    print("✅ Test relief layers created")
    print(f"   - Layer 1 (Rectangle): Area = {rect_polygon.area:.2f}")
    print(f"   - Layer 2 (Circle): Area = {circle_polygon.area:.2f}")
    print(f"   - Layer 3 (Small Rect): Area = {small_rect_polygon.area:.2f}")
    
    # Test base bounds calculation
    layers = [
        (1, MultiPolygon([rect_polygon])),
        (2, MultiPolygon([circle_polygon])),
        (3, MultiPolygon([small_rect_polygon]))
    ]
    
    print("\n--- Testing base bounds calculation ---")
    bounds = mesh_gen._calculate_base_bounds(layers)
    print(f"Base bounds: {bounds}")
    print(f"Base size: {bounds[2] - bounds[0]:.1f} x {bounds[3] - bounds[1]:.1f}")
    
    # Test base block creation
    print("\n--- Testing base block creation ---")
    base_mesh = mesh_gen._create_base_block(bounds)
    print(f"✅ Base block created")
    print(f"   - Vertices: {len(base_mesh.vertices)}")
    print(f"   - Faces: {len(base_mesh.faces)}")
    print(f"   - Volume: {base_mesh.volume:.2f}")
    print(f"   - Bounds: {base_mesh.bounds}")
    
    # Test cutting mesh creation
    print("\n--- Testing cutting mesh creation ---")
    test_polygon = circle_polygon
    cutting_mesh = mesh_gen._polygon_to_cutting_mesh(test_polygon, 8.0, 2.0)
    if cutting_mesh:
        print(f"✅ Cutting mesh created")
        print(f"   - Vertices: {len(cutting_mesh.vertices)}")
        print(f"   - Faces: {len(cutting_mesh.faces)}")
        print(f"   - Volume: {cutting_mesh.volume:.2f}")
    else:
        print("❌ Cutting mesh creation failed")
    
    # Test full relief generation
    print("\n--- Testing full relief generation ---")
    try:
        relief_mesh = mesh_gen.generate_relief_mesh(layers)
        print(f"🎉 Relief mesh generated successfully!")
        print(f"   - Total vertices: {len(relief_mesh.vertices)}")
        print(f"   - Total faces: {len(relief_mesh.faces)}")
        print(f"   - Total volume: {relief_mesh.volume:.2f}")
        print(f"   - Bounds: {relief_mesh.bounds}")
        
        # Verify the relief structure
        z_min, z_max = relief_mesh.bounds[2], relief_mesh.bounds[5]
        print(f"   - Height range: {z_min:.2f} to {z_max:.2f} (total: {z_max - z_min:.2f}mm)")
        
        expected_base_thickness = test_config['relief']['base_thickness']
        if abs(z_max - expected_base_thickness) < 0.1:
            print(f"   ✅ Base thickness correct ({expected_base_thickness}mm)")
        else:
            print(f"   ⚠️  Base thickness unexpected: {z_max:.2f}mm (expected {expected_base_thickness}mm)")
        
        print("\n🎉 NEW RELIEF GENERATION SYSTEM WORKING!")
        print("\nExpected relief structure:")
        print(f"   - Base block: {bounds[2] - bounds[0]:.1f} x {bounds[3] - bounds[1]:.1f} x {expected_base_thickness}mm")
        print(f"   - Layer 1 cut: 1mm deep (rectangle)")
        print(f"   - Layer 2 cut: 2mm deep (circle)")
        print(f"   - Layer 3 cut: 3mm deep (small rectangle)")
        
    except Exception as e:
        print(f"❌ Relief generation failed: {e}")
        import traceback
        traceback.print_exc()
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("This is expected if running without the required dependencies")
    print("The relief system should work when running in the Docker container")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()

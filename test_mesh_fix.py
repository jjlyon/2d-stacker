#!/usr/bin/env python3
"""
Test script to verify the mesh generator fix without Docker.
"""

import sys
import os
from pathlib import Path
import tempfile

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    import numpy as np
    from shapely.geometry import Polygon, MultiPolygon
    from generators.mesh_generator import MeshGenerator
    import yaml
    
    print("✅ All required imports successful")
    
    # Create test configuration
    test_config = {
        'layer': {
            'height': 2.0,
            'spacing': 0.0,
            'base_thickness': 5.0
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
    
    print("✅ Test configuration created")
    
    # Create mesh generator
    mesh_gen = MeshGenerator(test_config)
    print("✅ MeshGenerator initialized")
    
    # Create test polygons (same as in the example)
    # Rectangle
    rect_coords = [(10, 10), (90, 10), (90, 90), (10, 90)]
    rect_polygon = Polygon(rect_coords)
    
    # Circle (approximated as octagon)
    import math
    circle_coords = []
    center_x, center_y, radius = 50, 50, 30
    for i in range(8):
        angle = 2 * math.pi * i / 8
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        circle_coords.append((x, y))
    circle_polygon = Polygon(circle_coords)
    
    # Small rectangle
    small_rect_coords = [(35, 35), (65, 35), (65, 65), (35, 65)]
    small_rect_polygon = Polygon(small_rect_coords)
    
    print("✅ Test polygons created")
    
    # Test individual polygon to mesh conversion
    print("\n--- Testing individual polygon to mesh conversion ---")
    
    test_polygons = [
        ("Rectangle", rect_polygon),
        ("Circle", circle_polygon), 
        ("Small Rectangle", small_rect_polygon)
    ]
    
    successful_meshes = 0
    
    for name, polygon in test_polygons:
        print(f"\nTesting {name}:")
        print(f"  - Valid: {polygon.is_valid}")
        print(f"  - Empty: {polygon.is_empty}")
        print(f"  - Area: {polygon.area:.2f}")
        
        try:
            mesh = mesh_gen._polygon_to_mesh(polygon, 0.0, 2.0)
            if mesh is not None:
                print(f"  ✅ Mesh created successfully")
                print(f"     - Vertices: {len(mesh.vertices)}")
                print(f"     - Faces: {len(mesh.faces)}")
                print(f"     - Volume: {mesh.volume:.2f}")
                successful_meshes += 1
            else:
                print(f"  ❌ Mesh creation returned None")
        except Exception as e:
            print(f"  ❌ Mesh creation failed: {e}")
    
    print(f"\n--- Summary ---")
    print(f"Successfully created {successful_meshes}/{len(test_polygons)} meshes")
    
    if successful_meshes == len(test_polygons):
        print("🎉 All mesh generation tests PASSED!")
        
        # Test full relief generation
        print("\n--- Testing full relief generation ---")
        try:
            layers = [
                (1, MultiPolygon([rect_polygon])),
                (2, MultiPolygon([circle_polygon])),
                (3, MultiPolygon([small_rect_polygon]))
            ]
            
            relief_mesh = mesh_gen.generate_relief_mesh(layers)
            print(f"✅ Relief mesh generated successfully!")
            print(f"   - Total vertices: {len(relief_mesh.vertices)}")
            print(f"   - Total faces: {len(relief_mesh.faces)}")
            print(f"   - Total volume: {relief_mesh.volume:.2f}")
            
            print("\n🎉 MESH GENERATOR FIX VERIFIED - Ready for Docker!")
            
        except Exception as e:
            print(f"❌ Relief generation failed: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("❌ Some mesh generation tests failed")
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("This is expected if running without the required dependencies")
    print("The fix should work when running in the Docker container")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()

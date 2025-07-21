#!/usr/bin/env python3
"""
Test script for single layer relief generation.
Creates a base block with one relief cut.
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
    import trimesh
    
    print("✅ All required imports successful")
    
    # Simple test configuration
    test_config = {
        'relief': {
            'cut_depth': 1.0,
            'base_thickness': 5.0,  # Thin base for testing
            'base_margin': 2.0,     # Small margin
            'smoothing_radius': 0.5
        },
        'geometry': {
            'scale_factor': 1.0,
            'mesh_resolution': 0.1,
            'smoothing_iterations': 2
        }
    }
    
    print("✅ Simple test configuration created")
    
    # Create mesh generator
    mesh_gen = MeshGenerator(test_config)
    
    # Create a simple square polygon for testing
    square_coords = [(10, 10), (20, 10), (20, 20), (10, 20)]
    square_polygon = Polygon(square_coords)
    
    print(f"Test polygon: {square_polygon.bounds}")
    print(f"Polygon area: {square_polygon.area}")
    print(f"Polygon valid: {square_polygon.is_valid}")
    
    # Test 1: Create base block
    print("\n--- Test 1: Base Block Creation ---")
    layers = [(1, MultiPolygon([square_polygon]))]
    bounds = mesh_gen._calculate_base_bounds(layers)
    print(f"Calculated bounds: {bounds}")
    
    base_mesh = mesh_gen._create_base_block(bounds)
    print(f"Base mesh created:")
    print(f"  - Vertices: {len(base_mesh.vertices)}")
    print(f"  - Faces: {len(base_mesh.faces)}")
    print(f"  - Volume: {base_mesh.volume:.2f}")
    print(f"  - Bounds: {base_mesh.bounds}")
    
    # Test 2: Create cutting mesh
    print("\n--- Test 2: Cutting Mesh Creation ---")
    cut_z = test_config['relief']['base_thickness'] - test_config['relief']['cut_depth']
    cutting_mesh = mesh_gen._polygon_to_cutting_mesh(square_polygon, cut_z, test_config['relief']['cut_depth'])
    
    if cutting_mesh:
        print(f"Cutting mesh created:")
        print(f"  - Vertices: {len(cutting_mesh.vertices)}")
        print(f"  - Faces: {len(cutting_mesh.faces)}")
        print(f"  - Volume: {cutting_mesh.volume:.2f}")
        print(f"  - Bounds: {cutting_mesh.bounds}")
    else:
        print("❌ Cutting mesh creation failed")
        sys.exit(1)
    
    # Test 3: Check if boolean operations are available
    print("\n--- Test 3: Boolean Operations Check ---")
    print(f"Base mesh has 'difference' method: {hasattr(base_mesh, 'difference')}")
    
    if hasattr(base_mesh, 'difference'):
        print("Attempting boolean difference operation...")
        try:
            result_mesh = base_mesh.difference(cutting_mesh)
            if result_mesh is not None and len(result_mesh.vertices) > 0:
                print(f"✅ Boolean difference successful!")
                print(f"Result mesh:")
                print(f"  - Vertices: {len(result_mesh.vertices)}")
                print(f"  - Faces: {len(result_mesh.faces)}")
                print(f"  - Volume: {result_mesh.volume:.2f}")
                print(f"  - Volume reduction: {base_mesh.volume - result_mesh.volume:.2f}")
                
                # Save the result for inspection
                output_path = "/tmp/single_layer_test.stl" if os.path.exists("/tmp") else "single_layer_test.stl"
                result_mesh.export(output_path)
                print(f"Test result saved to: {output_path}")
                
            else:
                print("❌ Boolean difference returned empty result")
        except Exception as e:
            print(f"❌ Boolean difference failed: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("❌ Boolean operations not available in this trimesh version")
        print("This explains why relief cutting isn't working!")
        
        # Alternative approach: manual mesh creation
        print("\n--- Alternative: Manual Relief Creation ---")
        print("We need to implement relief cutting without boolean operations")
        print("Options:")
        print("1. Use mesh subdivision and vertex displacement")
        print("2. Create relief geometry manually")
        print("3. Use external libraries like OpenSCAD")
    
    # Test 4: Try full single layer generation
    print("\n--- Test 4: Full Single Layer Generation ---")
    try:
        single_layer = [(1, MultiPolygon([square_polygon]))]
        relief_mesh = mesh_gen.generate_relief_mesh(single_layer)
        
        print(f"Single layer relief generated:")
        print(f"  - Vertices: {len(relief_mesh.vertices)}")
        print(f"  - Faces: {len(relief_mesh.faces)}")
        print(f"  - Volume: {relief_mesh.volume:.2f}")
        
        # Check if volume is less than base (indicating cutting worked)
        expected_base_volume = (bounds[2] - bounds[0]) * (bounds[3] - bounds[1]) * test_config['relief']['base_thickness']
        print(f"  - Expected base volume: {expected_base_volume:.2f}")
        print(f"  - Volume difference: {expected_base_volume - relief_mesh.volume:.2f}")
        
        if relief_mesh.volume < expected_base_volume:
            print("✅ Relief cutting appears to have worked!")
        else:
            print("❌ No volume reduction - relief cutting may have failed")
            
    except Exception as e:
        print(f"❌ Single layer generation failed: {e}")
        import traceback
        traceback.print_exc()
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Run this test inside the Docker container for full functionality")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()

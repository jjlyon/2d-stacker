#!/usr/bin/env python3
"""
Test OpenSCAD relief generation from examples directory.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path to import relief_generator
sys.path.append(str(Path(__file__).parent.parent))


def main():
    """Main function for OpenSCAD test."""
    try:
        import numpy as np
        from shapely.geometry import Polygon, MultiPolygon
        from generators.openscad_relief import OpenSCADReliefGenerator
        
        print("=== OpenSCAD Relief Test ===")
        print("✅ OpenSCAD relief imports successful")
        
        # Test configuration
        test_config = {
            'relief': {
                'cut_depth': 1.0,
                'base_thickness': 5.0,
                'base_margin': 2.0,
            }
        }
        
        # Create simple test polygon
        square_coords = [(10, 10), (20, 10), (20, 20), (10, 20)]
        square_polygon = Polygon(square_coords)
        
        print(f"Test polygon: {square_polygon.bounds}")
        print(f"Polygon area: {square_polygon.area}")
        
        # Create OpenSCAD generator
        openscad_gen = OpenSCADReliefGenerator(test_config)
        
        # Test bounds calculation
        layers = [(1, MultiPolygon([square_polygon]))]
        bounds = openscad_gen._calculate_bounds(layers)
        print(f"Calculated bounds: {bounds}")
        
        # Test script generation
        script = openscad_gen._create_scad_script(layers, bounds)
        print("\n--- Generated OpenSCAD Script ---")
        print(script)
        print("--- End Script ---\n")
        
        # Test full relief generation
        print("Testing full OpenSCAD relief generation...")
        try:
            relief_mesh = openscad_gen.generate_relief(layers)
            
            if relief_mesh is not None:
                print(f"🎉 OpenSCAD relief generated successfully!")
                print(f"  - Vertices: {len(relief_mesh.vertices)}")
                print(f"  - Faces: {len(relief_mesh.faces)}")
                print(f"  - Volume: {relief_mesh.volume:.2f}")
                print(f"  - Bounds: {relief_mesh.bounds}")
                
                # Calculate expected volume reduction
                base_volume = (bounds[2] - bounds[0]) * (bounds[3] - bounds[1]) * test_config['relief']['base_thickness']
                cut_volume = square_polygon.area * test_config['relief']['cut_depth']
                expected_volume = base_volume - cut_volume
                
                print(f"  - Base volume: {base_volume:.2f}")
                print(f"  - Cut volume: {cut_volume:.2f}")
                print(f"  - Expected volume: {expected_volume:.2f}")
                print(f"  - Actual volume: {relief_mesh.volume:.2f}")
                print(f"  - Volume difference: {abs(relief_mesh.volume - expected_volume):.2f}")
                
                if relief_mesh.volume < base_volume:
                    print("✅ Volume reduction detected - relief cutting worked!")
                    
                    # Save test result
                    output_path = "/app/output/openscad_test_relief.stl"
                    os.makedirs("/app/output", exist_ok=True)
                    relief_mesh.export(output_path)
                    print(f"Test result saved to: {output_path}")
                    
                else:
                    print("⚠️  No volume reduction - check relief cutting")
                    
            else:
                print("❌ OpenSCAD relief generation returned None")
                
        except Exception as e:
            print(f"❌ OpenSCAD relief generation failed: {e}")
            import traceback
            traceback.print_exc()
            return 1
            
        return 0
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Run this test inside the Docker container")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

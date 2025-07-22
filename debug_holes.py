#!/usr/bin/env python3
"""
Debug script to understand why holes aren't working.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def debug_svg_parsing():
    """Debug SVG parsing to see what polygons are extracted."""
    
    print("=== Debugging SVG Parsing ===")
    
    # Test with our sample hole file
    test_file = "input/holes_test_1.svg"
    
    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found")
        print("Run: python3 test_svg_holes.py to create test files")
        return
    
    print(f"📁 Testing file: {test_file}")
    
    # Read the SVG content
    with open(test_file, 'r') as f:
        content = f.read()
    
    print(f"\n📄 SVG Content:")
    print(content)
    
    # Count shapes
    rect_count = content.count('<rect')
    circle_count = content.count('<circle')
    print(f"\n📊 Shape count: {rect_count} rectangles, {circle_count} circles")
    
    # Try to parse with our SVG parser (if dependencies available)
    try:
        from parsers.svg_parser import SVGParser
        parser = SVGParser()
        polygons = parser.parse(test_file)
        
        print(f"\n🔍 Parsed polygons: {len(polygons)}")
        for i, poly in enumerate(polygons):
            print(f"  Polygon {i}: area={poly.area:.1f}, bounds={poly.bounds}")
            
        # Test hole processing
        if len(polygons) >= 2:
            print(f"\n🕳️  Testing hole processing...")
            
            # Mock the relief generator for testing
            from relief_generator import ReliefGenerator
            import yaml
            
            config = {
                'processing': {
                    'min_area_threshold': 0.1,
                    'union_overlapping': False,
                    'process_holes': True
                }
            }
            
            generator = ReliefGenerator.__new__(ReliefGenerator)
            generator.config = config
            
            # Test containment
            for i, poly1 in enumerate(polygons):
                for j, poly2 in enumerate(polygons):
                    if i != j:
                        contains = generator._polygon_contains(poly1, poly2)
                        print(f"    Polygon {i} contains Polygon {j}: {contains}")
            
            # Process holes
            processed = generator._process_holes_even_odd(polygons)
            print(f"\n✅ Processed result: {len(processed)} polygons")
            
            for i, poly in enumerate(processed):
                holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
                print(f"  Result {i}: area={poly.area:.1f}, holes={holes_count}")
        
    except ImportError as e:
        print(f"⚠️  Cannot test parsing (missing dependencies): {e}")
    except Exception as e:
        print(f"❌ Parsing test failed: {e}")

def debug_manual_polygons():
    """Debug with manually created polygons to isolate the issue."""
    
    print(f"\n=== Debugging Manual Polygons ===")
    
    try:
        from shapely.geometry import Polygon
        from relief_generator import ReliefGenerator
        
        # Create test polygons manually (simulating SVG parsing result)
        outer = Polygon([(20, 20), (180, 20), (180, 180), (20, 180), (20, 20)])
        inner = Polygon([(60, 60), (140, 60), (140, 140), (60, 140), (60, 60)])
        
        print(f"📐 Manual polygons:")
        print(f"  Outer: area={outer.area:.1f}, bounds={outer.bounds}")
        print(f"  Inner: area={inner.area:.1f}, bounds={inner.bounds}")
        print(f"  Outer contains inner: {outer.contains(inner)}")
        
        # Test hole processing
        config = {
            'processing': {
                'min_area_threshold': 0.1,
                'union_overlapping': False,
                'process_holes': True
            }
        }
        
        generator = ReliefGenerator.__new__(ReliefGenerator)
        generator.config = config
        
        processed = generator._process_holes_even_odd([outer, inner])
        
        print(f"\n✅ Manual processing result: {len(processed)} polygons")
        for i, poly in enumerate(processed):
            holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
            print(f"  Result {i}: area={poly.area:.1f}, holes={holes_count}")
            
            if holes_count > 0:
                print(f"    🕳️  Has holes! This should work in OpenSCAD")
            else:
                print(f"    ❌ No holes detected")
        
    except ImportError as e:
        print(f"⚠️  Cannot test manual polygons (missing dependencies): {e}")
    except Exception as e:
        print(f"❌ Manual polygon test failed: {e}")

def debug_openscad_generation():
    """Debug OpenSCAD script generation."""
    
    print(f"\n=== Debugging OpenSCAD Generation ===")
    
    try:
        from shapely.geometry import Polygon
        from generators.openscad_relief import OpenSCADReliefGenerator
        
        # Create a polygon with hole manually
        outer_coords = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
        hole_coords = [(3, 3), (7, 3), (7, 7), (3, 7), (3, 3)]
        
        polygon_with_hole = Polygon(outer_coords, [hole_coords])
        
        print(f"🔧 Test polygon with hole:")
        print(f"  Area: {polygon_with_hole.area:.1f}")
        print(f"  Holes: {len(polygon_with_hole.interiors)}")
        
        # Test OpenSCAD generation
        config = {
            'relief': {
                'cut_depth': 1.0,
                'base_thickness': 10.0,
                'base_margin': 5.0
            }
        }
        
        openscad_gen = OpenSCADReliefGenerator(config)
        script_part = openscad_gen._generate_polygon_with_holes(polygon_with_hole, 0)
        
        print(f"\n📝 Generated OpenSCAD code:")
        print(script_part)
        
        if "difference()" in script_part:
            print(f"✅ OpenSCAD correctly uses difference() for holes")
        else:
            print(f"❌ OpenSCAD should use difference() for holes")
        
    except ImportError as e:
        print(f"⚠️  Cannot test OpenSCAD generation (missing dependencies): {e}")
    except Exception as e:
        print(f"❌ OpenSCAD generation test failed: {e}")

if __name__ == "__main__":
    debug_svg_parsing()
    debug_manual_polygons()
    debug_openscad_generation()
    
    print(f"\n🎯 Summary:")
    print(f"This debug script helps identify where the holes processing breaks down:")
    print(f"1. SVG parsing - Are shapes extracted correctly?")
    print(f"2. Hole processing - Is containment detected?")
    print(f"3. OpenSCAD generation - Are holes in the script?")
    print(f"\nRun this script to see which step is failing.")

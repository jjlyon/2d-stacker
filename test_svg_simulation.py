#!/usr/bin/env python3
"""
Simulate SVG parsing to identify the holes issue.
This creates the exact polygons that would come from our test SVG files.
"""

def simulate_svg_parsing():
    """Simulate what the SVG parser should extract from holes_test_1.svg"""
    
    print("=== Simulating SVG Parsing ===")
    
    # Our test SVG has:
    # <rect x="20" y="20" width="160" height="160" fill="black"/>  <!-- Outer -->
    # <rect x="60" y="60" width="80" height="80" fill="white"/>    <!-- Inner -->
    
    # This should create these polygons:
    outer_coords = [(20, 20), (180, 20), (180, 180), (20, 180), (20, 20)]
    inner_coords = [(60, 60), (140, 60), (140, 140), (60, 140), (60, 60)]
    
    print(f"Expected polygons from SVG:")
    print(f"  Outer rectangle: {outer_coords}")
    print(f"  Inner rectangle: {inner_coords}")
    
    # Calculate areas and bounds manually
    outer_area = 160 * 160  # 25600
    inner_area = 80 * 80    # 6400
    outer_bounds = (20, 20, 180, 180)
    inner_bounds = (60, 60, 140, 140)
    
    print(f"\nExpected properties:")
    print(f"  Outer: area={outer_area}, bounds={outer_bounds}")
    print(f"  Inner: area={inner_area}, bounds={inner_bounds}")
    
    # Test containment manually
    def bounds_contains(outer_bounds, inner_bounds):
        ox1, oy1, ox2, oy2 = outer_bounds
        ix1, iy1, ix2, iy2 = inner_bounds
        return ox1 < ix1 and oy1 < iy1 and ox2 > ix2 and oy2 > iy2
    
    contains = bounds_contains(outer_bounds, inner_bounds)
    print(f"  Outer contains inner: {contains}")
    
    if not contains:
        print(f"❌ PROBLEM: Outer should contain inner!")
        return False
    
    print(f"✅ Containment relationship is correct")
    return True

def test_with_shapely():
    """Test with actual Shapely polygons if available."""
    
    print(f"\n=== Testing with Shapely (if available) ===")
    
    try:
        from shapely.geometry import Polygon
        
        # Create the exact polygons from our SVG
        outer = Polygon([(20, 20), (180, 20), (180, 180), (20, 180), (20, 20)])
        inner = Polygon([(60, 60), (140, 60), (140, 140), (60, 140), (60, 60)])
        
        print(f"Shapely polygons:")
        print(f"  Outer: area={outer.area}, bounds={outer.bounds}")
        print(f"  Inner: area={inner.area}, bounds={inner.bounds}")
        print(f"  Outer contains inner: {outer.contains(inner)}")
        print(f"  Outer intersects inner: {outer.intersects(inner)}")
        print(f"  Inner within outer: {inner.within(outer)}")
        
        if not outer.contains(inner):
            print(f"❌ PROBLEM: Shapely says outer doesn't contain inner!")
            return False
        
        # Test our hole processing
        from relief_generator import ReliefGenerator
        
        config = {
            'processing': {
                'min_area_threshold': 0.1,
                'union_overlapping': False,
                'process_holes': True
            }
        }
        
        generator = ReliefGenerator.__new__(ReliefGenerator)
        generator.config = config
        
        print(f"\nTesting hole processing...")
        processed = generator._process_holes_even_odd([outer, inner])
        
        print(f"Processed result: {len(processed)} polygons")
        for i, poly in enumerate(processed):
            holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
            print(f"  Polygon {i}: area={poly.area:.1f}, holes={holes_count}")
            
            if holes_count > 0:
                print(f"  ✅ SUCCESS: Polygon has holes!")
                return True
            else:
                print(f"  ❌ PROBLEM: No holes detected!")
                return False
        
    except ImportError:
        print(f"⚠️  Shapely not available, skipping test")
        return None
    except Exception as e:
        print(f"❌ Shapely test failed: {e}")
        return False

def test_svg_file_parsing():
    """Test actual SVG file parsing if possible."""
    
    print(f"\n=== Testing Actual SVG File Parsing ===")
    
    test_file = "input/holes_test_1.svg"
    
    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found")
        print(f"Run: python3 test_svg_holes.py to create it")
        return False
    
    try:
        from parsers.svg_parser import SVGParser
        
        parser = SVGParser()
        polygons = parser.parse(test_file)
        
        print(f"SVG parser result: {len(polygons)} polygons")
        
        if len(polygons) != 2:
            print(f"❌ PROBLEM: Expected 2 polygons, got {len(polygons)}")
            return False
        
        for i, poly in enumerate(polygons):
            print(f"  Polygon {i}: area={poly.area:.1f}, bounds={poly.bounds}")
        
        # Test containment
        if len(polygons) == 2:
            poly1, poly2 = polygons
            contains_12 = poly1.contains(poly2)
            contains_21 = poly2.contains(poly1)
            
            print(f"  Polygon 0 contains Polygon 1: {contains_12}")
            print(f"  Polygon 1 contains Polygon 0: {contains_21}")
            
            if not (contains_12 or contains_21):
                print(f"❌ PROBLEM: No containment relationship detected!")
                return False
            
            print(f"✅ Containment relationship found")
            return True
        
    except ImportError:
        print(f"⚠️  SVG parser dependencies not available")
        return None
    except Exception as e:
        print(f"❌ SVG parsing test failed: {e}")
        return False

if __name__ == "__main__":
    import os
    
    print("This script diagnoses why holes aren't working in the relief generator.")
    print("It tests each step of the process to find where it breaks down.\n")
    
    # Test 1: Basic geometry
    step1 = simulate_svg_parsing()
    
    # Test 2: Shapely integration
    step2 = test_with_shapely()
    
    # Test 3: SVG file parsing
    step3 = test_svg_file_parsing()
    
    print(f"\n🎯 Diagnosis Summary:")
    print(f"  Step 1 - Basic geometry: {'✅' if step1 else '❌'}")
    print(f"  Step 2 - Shapely integration: {'✅' if step2 else '❌' if step2 is False else '⚠️'}")
    print(f"  Step 3 - SVG file parsing: {'✅' if step3 else '❌' if step3 is False else '⚠️'}")
    
    if step1 and step2 and step3:
        print(f"\n🎉 All tests passed! Holes should be working.")
    elif step1 and step2:
        print(f"\n🔍 Core logic works, but SVG parsing may have issues.")
    elif step1:
        print(f"\n🔍 Basic geometry is correct, but Shapely integration has issues.")
    else:
        print(f"\n❌ Basic geometry logic is incorrect.")
    
    print(f"\nTo fix holes not appearing:")
    print(f"1. Ensure config.yaml has 'process_holes: true'")
    print(f"2. Check that SVG shapes are properly nested")
    print(f"3. Verify containment relationships are detected")
    print(f"4. Test with simple shapes first")

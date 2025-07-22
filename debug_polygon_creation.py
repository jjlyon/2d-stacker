#!/usr/bin/env python3
"""
Debug polygon creation methods to see which ones are failing.
"""

import xml.etree.ElementTree as ET
import os

def test_polygon_creation_methods():
    """Test each polygon creation method individually."""
    
    print("=== Testing Polygon Creation Methods ===")
    
    # Create a simple test SVG with all element types
    test_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
  <rect x="20" y="20" width="40" height="40" fill="black"/>
  <rect x="80" y="20" width="40" height="40" fill="white"/>
  <circle cx="40" cy="80" r="20" fill="black"/>
  <circle cx="100" cy="80" r="20" fill="white"/>
  <path d="M 20 140 L 60 140 L 60 180 L 20 180 Z" fill="black"/>
  <path d="M 80 140 L 120 140 L 120 180 L 80 180 Z" fill="white"/>
</svg>'''
    
    with open("debug_polygon_test.svg", 'w') as f:
        f.write(test_svg)
    
    try:
        tree = ET.parse("debug_polygon_test.svg")
        root = tree.getroot()
        
        # Test rectangle parsing
        print(f"\n🔧 Testing Rectangle Parsing:")
        rects = root.findall('.//rect')
        for i, rect in enumerate(rects):
            fill = rect.get('fill', 'default')
            x = rect.get('x')
            y = rect.get('y')
            width = rect.get('width')
            height = rect.get('height')
            
            print(f"  Rect {i+1}: x={x}, y={y}, w={width}, h={height}, fill={fill}")
            
            # Test the parsing method logic manually
            try:
                x_val = float(x)
                y_val = float(y)
                w_val = float(width)
                h_val = float(height)
                
                if w_val <= 0 or h_val <= 0:
                    print(f"    ❌ Invalid dimensions: width={w_val}, height={h_val}")
                else:
                    points = [
                        (x_val, y_val),
                        (x_val + w_val, y_val),
                        (x_val + w_val, y_val + h_val),
                        (x_val, y_val + h_val),
                        (x_val, y_val)
                    ]
                    print(f"    ✅ Would create polygon with {len(points)} points")
                    print(f"       Points: {points}")
            except Exception as e:
                print(f"    ❌ Error parsing rectangle: {e}")
        
        # Test circle parsing
        print(f"\n🔧 Testing Circle Parsing:")
        circles = root.findall('.//circle')
        for i, circle in enumerate(circles):
            fill = circle.get('fill', 'default')
            cx = circle.get('cx')
            cy = circle.get('cy')
            r = circle.get('r')
            
            print(f"  Circle {i+1}: cx={cx}, cy={cy}, r={r}, fill={fill}")
            
            try:
                cx_val = float(cx)
                cy_val = float(cy)
                r_val = float(r)
                
                if r_val <= 0:
                    print(f"    ❌ Invalid radius: {r_val}")
                else:
                    print(f"    ✅ Would create polygon with ~32 points around center ({cx_val}, {cy_val})")
            except Exception as e:
                print(f"    ❌ Error parsing circle: {e}")
        
        # Test path parsing
        print(f"\n🔧 Testing Path Parsing:")
        paths = root.findall('.//path')
        for i, path in enumerate(paths):
            fill = path.get('fill', 'default')
            d = path.get('d', '')
            
            print(f"  Path {i+1}: d='{d}', fill={fill}")
            
            if not d:
                print(f"    ❌ Empty path data")
            else:
                print(f"    ⚠️  Path parsing requires svgpathtools (can't test without dependencies)")
                print(f"       Path data looks valid: {len(d)} characters")
        
    except Exception as e:
        print(f"❌ Error testing polygon creation: {e}")
    
    finally:
        try:
            os.remove("debug_polygon_test.svg")
        except:
            pass

def test_coordinate_systems():
    """Test if there are coordinate system issues."""
    
    print(f"\n=== Testing Coordinate Systems ===")
    
    # Check the actual SVG files for coordinate ranges
    test_files = [
        ("input/holes_simple_1.svg", "Simple test"),
        ("input/comprehensive_test_1.svg", "Complex test")
    ]
    
    for file_path, description in test_files:
        if not os.path.exists(file_path):
            continue
            
        print(f"\n📄 {description} ({file_path}):")
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            viewbox = root.get('viewBox', 'Not set')
            width = root.get('width', 'Not set')
            height = root.get('height', 'Not set')
            
            print(f"   ViewBox: {viewbox}")
            print(f"   Width/Height: {width} x {height}")
            
            # Check coordinate ranges
            all_coords = []
            
            for rect in root.findall('.//rect'):
                try:
                    x = float(rect.get('x', 0))
                    y = float(rect.get('y', 0))
                    w = float(rect.get('width', 0))
                    h = float(rect.get('height', 0))
                    all_coords.extend([x, y, x+w, y+h])
                except:
                    pass
            
            for circle in root.findall('.//circle'):
                try:
                    cx = float(circle.get('cx', 0))
                    cy = float(circle.get('cy', 0))
                    r = float(circle.get('r', 0))
                    all_coords.extend([cx-r, cy-r, cx+r, cy+r])
                except:
                    pass
            
            if all_coords:
                min_coord = min(all_coords)
                max_coord = max(all_coords)
                print(f"   Coordinate range: {min_coord:.1f} to {max_coord:.1f}")
                
                if min_coord < 0:
                    print(f"   ⚠️  Has negative coordinates")
                if max_coord > 1000:
                    print(f"   ⚠️  Has very large coordinates")
            
        except Exception as e:
            print(f"   ❌ Error analyzing coordinates: {e}")

def main():
    """Main diagnostic function."""
    
    print("🔍 Polygon Creation Diagnostic")
    print("=" * 40)
    
    test_polygon_creation_methods()
    test_coordinate_systems()
    
    print(f"\n🎯 Diagnostic Summary:")
    print(f"   This script tests the individual polygon creation methods")
    print(f"   to see if rectangles, circles, or paths are failing.")
    print(f"   ")
    print(f"   Since circles work but rectangles/paths don't:")
    print(f"   1. Rectangle parsing might have coordinate issues")
    print(f"   2. Path parsing might fail due to missing svgpathtools")
    print(f"   3. Coordinate system mismatches")
    print(f"   4. Polygon validation failures")
    
    print(f"\n🔧 Likely Issues:")
    print(f"   1. **Path parsing**: svgpathtools import might be failing silently")
    print(f"   2. **Rectangle parsing**: Coordinate conversion issues")
    print(f"   3. **Polygon validation**: Created polygons might be invalid")
    print(f"   4. **Containment detection**: Shapes not detected as contained")
    
    print(f"\n🚀 Next Steps:")
    print(f"   1. Check Docker logs for import errors")
    print(f"   2. Add debug prints to polygon creation methods")
    print(f"   3. Test with simpler coordinate values")
    print(f"   4. Verify containment detection is working")

if __name__ == "__main__":
    main()

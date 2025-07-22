#!/usr/bin/env python3
"""
Debug script to see exactly what elements are being parsed from SVG files.
"""

import xml.etree.ElementTree as ET
import os

def analyze_svg_file(file_path):
    """Analyze an SVG file to see what elements it contains."""
    
    print(f"\n=== Analyzing {file_path} ===")
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Handle namespaces
        namespaces = {'svg': 'http://www.w3.org/2000/svg'}
        if root.tag.startswith('{'):
            ns = root.tag.split('}')[0] + '}'
            namespaces['svg'] = ns[1:-1]
        
        print(f"📄 Root element: {root.tag}")
        print(f"📐 Viewbox: {root.get('viewBox', 'Not set')}")
        print(f"📏 Width/Height: {root.get('width', 'Not set')} x {root.get('height', 'Not set')}")
        
        # Find all elements
        all_elements = []
        
        # Rectangles
        for rect in root.findall('.//rect', namespaces) + root.findall('.//svg:rect', namespaces):
            fill = rect.get('fill', 'default')
            x = rect.get('x', '0')
            y = rect.get('y', '0')
            width = rect.get('width', '0')
            height = rect.get('height', '0')
            rx = rect.get('rx', '0')
            all_elements.append({
                'type': 'rect',
                'fill': fill,
                'coords': f"x={x}, y={y}, w={width}, h={height}, rx={rx}",
                'is_hole': fill.lower() in ['white', 'none', 'transparent']
            })
        
        # Circles
        for circle in root.findall('.//circle', namespaces) + root.findall('.//svg:circle', namespaces):
            fill = circle.get('fill', 'default')
            cx = circle.get('cx', '0')
            cy = circle.get('cy', '0')
            r = circle.get('r', '0')
            all_elements.append({
                'type': 'circle',
                'fill': fill,
                'coords': f"cx={cx}, cy={cy}, r={r}",
                'is_hole': fill.lower() in ['white', 'none', 'transparent']
            })
        
        # Ellipses
        for ellipse in root.findall('.//ellipse', namespaces) + root.findall('.//svg:ellipse', namespaces):
            fill = ellipse.get('fill', 'default')
            cx = ellipse.get('cx', '0')
            cy = ellipse.get('cy', '0')
            rx = ellipse.get('rx', '0')
            ry = ellipse.get('ry', '0')
            all_elements.append({
                'type': 'ellipse',
                'fill': fill,
                'coords': f"cx={cx}, cy={cy}, rx={rx}, ry={ry}",
                'is_hole': fill.lower() in ['white', 'none', 'transparent']
            })
        
        # Paths
        for path in root.findall('.//path', namespaces) + root.findall('.//svg:path', namespaces):
            fill = path.get('fill', 'default')
            d = path.get('d', '')
            all_elements.append({
                'type': 'path',
                'fill': fill,
                'coords': f"d='{d[:50]}{'...' if len(d) > 50 else ''}'",
                'is_hole': fill.lower() in ['white', 'none', 'transparent']
            })
        
        # Polygons
        for polygon in root.findall('.//polygon', namespaces) + root.findall('.//svg:polygon', namespaces):
            fill = polygon.get('fill', 'default')
            points = polygon.get('points', '')
            all_elements.append({
                'type': 'polygon',
                'fill': fill,
                'coords': f"points='{points[:50]}{'...' if len(points) > 50 else ''}'",
                'is_hole': fill.lower() in ['white', 'none', 'transparent']
            })
        
        print(f"\n📊 Found {len(all_elements)} elements:")
        
        solid_count = 0
        hole_count = 0
        
        for i, elem in enumerate(all_elements):
            status = "🕳️  HOLE" if elem['is_hole'] else "🟫 SOLID"
            print(f"  {i+1}. {elem['type'].upper()}: fill='{elem['fill']}' {status}")
            print(f"     {elem['coords']}")
            
            if elem['is_hole']:
                hole_count += 1
            else:
                solid_count += 1
        
        print(f"\n📈 Summary:")
        print(f"   Solid elements: {solid_count}")
        print(f"   Hole elements: {hole_count}")
        print(f"   Total elements: {len(all_elements)}")
        
        # Check for potential issues
        if hole_count == 0:
            print(f"   ⚠️  No holes detected - check fill colors")
        elif solid_count == 0:
            print(f"   ⚠️  No solid elements - need at least one solid base")
        else:
            print(f"   ✅ Good mix of solid and hole elements")
        
        return all_elements
        
    except Exception as e:
        print(f"❌ Error analyzing SVG: {e}")
        return []

def test_element_parsing_methods():
    """Test if our parsing methods can handle the elements correctly."""
    
    print(f"\n=== Testing Element Parsing Methods ===")
    
    # Test rectangle parsing
    print(f"\n🔧 Testing Rectangle Parsing:")
    test_rect_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
  <rect x="20" y="20" width="160" height="160" fill="black"/>
  <rect x="60" y="60" width="80" height="80" fill="white"/>
</svg>'''
    
    with open("debug_rect_test.svg", 'w') as f:
        f.write(test_rect_svg)
    
    analyze_svg_file("debug_rect_test.svg")
    
    # Test path parsing
    print(f"\n🔧 Testing Path Parsing:")
    test_path_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
  <rect x="20" y="20" width="160" height="160" fill="black"/>
  <path d="M 60 60 L 140 60 L 140 140 L 60 140 Z" fill="white"/>
</svg>'''
    
    with open("debug_path_test.svg", 'w') as f:
        f.write(test_path_svg)
    
    analyze_svg_file("debug_path_test.svg")
    
    # Clean up
    try:
        os.remove("debug_rect_test.svg")
        os.remove("debug_path_test.svg")
    except:
        pass

def main():
    """Main diagnostic function."""
    
    print("🔍 SVG Element Parsing Diagnostic")
    print("=" * 50)
    
    # Test files that are having issues
    test_files = [
        "input/test_1.svg",
        "input/comprehensive_test_1.svg",
        "input/holes_simple_1.svg"
    ]
    
    for file_path in test_files:
        analyze_svg_file(file_path)
    
    # Test our parsing methods
    test_element_parsing_methods()
    
    print(f"\n🎯 Diagnostic Summary:")
    print(f"   This script shows exactly what elements are in each SVG file")
    print(f"   and whether they should be detected as holes or solids.")
    print(f"   ")
    print(f"   If circles work but rectangles/paths don't, the issue is likely:")
    print(f"   1. Rectangle parsing method has a bug")
    print(f"   2. Path parsing method has a bug") 
    print(f"   3. Coordinate system or bounds calculation issues")
    print(f"   4. Polygon creation from parsed elements fails")
    
    print(f"\n🔧 Next Steps:")
    print(f"   1. Check if elements are being detected correctly above")
    print(f"   2. If detection is correct, the issue is in polygon creation")
    print(f"   3. If detection is wrong, the issue is in element parsing")
    print(f"   4. Test with Docker to see actual console output")

if __name__ == "__main__":
    main()

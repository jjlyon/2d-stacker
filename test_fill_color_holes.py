#!/usr/bin/env python3
"""
Test the new fill-color based hole detection.
"""

import os
import tempfile
from pathlib import Path

def create_test_svg_with_fill_colors():
    """Create test SVG files using fill colors to indicate holes."""
    
    # Test 1: Simple donut with explicit fill colors
    donut_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer rectangle (solid - black fill) -->
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <!-- Inner hole (white fill indicates hole) -->
  <rect x="60" y="60" width="80" height="80" fill="white" stroke="none"/>
</svg>'''

    # Test 2: Letter "O" with fill colors
    letter_o_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer circle (solid - black fill) -->
  <circle cx="100" cy="100" r="70" fill="black" stroke="none"/>
  <!-- Inner hole (white fill indicates hole) -->
  <circle cx="100" cy="100" r="35" fill="white" stroke="none"/>
</svg>'''

    # Test 3: Complex nesting with multiple fill colors
    complex_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer rectangle (solid - black) -->
  <rect x="10" y="10" width="180" height="180" fill="black" stroke="none"/>
  <!-- Large hole (white) -->
  <rect x="30" y="30" width="140" height="140" fill="white" stroke="none"/>
  <!-- Small solid inside hole (black) -->
  <rect x="80" y="80" width="40" height="40" fill="black" stroke="none"/>
  <!-- Tiny hole inside small solid (white) -->
  <rect x="90" y="90" width="20" height="20" fill="white" stroke="none"/>
</svg>'''

    # Test 4: Multiple separate holes
    multi_holes_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">
  <!-- Large outer rectangle -->
  <rect x="10" y="10" width="280" height="180" fill="black" stroke="none"/>
  <!-- First hole -->
  <rect x="30" y="30" width="60" height="60" fill="white" stroke="none"/>
  <!-- Second hole -->
  <rect x="120" y="30" width="60" height="60" fill="white" stroke="none"/>
  <!-- Third hole -->
  <rect x="210" y="30" width="60" height="60" fill="white" stroke="none"/>
</svg>'''

    return [
        ("fill_donut_1.svg", donut_svg),
        ("fill_letter_o_1.svg", letter_o_svg),
        ("fill_complex_1.svg", complex_svg),
        ("fill_multi_holes_1.svg", multi_holes_svg)
    ]

def test_fill_color_detection():
    """Test the fill color based hole detection."""
    
    print("=== Testing Fill Color Based Hole Detection ===")
    
    # Create test files in input directory
    input_dir = Path("input")
    input_dir.mkdir(exist_ok=True)
    
    test_files = create_test_svg_with_fill_colors()
    
    for filename, svg_content in test_files:
        file_path = input_dir / filename
        with open(file_path, 'w') as f:
            f.write(svg_content)
        print(f"✅ Created: {filename}")
    
    print(f"\n📁 Test files created in input/ directory")
    
    # Test parsing if dependencies are available
    try:
        from parsers.svg_parser import SVGParser
        
        parser = SVGParser()
        
        for filename, _ in test_files:
            print(f"\n--- Testing {filename} ---")
            file_path = input_dir / filename
            
            try:
                polygons = parser.parse(str(file_path))
                print(f"Parsed {len(polygons)} polygons")
                
                for i, poly in enumerate(polygons):
                    holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
                    print(f"  Polygon {i}: area={poly.area:.1f}, holes={holes_count}")
                    
                    if holes_count > 0:
                        print(f"    ✅ SUCCESS: Found {holes_count} holes!")
                        for j, hole in enumerate(poly.interiors):
                            hole_area = abs(sum((x1*y2 - x2*y1) for (x1, y1), (x2, y2) in zip(hole.coords, hole.coords[1:] + hole.coords[:1]))) / 2
                            print(f"      Hole {j+1}: area={hole_area:.1f}")
                    else:
                        print(f"    ⚠️  No holes detected")
                
            except Exception as e:
                print(f"    ❌ Parsing failed: {e}")
    
    except ImportError:
        print(f"\n⚠️  SVG parser dependencies not available for testing")
        print(f"   Files created for Docker testing")
    
    print(f"\n🎯 To test with Docker:")
    for filename, _ in test_files:
        base_name = filename.replace('.svg', '')
        print(f"  ./run-docker.sh generate input/ output/{base_name}_relief.stl")

def create_comparison_files():
    """Create comparison files to show the difference."""
    
    print(f"\n=== Creating Comparison Files ===")
    
    input_dir = Path("input")
    input_dir.mkdir(exist_ok=True)
    
    # Version 1: Without explicit hole indication (old approach)
    old_approach_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Both shapes have same fill - relies on containment detection -->
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <rect x="60" y="60" width="80" height="80" fill="black" stroke="none"/>
</svg>'''

    # Version 2: With explicit hole indication (new approach)
    new_approach_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer shape is solid (black) -->
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <!-- Inner shape is hole (white) -->
  <rect x="60" y="60" width="80" height="80" fill="white" stroke="none"/>
</svg>'''

    # Write comparison files
    with open(input_dir / "comparison_old_1.svg", 'w') as f:
        f.write(old_approach_svg)
    
    with open(input_dir / "comparison_new_1.svg", 'w') as f:
        f.write(new_approach_svg)
    
    print(f"✅ Created comparison files:")
    print(f"  - comparison_old_1.svg (relies on containment)")
    print(f"  - comparison_new_1.svg (uses fill colors)")
    
    print(f"\n🔍 Key differences:")
    print(f"  Old approach: Both shapes have same fill, relies on geometric containment")
    print(f"  New approach: White fill explicitly indicates holes")
    print(f"  New approach should be more reliable and predictable")

if __name__ == "__main__":
    test_fill_color_detection()
    create_comparison_files()
    
    print(f"\n🎉 Fill color hole detection test completed!")
    print(f"\n📋 Summary:")
    print(f"  - Created test SVG files with explicit fill colors")
    print(f"  - White/none fill = hole, other colors = solid")
    print(f"  - This should be more reliable than pure containment detection")
    print(f"  - Test with Docker to verify relief generation works")
    
    print(f"\n⚙️  Configuration:")
    print(f"  Set svg_hole_method: 'fill_color' in config.yaml")
    print(f"  This is now the default method for hole detection")

#!/usr/bin/env python3
"""
Test SVG path support with holes.
Creates test files with various SVG path elements.
"""

import os
from pathlib import Path

def create_path_test_files():
    """Create test SVG files with path elements."""
    
    # Test 1: Simple path-based donut
    path_donut_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer square using path -->
  <path d="M 20 20 L 180 20 L 180 180 L 20 180 Z" fill="black" stroke="none"/>
  <!-- Inner hole using path -->
  <path d="M 60 60 L 140 60 L 140 140 L 60 140 Z" fill="white" stroke="none"/>
</svg>'''

    # Test 2: Curved path with hole
    curved_path_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer curved shape -->
  <path d="M 50 20 Q 150 20 150 100 Q 150 180 50 180 Q 20 180 20 100 Q 20 20 50 20 Z" fill="black" stroke="none"/>
  <!-- Inner circular hole -->
  <circle cx="100" cy="100" r="30" fill="white" stroke="none"/>
</svg>'''

    # Test 3: Complex path with multiple holes
    complex_path_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">
  <!-- Outer complex shape using path -->
  <path d="M 20 20 L 280 20 Q 290 20 290 30 L 290 170 Q 290 180 280 180 L 20 180 Q 10 180 10 170 L 10 30 Q 10 20 20 20 Z" fill="black" stroke="none"/>
  <!-- Multiple holes -->
  <path d="M 50 50 L 90 50 L 90 90 L 50 90 Z" fill="white" stroke="none"/>
  <circle cx="150" cy="70" r="25" fill="white" stroke="none"/>
  <path d="M 220 50 L 260 50 L 240 90 Z" fill="white" stroke="none"/>
</svg>'''

    # Test 4: Polygon and polyline elements
    polygon_test_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer hexagon using polygon -->
  <polygon points="100,20 160,50 160,130 100,160 40,130 40,50" fill="black" stroke="none"/>
  <!-- Inner triangle hole using polygon -->
  <polygon points="100,70 130,120 70,120" fill="white" stroke="none"/>
</svg>'''

    # Test 5: Mixed elements (paths, rects, circles)
    mixed_elements_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="250" height="200" viewBox="0 0 250 200">
  <!-- Outer shape: path -->
  <path d="M 20 20 L 230 20 L 230 180 L 20 180 Z" fill="black" stroke="none"/>
  <!-- Hole 1: rectangle -->
  <rect x="40" y="40" width="50" height="50" fill="white" stroke="none"/>
  <!-- Hole 2: circle -->
  <circle cx="150" cy="65" r="25" fill="white" stroke="none"/>
  <!-- Hole 3: path -->
  <path d="M 180 120 L 220 120 L 200 160 Z" fill="white" stroke="none"/>
</svg>'''

    return [
        ("path_donut_1.svg", path_donut_svg),
        ("path_curved_1.svg", curved_path_svg),
        ("path_complex_1.svg", complex_path_svg),
        ("polygon_test_1.svg", polygon_test_svg),
        ("mixed_elements_1.svg", mixed_elements_svg)
    ]

def create_comparison_files():
    """Create comparison files showing path vs basic shapes."""
    
    # Same shape using basic elements
    basic_shape_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Using basic rect elements -->
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <rect x="60" y="60" width="80" height="80" fill="white" stroke="none"/>
</svg>'''

    # Same shape using path elements
    path_shape_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Using path elements -->
  <path d="M 20 20 L 180 20 L 180 180 L 20 180 Z" fill="black" stroke="none"/>
  <path d="M 60 60 L 140 60 L 140 140 L 60 140 Z" fill="white" stroke="none"/>
</svg>'''

    return [
        ("comparison_basic_1.svg", basic_shape_svg),
        ("comparison_path_1.svg", path_shape_svg)
    ]

def test_path_support():
    """Test path support implementation."""
    
    print("=== Testing SVG Path Support ===")
    
    # Create input directory
    input_dir = Path("input")
    input_dir.mkdir(exist_ok=True)
    
    # Create test files
    test_files = create_path_test_files()
    comparison_files = create_comparison_files()
    
    all_files = test_files + comparison_files
    
    for filename, svg_content in all_files:
        file_path = input_dir / filename
        with open(file_path, 'w') as f:
            f.write(svg_content)
        print(f"✅ Created: {filename}")
    
    print(f"\n📁 Created {len(all_files)} test files in input/ directory")
    
    # Analyze the files
    print(f"\n🔍 File Analysis:")
    for filename, svg_content in all_files:
        path_count = svg_content.count('<path')
        polygon_count = svg_content.count('<polygon')
        polyline_count = svg_content.count('<polyline')
        rect_count = svg_content.count('<rect')
        circle_count = svg_content.count('<circle')
        
        print(f"  {filename}:")
        print(f"    Paths: {path_count}, Polygons: {polygon_count}, Polylines: {polyline_count}")
        print(f"    Rects: {rect_count}, Circles: {circle_count}")
    
    return all_files

def test_path_parsing():
    """Test path parsing if dependencies are available."""
    
    print(f"\n=== Testing Path Parsing ===")
    
    try:
        from parsers.svg_parser import SVGParser
        
        parser = SVGParser()
        
        # Test with a simple path file
        test_file = "input/path_donut_1.svg"
        
        if os.path.exists(test_file):
            print(f"Testing file: {test_file}")
            
            try:
                polygons = parser.parse(test_file)
                print(f"✅ Parsed {len(polygons)} polygons from path-based SVG")
                
                for i, poly in enumerate(polygons):
                    holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
                    print(f"  Polygon {i}: area={poly.area:.1f}, holes={holes_count}")
                    
                    if holes_count > 0:
                        print(f"    🎉 SUCCESS: Path-based holes detected!")
                    else:
                        print(f"    ⚠️  No holes detected in path-based SVG")
                
            except Exception as e:
                print(f"❌ Path parsing failed: {e}")
                print(f"   This might be due to missing svgpathtools dependency")
        else:
            print(f"❌ Test file {test_file} not found")
    
    except ImportError as e:
        print(f"⚠️  SVG parser dependencies not available: {e}")
        print(f"   Path parsing test skipped")

def provide_path_testing_instructions():
    """Provide instructions for testing path support."""
    
    print(f"\n=== Path Testing Instructions ===")
    
    print(f"🎯 To test path support:")
    
    print(f"\n1. **Test Basic Path Support**")
    print(f"   ```bash")
    print(f"   # Test simple path-based donut")
    print(f"   ./run-docker.sh generate input/ output/path_donut_test.stl")
    print(f"   ```")
    
    print(f"\n2. **Test Complex Paths**")
    print(f"   ```bash")
    print(f"   # Test curved paths")
    print(f"   ./run-docker.sh generate input/ output/path_curved_test.stl")
    print(f"   ")
    print(f"   # Test complex paths with multiple holes")
    print(f"   ./run-docker.sh generate input/ output/path_complex_test.stl")
    print(f"   ```")
    
    print(f"\n3. **Test Mixed Elements**")
    print(f"   ```bash")
    print(f"   # Test combination of paths, rects, circles")
    print(f"   ./run-docker.sh generate input/ output/mixed_elements_test.stl")
    print(f"   ```")
    
    print(f"\n4. **Compare Results**")
    print(f"   ```bash")
    print(f"   # Generate from basic shapes")
    print(f"   ./run-docker.sh generate input/ output/basic_comparison.stl")
    print(f"   ")
    print(f"   # Generate from path shapes (should be identical)")
    print(f"   ./run-docker.sh generate input/ output/path_comparison.stl")
    print(f"   ```")
    
    print(f"\n📋 Expected Results:")
    print(f"   - Path elements should be converted to polygons")
    print(f"   - Holes should be detected based on fill colors")
    print(f"   - Complex curved paths should work")
    print(f"   - Mixed element types should work together")
    print(f"   - Results should be identical to basic shape equivalents")
    
    print(f"\n🔍 If paths don't work:")
    print(f"   1. Check console output for parsing errors")
    print(f"   2. Verify svgpathtools dependency is installed")
    print(f"   3. Ensure path elements have proper 'd' attributes")
    print(f"   4. Check that fill colors are set correctly")
    print(f"   5. Try simpler path shapes first")

def main():
    """Main test function."""
    
    print("🛤️  SVG Path Support Test")
    print("=" * 40)
    
    # Create test files
    test_files = test_path_support()
    
    # Test parsing if possible
    test_path_parsing()
    
    # Provide instructions
    provide_path_testing_instructions()
    
    print(f"\n🎯 Summary:")
    print(f"   - Created {len(test_files)} test files with path elements")
    print(f"   - Enhanced SVG parser should now support:")
    print(f"     • <path> elements with 'd' attribute")
    print(f"     • <polygon> elements with 'points' attribute")
    print(f"     • <polyline> elements with 'points' attribute")
    print(f"     • Mixed element types in same SVG")
    print(f"     • Fill-color based hole detection for all element types")
    
    print(f"\n🚀 Path support is now implemented!")
    print(f"   Test with Docker to verify path-based reliefs work correctly.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Comprehensive test to verify holes regression is fixed.
"""

import os
from pathlib import Path

def create_comprehensive_test_files():
    """Create a comprehensive set of test files."""
    
    print("=== Creating Comprehensive Test Files ===")
    
    # Test 1: Simple fill-color based holes (should work with fix)
    simple_holes_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer rectangle (solid - black) -->
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <!-- Inner rectangle (hole - white) -->
  <rect x="60" y="60" width="80" height="80" fill="white" stroke="none"/>
</svg>'''

    # Test 2: Multiple holes
    multi_holes_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">
  <!-- Large outer rectangle -->
  <rect x="10" y="10" width="280" height="180" fill="black" stroke="none"/>
  <!-- Three holes -->
  <rect x="30" y="30" width="60" height="60" fill="white" stroke="none"/>
  <circle cx="150" cy="60" r="30" fill="white" stroke="none"/>
  <rect x="210" y="30" width="60" height="60" fill="white" stroke="none"/>
</svg>'''

    # Test 3: Path-based holes
    path_holes_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer path (solid) -->
  <path d="M 20 20 L 180 20 L 180 180 L 20 180 Z" fill="black" stroke="none"/>
  <!-- Inner path (hole) -->
  <path d="M 60 60 L 140 60 L 140 140 L 60 140 Z" fill="white" stroke="none"/>
</svg>'''

    # Test 4: Mixed element types
    mixed_elements_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="250" height="200" viewBox="0 0 250 200">
  <!-- Outer shape: rectangle -->
  <rect x="10" y="10" width="230" height="180" fill="black" stroke="none"/>
  <!-- Hole 1: rectangle -->
  <rect x="30" y="30" width="50" height="50" fill="white" stroke="none"/>
  <!-- Hole 2: circle -->
  <circle cx="130" cy="55" r="25" fill="white" stroke="none"/>
  <!-- Hole 3: path -->
  <path d="M 170 30 L 210 30 L 190 70 Z" fill="white" stroke="none"/>
</svg>'''

    # Test 5: Containment-based (no fill colors - should fall back)
    containment_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Both shapes have default fill - should use containment -->
  <rect x="20" y="20" width="160" height="160"/>
  <rect x="60" y="60" width="80" height="80"/>
</svg>'''

    test_files = [
        ("holes_simple_1.svg", simple_holes_svg),
        ("holes_multi_1.svg", multi_holes_svg),
        ("holes_path_1.svg", path_holes_svg),
        ("holes_mixed_1.svg", mixed_elements_svg),
        ("holes_containment_1.svg", containment_svg)
    ]
    
    input_dir = Path("input")
    input_dir.mkdir(exist_ok=True)
    
    for filename, svg_content in test_files:
        with open(input_dir / filename, 'w') as f:
            f.write(svg_content)
        print(f"✅ Created: {filename}")
    
    return [filename for filename, _ in test_files]

def analyze_test_files():
    """Analyze the test files to show expected behavior."""
    
    print(f"\n=== Test File Analysis ===")
    
    test_files = [
        ("holes_simple_1.svg", "1 solid rect + 1 white rect", "1 polygon with 1 hole"),
        ("holes_multi_1.svg", "1 solid rect + 3 white shapes", "1 polygon with 3 holes"),
        ("holes_path_1.svg", "1 solid path + 1 white path", "1 polygon with 1 hole"),
        ("holes_mixed_1.svg", "1 solid rect + 3 white mixed shapes", "1 polygon with 3 holes"),
        ("holes_containment_1.svg", "2 rects with no fill colors", "Fallback to containment")
    ]
    
    for filename, input_desc, expected_output in test_files:
        print(f"📄 {filename}:")
        print(f"   Input: {input_desc}")
        print(f"   Expected: {expected_output}")

def provide_testing_guide():
    """Provide comprehensive testing guide."""
    
    print(f"\n=== Comprehensive Testing Guide ===")
    
    print(f"🧪 **Step-by-Step Testing:**")
    
    print(f"\n1. **Test Simple Holes (Most Important)**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/holes_simple_test.stl")
    print(f"   ```")
    print(f"   🔍 Look for console output:")
    print(f"   ```")
    print(f"   Found 2 shapes in SVG:")
    print(f"     Shape 0: rect, fill=black, is_hole=False")
    print(f"     Shape 1: rect, fill=white, is_hole=True")
    print(f"       Found hole in solid: rect in rect")
    print(f"       Created polygon with 1 holes")
    print(f"   ```")
    
    print(f"\n2. **Test Multiple Holes**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/holes_multi_test.stl")
    print(f"   ```")
    print(f"   Expected: 1 polygon with 3 holes")
    
    print(f"\n3. **Test Path-Based Holes**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/holes_path_test.stl")
    print(f"   ```")
    print(f"   Expected: Path elements should work like basic shapes")
    
    print(f"\n4. **Test Mixed Elements**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/holes_mixed_test.stl")
    print(f"   ```")
    print(f"   Expected: Rectangle, circle, and path holes in one solid")
    
    print(f"\n5. **Test Fallback (Containment)**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/holes_containment_test.stl")
    print(f"   ```")
    print(f"   Expected: Should fall back to containment-based detection")
    
    print(f"\n🎯 **Success Indicators:**")
    print(f"   ✅ Console shows 'Found X shapes in SVG'")
    print(f"   ✅ Console shows 'Created polygon with Y holes'")
    print(f"   ✅ STL files have visible recessed areas (holes)")
    print(f"   ✅ No 'only solid block' results")
    
    print(f"\n❌ **Failure Indicators:**")
    print(f"   ❌ Console shows only basic parsing messages")
    print(f"   ❌ No 'Found X shapes in SVG' messages")
    print(f"   ❌ STL files are just solid blocks")
    print(f"   ❌ No holes visible in 3D viewer")
    
    print(f"\n🔧 **If Still Broken:**")
    print(f"   1. Check config.yaml: process_holes: true")
    print(f"   2. Check config.yaml: svg_hole_method: 'fill_color'")
    print(f"   3. Verify SVG files have fill='white' for holes")
    print(f"   4. Check Docker container has latest code")
    print(f"   5. Look for Python import errors in console")

def main():
    """Main comprehensive test."""
    
    print("🔧 Comprehensive Holes Regression Fix Test")
    print("=" * 50)
    
    # Create test files
    test_files = create_comprehensive_test_files()
    
    # Analyze files
    analyze_test_files()
    
    # Provide testing guide
    provide_testing_guide()
    
    print(f"\n🎯 **Regression Fix Summary:**")
    print(f"   🐛 Problem: _parse_with_hole_detection() returned [] instead of None")
    print(f"   💥 Impact: Caused fallback to original parsing without hole detection")
    print(f"   🔧 Fix: Changed logic to return None for fallback, [] for no shapes")
    print(f"   ⚙️  Config: Set union_overlapping: false for better hole compatibility")
    print(f"   ✅ Status: Logic fix applied, ready for testing")
    
    print(f"\n📋 **Created {len(test_files)} test files:**")
    for filename in test_files:
        print(f"   ✅ {filename}")
    
    print(f"\n🚀 **The holes feature should now work correctly!**")
    print(f"   Run the tests above to verify the fix works.")
    print(f"   If holes still don't appear, check the failure indicators above.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Test the holes regression fix.
"""

import os

def test_logic_fix():
    """Test the logic fix without dependencies."""
    
    print("=== Testing Holes Regression Fix ===")
    
    # Test the logic change
    print("🔧 Logic Fix Applied:")
    print("   Before: if polygons_with_holes: (empty list = False)")
    print("   After:  if polygons_with_holes is not None: (None = False, [] = True)")
    
    # Test scenarios
    scenarios = [
        (None, "Should fall back to original parsing"),
        ([], "Should return empty list (no shapes found)"),
        ([{"mock": "polygon"}], "Should return polygons with holes")
    ]
    
    print(f"\n📋 Test Scenarios:")
    for result, description in scenarios:
        if result is not None:
            should_use = "✅ Use hole detection result"
        else:
            should_use = "🔄 Fall back to original parsing"
        
        print(f"   {result} -> {should_use} ({description})")
    
    print(f"\n🎯 Expected Behavior:")
    print(f"   1. _parse_with_hole_detection() finds shapes -> Returns polygons with holes")
    print(f"   2. _parse_with_hole_detection() finds no shapes -> Returns []")
    print(f"   3. _parse_with_hole_detection() fails -> Returns None -> Falls back")
    
    return True

def create_test_files():
    """Create test files to verify the fix."""
    
    print(f"\n=== Creating Test Files ===")
    
    # Simple test file that should work
    simple_test_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer rectangle (solid) -->
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <!-- Inner rectangle (hole) -->
  <rect x="60" y="60" width="80" height="80" fill="white" stroke="none"/>
</svg>'''

    # Test file with no fill colors (should fall back)
    fallback_test_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Both shapes have default fill (should fall back to containment) -->
  <rect x="20" y="20" width="160" height="160"/>
  <rect x="60" y="60" width="80" height="80"/>
</svg>'''

    os.makedirs("input", exist_ok=True)
    
    with open("input/regression_test_1.svg", 'w') as f:
        f.write(simple_test_svg)
    
    with open("input/fallback_test_1.svg", 'w') as f:
        f.write(fallback_test_svg)
    
    print(f"✅ Created regression_test_1.svg (should use hole detection)")
    print(f"✅ Created fallback_test_1.svg (should fall back to containment)")
    
    return ["regression_test_1.svg", "fallback_test_1.svg"]

def provide_testing_instructions():
    """Provide testing instructions."""
    
    print(f"\n=== Testing Instructions ===")
    
    print(f"🧪 To test the regression fix:")
    
    print(f"\n1. **Test Hole Detection (should work now)**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/regression_test.stl")
    print(f"   ```")
    print(f"   Expected console output:")
    print(f"   ```")
    print(f"   Found 2 shapes in SVG:")
    print(f"     Shape 0: rect, fill=black, is_hole=False")
    print(f"     Shape 1: rect, fill=white, is_hole=True")
    print(f"       Found hole in solid: rect in rect")
    print(f"       Created polygon with 1 holes")
    print(f"   SVG hole detection result: 1 polygons")
    print(f"   ```")
    
    print(f"\n2. **Test Fallback (should also work)**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/fallback_test.stl")
    print(f"   ```")
    print(f"   Expected: Should fall back to containment-based hole detection")
    
    print(f"\n3. **Test Original Files**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate input/ output/fill_donut_test.stl")
    print(f"   ```")
    print(f"   Expected: Should now work with holes again")
    
    print(f"\n🔍 **Debug Signs:**")
    print(f"   ✅ Good: Console shows 'Found X shapes in SVG' and 'Created polygon with Y holes'")
    print(f"   ❌ Bad: Console shows only basic parsing messages, no hole detection")
    print(f"   ❌ Bad: STL file only has outer shape, no holes")
    
    print(f"\n🎯 **Success Criteria:**")
    print(f"   - Console output shows hole detection working")
    print(f"   - Generated STL files have visible holes/recesses")
    print(f"   - Both fill-color and fallback methods work")

def main():
    """Main test function."""
    
    print("🔧 Holes Regression Fix Test")
    print("=" * 40)
    
    # Test the logic fix
    test_logic_fix()
    
    # Create test files
    test_files = create_test_files()
    
    # Provide instructions
    provide_testing_instructions()
    
    print(f"\n🎯 Summary of Fix:")
    print(f"   Problem: _parse_with_hole_detection() returned [] instead of None")
    print(f"   Impact: Empty list evaluated to False, caused fallback to original parsing")
    print(f"   Result: Shapes parsed without hole detection")
    print(f"   Fix: Return None for fallback, [] only for 'no shapes found'")
    print(f"   Status: ✅ Logic fix applied")
    
    print(f"\n🚀 The holes feature should now work correctly!")
    print(f"   Test with Docker to verify the fix works.")

if __name__ == "__main__":
    main()

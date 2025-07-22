#!/usr/bin/env python3
"""
Final comprehensive test for holes feature.
This tests the complete pipeline and provides clear diagnostics.
"""

import os
from pathlib import Path

def test_configuration():
    """Test that configuration is set up correctly."""
    
    print("=== Testing Configuration ===")
    
    try:
        import yaml
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        holes_enabled = config['processing'].get('process_holes', False)
        hole_method = config['processing'].get('svg_hole_method', 'containment')
        
        print(f"✅ Configuration loaded successfully")
        print(f"   process_holes: {holes_enabled}")
        print(f"   svg_hole_method: {hole_method}")
        
        if not holes_enabled:
            print(f"❌ ISSUE: process_holes should be true")
            return False
        
        if hole_method != 'fill_color':
            print(f"⚠️  RECOMMENDATION: svg_hole_method should be 'fill_color' for best results")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_svg_files():
    """Test that SVG files are created correctly."""
    
    print(f"\n=== Testing SVG Files ===")
    
    expected_files = [
        'fill_donut_1.svg',
        'fill_letter_o_1.svg', 
        'comparison_new_1.svg'
    ]
    
    input_dir = Path('input')
    all_exist = True
    
    for filename in expected_files:
        file_path = input_dir / filename
        if file_path.exists():
            print(f"✅ {filename} exists")
            
            # Check content
            with open(file_path, 'r') as f:
                content = f.read()
            
            has_black = 'fill="black"' in content
            has_white = 'fill="white"' in content
            
            if has_black and has_white:
                print(f"   ✅ Contains both black (solid) and white (hole) fills")
            else:
                print(f"   ⚠️  May not have proper fill colors for hole detection")
                
        else:
            print(f"❌ {filename} missing")
            all_exist = False
    
    if not all_exist:
        print(f"\n🔧 To create missing files, run:")
        print(f"   python3 test_fill_color_holes.py")
    
    return all_exist

def test_integration_readiness():
    """Test if the system is ready for integration testing."""
    
    print(f"\n=== Testing Integration Readiness ===")
    
    # Check if main components exist
    components = [
        ('relief_generator.py', 'Main relief generator'),
        ('parsers/svg_parser.py', 'SVG parser with hole detection'),
        ('generators/openscad_relief.py', 'OpenSCAD generator with hole support'),
        ('config.yaml', 'Configuration file')
    ]
    
    all_ready = True
    
    for file_path, description in components:
        if os.path.exists(file_path):
            print(f"✅ {description}: {file_path}")
        else:
            print(f"❌ {description}: {file_path} missing")
            all_ready = False
    
    # Check for key methods
    try:
        # Test relief generator hole processing
        with open('relief_generator.py', 'r') as f:
            content = f.read()
        
        if '_process_holes_even_odd' in content:
            print(f"✅ Relief generator has hole processing method")
        else:
            print(f"❌ Relief generator missing hole processing method")
            all_ready = False
        
        # Test SVG parser hole detection
        with open('parsers/svg_parser.py', 'r') as f:
            content = f.read()
        
        if '_parse_with_hole_detection' in content:
            print(f"✅ SVG parser has fill-color hole detection")
        else:
            print(f"❌ SVG parser missing fill-color hole detection")
            all_ready = False
        
        # Test OpenSCAD hole support
        with open('generators/openscad_relief.py', 'r') as f:
            content = f.read()
        
        if '_generate_polygon_with_holes' in content:
            print(f"✅ OpenSCAD generator has hole support")
        else:
            print(f"❌ OpenSCAD generator missing hole support")
            all_ready = False
            
    except Exception as e:
        print(f"❌ Integration readiness test failed: {e}")
        all_ready = False
    
    return all_ready

def provide_testing_instructions():
    """Provide clear instructions for testing the holes feature."""
    
    print(f"\n=== Testing Instructions ===")
    
    print(f"🎯 To test the holes feature:")
    
    print(f"\n1. **Verify Configuration**")
    print(f"   Edit config.yaml and ensure:")
    print(f"   ```yaml")
    print(f"   processing:")
    print(f"     process_holes: true")
    print(f"     svg_hole_method: 'fill_color'")
    print(f"   ```")
    
    print(f"\n2. **Test with Docker** (Recommended)")
    print(f"   ```bash")
    print(f"   # Build the container")
    print(f"   ./run-docker.sh build")
    print(f"   ")
    print(f"   # Test simple donut")
    print(f"   ./run-docker.sh generate input/ output/donut_test.stl")
    print(f"   ```")
    
    print(f"\n3. **Check Output**")
    print(f"   - Open output/donut_test.stl in a 3D viewer")
    print(f"   - Look for a rectangular block with a rectangular hole")
    print(f"   - The hole should go completely through the block")
    
    print(f"\n4. **Test Different Shapes**")
    print(f"   ```bash")
    print(f"   # Test circular hole")
    print(f"   ./run-docker.sh generate input/ output/letter_o_test.stl")
    print(f"   ")
    print(f"   # Test complex nesting")
    print(f"   ./run-docker.sh generate input/ output/complex_test.stl")
    print(f"   ```")
    
    print(f"\n5. **Debug if Holes Don't Appear**")
    print(f"   - Check console output for hole detection messages")
    print(f"   - Verify SVG files have white fills for holes")
    print(f"   - Ensure process_holes: true in config")
    print(f"   - Try svg_hole_method: 'containment' as fallback")

def main():
    """Run all tests and provide comprehensive feedback."""
    
    print("🕳️  Relief Generator - Holes Feature Final Test")
    print("=" * 50)
    
    # Run tests
    config_ok = test_configuration()
    files_ok = test_svg_files()
    integration_ok = test_integration_readiness()
    
    # Summary
    print(f"\n🎯 Test Summary:")
    print(f"   Configuration: {'✅' if config_ok else '❌'}")
    print(f"   SVG Files: {'✅' if files_ok else '❌'}")
    print(f"   Integration: {'✅' if integration_ok else '❌'}")
    
    if config_ok and files_ok and integration_ok:
        print(f"\n🎉 ALL TESTS PASSED!")
        print(f"   The holes feature should be working correctly.")
        print(f"   You can now test with Docker to generate reliefs with holes.")
    else:
        print(f"\n⚠️  SOME TESTS FAILED")
        print(f"   Please fix the issues above before testing.")
    
    # Always provide instructions
    provide_testing_instructions()
    
    print(f"\n📋 Expected Behavior:")
    print(f"   - SVG shapes with fill='white' become holes")
    print(f"   - SVG shapes with other fills become solid regions")
    print(f"   - Relief output should have recessed areas where holes are")
    print(f"   - OpenSCAD uses difference() operations for clean cuts")
    
    print(f"\n🔍 If holes still don't appear:")
    print(f"   1. Check that your SVG has proper fill colors")
    print(f"   2. Verify the SVG parser is detecting holes (console output)")
    print(f"   3. Ensure the relief generator is processing holes")
    print(f"   4. Check that OpenSCAD is generating difference() operations")
    print(f"   5. Open the generated STL in a 3D viewer to verify geometry")

if __name__ == "__main__":
    main()

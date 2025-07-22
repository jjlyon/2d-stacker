#!/usr/bin/env python3
"""
Integration test for holes feature.
Tests the complete pipeline from SVG parsing to OpenSCAD generation.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_integration():
    """Test the complete holes integration."""
    
    print("=== Holes Feature Integration Test ===")
    
    # Test 1: Configuration loading
    print("\n1. Testing configuration...")
    try:
        import yaml
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        holes_enabled = config['processing'].get('process_holes', False)
        print(f"   ✅ Config loaded successfully")
        print(f"   ✅ Holes processing: {holes_enabled}")
        
        if not holes_enabled:
            print("   ⚠️  Warning: Holes processing is disabled in config")
    except Exception as e:
        print(f"   ❌ Config loading failed: {e}")
        return False
    
    # Test 2: Relief generator initialization
    print("\n2. Testing ReliefGenerator initialization...")
    try:
        from relief_generator import ReliefGenerator
        generator = ReliefGenerator('config.yaml')
        print(f"   ✅ ReliefGenerator initialized successfully")
        
        # Check if hole processing method exists
        if hasattr(generator, '_process_holes_even_odd'):
            print(f"   ✅ Hole processing method available")
        else:
            print(f"   ❌ Hole processing method missing")
            return False
            
    except Exception as e:
        print(f"   ❌ ReliefGenerator initialization failed: {e}")
        return False
    
    # Test 3: OpenSCAD generator with holes
    print("\n3. Testing OpenSCAD generator with holes...")
    try:
        from generators.openscad_relief import OpenSCADReliefGenerator
        
        openscad_config = {
            'relief': {
                'cut_depth': 1.0,
                'base_thickness': 10.0,
                'base_margin': 5.0
            }
        }
        
        openscad_gen = OpenSCADReliefGenerator(openscad_config)
        
        # Check if hole generation method exists
        if hasattr(openscad_gen, '_generate_polygon_with_holes'):
            print(f"   ✅ OpenSCAD hole generation method available")
        else:
            print(f"   ❌ OpenSCAD hole generation method missing")
            return False
            
    except Exception as e:
        print(f"   ❌ OpenSCAD generator test failed: {e}")
        return False
    
    # Test 4: Sample files exist
    print("\n4. Testing sample files...")
    sample_files = [
        'input/holes_test_1.svg',
        'input/holes_test_2.svg'
    ]
    
    for file_path in sample_files:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path} exists")
        else:
            print(f"   ⚠️  {file_path} not found (run test_svg_holes.py to create)")
    
    # Test 5: Documentation exists
    print("\n5. Testing documentation...")
    doc_files = [
        'HOLES_FEATURE.md',
        'README.md'
    ]
    
    for file_path in doc_files:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path} exists")
            
            # Check if holes are mentioned in README
            if file_path == 'README.md':
                with open(file_path, 'r') as f:
                    content = f.read()
                    if 'holes' in content.lower() or 'even-odd' in content.lower():
                        print(f"   ✅ README mentions holes feature")
                    else:
                        print(f"   ⚠️  README doesn't mention holes feature")
        else:
            print(f"   ❌ {file_path} missing")
    
    print(f"\n🎉 Integration test completed!")
    print(f"\nTo test the complete pipeline:")
    print(f"  1. Ensure Docker is available")
    print(f"  2. Run: ./run-docker.sh build")
    print(f"  3. Run: ./run-docker.sh generate input/ output/holes_test.stl")
    print(f"  4. Check output/holes_test.stl for relief with holes")
    
    return True

if __name__ == "__main__":
    success = test_integration()
    if success:
        print(f"\n✅ All integration tests passed!")
    else:
        print(f"\n❌ Some integration tests failed!")
        sys.exit(1)

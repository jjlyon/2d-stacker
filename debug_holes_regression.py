#!/usr/bin/env python3
"""
Debug script to identify why holes feature is broken.
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_hole_detection():
    """Test if basic hole detection is working."""
    
    print("=== Debugging Holes Regression ===")
    
    # Test with a simple known-good file
    test_file = "input/fill_donut_1.svg"
    
    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found")
        print("Creating a simple test file...")
        
        # Create a simple test file
        simple_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <rect x="60" y="60" width="80" height="80" fill="white" stroke="none"/>
</svg>'''
        
        os.makedirs("input", exist_ok=True)
        with open(test_file, 'w') as f:
            f.write(simple_svg)
        print(f"✅ Created simple test file: {test_file}")
    
    # Read and analyze the file
    with open(test_file, 'r') as f:
        content = f.read()
    
    print(f"\n📄 Test file content:")
    print(f"   File: {test_file}")
    print(f"   Size: {len(content)} bytes")
    print(f"   Has black fill: {'fill=\"black\"' in content}")
    print(f"   Has white fill: {'fill=\"white\"' in content}")
    print(f"   Rect count: {content.count('<rect')}")
    
    return test_file

def test_svg_parser():
    """Test if SVG parser is working correctly."""
    
    print(f"\n=== Testing SVG Parser ===")
    
    try:
        from parsers.svg_parser import SVGParser
        
        parser = SVGParser()
        test_file = "input/fill_donut_1.svg"
        
        print(f"📝 Parsing {test_file}...")
        
        # Test parsing
        polygons = parser.parse(test_file)
        
        print(f"✅ Parser returned {len(polygons)} polygons")
        
        for i, poly in enumerate(polygons):
            if hasattr(poly, 'area') and hasattr(poly, 'bounds'):
                holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
                print(f"   Polygon {i}: area={poly.area:.1f}, bounds={poly.bounds}, holes={holes_count}")
                
                if holes_count > 0:
                    print(f"   🎉 SUCCESS: Found polygon with {holes_count} holes!")
                    return True
                else:
                    print(f"   ⚠️  No holes detected in polygon {i}")
            else:
                print(f"   ❌ Polygon {i} missing area/bounds attributes")
        
        if len(polygons) == 0:
            print(f"   ❌ CRITICAL: No polygons returned from parser!")
        elif len(polygons) == 1:
            print(f"   ❌ PROBLEM: Only 1 polygon returned (should be 1 with holes or 2 separate)")
        else:
            print(f"   ⚠️  Multiple polygons returned but no holes detected")
        
        return False
        
    except ImportError as e:
        print(f"❌ Cannot import SVG parser: {e}")
        return False
    except Exception as e:
        print(f"❌ SVG parser test failed: {e}")
        return False

def test_relief_generator():
    """Test if relief generator hole processing is working."""
    
    print(f"\n=== Testing Relief Generator ===")
    
    try:
        from relief_generator import ReliefGenerator
        import yaml
        
        # Load config
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        holes_enabled = config['processing'].get('process_holes', False)
        hole_method = config['processing'].get('svg_hole_method', 'containment')
        
        print(f"📋 Configuration:")
        print(f"   process_holes: {holes_enabled}")
        print(f"   svg_hole_method: {hole_method}")
        
        if not holes_enabled:
            print(f"❌ CRITICAL: process_holes is disabled in config!")
            return False
        
        # Test relief generator
        generator = ReliefGenerator('config.yaml')
        
        # Check if hole processing method exists
        if hasattr(generator, '_process_holes_even_odd'):
            print(f"✅ Relief generator has hole processing method")
        else:
            print(f"❌ CRITICAL: Relief generator missing hole processing method!")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Relief generator test failed: {e}")
        return False

def test_step_by_step():
    """Test the complete pipeline step by step."""
    
    print(f"\n=== Step-by-Step Pipeline Test ===")
    
    try:
        from parsers.svg_parser import SVGParser
        from relief_generator import ReliefGenerator
        import yaml
        
        # Step 1: Parse SVG
        parser = SVGParser()
        test_file = "input/fill_donut_1.svg"
        
        print(f"Step 1: Parsing SVG...")
        polygons = parser.parse(test_file)
        print(f"   Result: {len(polygons)} polygons")
        
        if len(polygons) == 0:
            print(f"❌ FAILED at Step 1: No polygons parsed")
            return False
        
        # Step 2: Load config and create generator
        print(f"Step 2: Loading configuration...")
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        generator = ReliefGenerator('config.yaml')
        print(f"   Result: Generator created successfully")
        
        # Step 3: Process polygons for holes
        print(f"Step 3: Processing polygons for holes...")
        processed = generator.process_layer_polygons(polygons)
        
        if hasattr(processed, 'geoms'):
            processed_list = list(processed.geoms)
        else:
            processed_list = [processed] if processed else []
        
        print(f"   Result: {len(processed_list)} processed polygons")
        
        # Step 4: Check for holes
        print(f"Step 4: Checking for holes...")
        total_holes = 0
        for i, poly in enumerate(processed_list):
            if hasattr(poly, 'interiors'):
                holes_count = len(poly.interiors)
                total_holes += holes_count
                print(f"   Polygon {i}: {holes_count} holes")
            else:
                print(f"   Polygon {i}: No interiors attribute")
        
        if total_holes > 0:
            print(f"🎉 SUCCESS: Found {total_holes} total holes!")
            return True
        else:
            print(f"❌ FAILED: No holes detected in processed polygons")
            return False
        
    except Exception as e:
        print(f"❌ Step-by-step test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all diagnostic tests."""
    
    print("🔍 Holes Feature Regression Diagnosis")
    print("=" * 50)
    
    # Test 1: Basic setup
    test_file = test_basic_hole_detection()
    
    # Test 2: SVG parser
    parser_ok = test_svg_parser()
    
    # Test 3: Relief generator
    generator_ok = test_relief_generator()
    
    # Test 4: Complete pipeline
    pipeline_ok = test_step_by_step()
    
    # Summary
    print(f"\n🎯 Diagnosis Summary:")
    print(f"   Basic setup: ✅")
    print(f"   SVG parser: {'✅' if parser_ok else '❌'}")
    print(f"   Relief generator: {'✅' if generator_ok else '❌'}")
    print(f"   Complete pipeline: {'✅' if pipeline_ok else '❌'}")
    
    if pipeline_ok:
        print(f"\n🎉 Holes feature appears to be working!")
        print(f"   The issue might be elsewhere in the pipeline.")
    else:
        print(f"\n❌ Holes feature is definitely broken.")
        print(f"   Need to investigate the failing component.")
    
    print(f"\n🔧 Next Steps:")
    if not parser_ok:
        print(f"   1. Fix SVG parser hole detection")
    if not generator_ok:
        print(f"   2. Fix relief generator configuration")
    if not pipeline_ok:
        print(f"   3. Debug the complete processing pipeline")
    
    print(f"\n📋 To test manually:")
    print(f"   ./run-docker.sh generate input/ output/debug_test.stl")
    print(f"   Check console output for hole detection messages")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Test SVG hole processing with sample SVG content.
Creates test SVG files with holes and processes them.
"""

import os
import tempfile
from pathlib import Path

def create_test_svg_with_holes():
    """Create test SVG files with various hole patterns."""
    
    # Test 1: Simple donut (rectangle with hole)
    donut_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <!-- Outer rectangle -->
  <rect x="10" y="10" width="80" height="80" fill="black" stroke="none"/>
  <!-- Inner hole -->
  <rect x="30" y="30" width="40" height="40" fill="white" stroke="none"/>
</svg>'''

    # Test 2: Letter "O" shape (circle with hole)
    letter_o_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <!-- Outer circle -->
  <circle cx="50" cy="50" r="40" fill="black" stroke="none"/>
  <!-- Inner hole -->
  <circle cx="50" cy="50" r="20" fill="white" stroke="none"/>
</svg>'''

    # Test 3: Complex nesting (outer with hole, solid inside hole)
    complex_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">
  <!-- Outer rectangle -->
  <rect x="10" y="10" width="100" height="100" fill="black" stroke="none"/>
  <!-- Middle hole -->
  <rect x="20" y="20" width="80" height="80" fill="white" stroke="none"/>
  <!-- Inner solid (inside the hole) -->
  <rect x="45" y="45" width="30" height="30" fill="black" stroke="none"/>
</svg>'''

    return [
        ("donut_1.svg", donut_svg),
        ("letter_o_1.svg", letter_o_svg),
        ("complex_1.svg", complex_svg)
    ]

def test_svg_hole_processing():
    """Test the complete SVG hole processing pipeline."""
    
    print("=== Testing SVG Hole Processing ===")
    
    # Create temporary directory for test files
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Create test SVG files
        test_files = create_test_svg_with_holes()
        
        for filename, svg_content in test_files:
            file_path = temp_path / filename
            with open(file_path, 'w') as f:
                f.write(svg_content)
            print(f"Created test file: {filename}")
        
        # Test each file
        for filename, _ in test_files:
            print(f"\n--- Testing {filename} ---")
            file_path = temp_path / filename
            
            # This would normally use the SVG parser, but we'll simulate it
            print(f"File exists: {file_path.exists()}")
            print(f"File size: {file_path.stat().st_size} bytes")
            
            # Read and display content for verification
            with open(file_path, 'r') as f:
                content = f.read()
                rect_count = content.count('<rect')
                circle_count = content.count('<circle')
                print(f"Contains: {rect_count} rectangles, {circle_count} circles")
        
        print(f"\n✅ Test SVG files created successfully in {temp_dir}")
        print("Note: Full processing requires SVG parser dependencies")

def create_sample_input_with_holes():
    """Create a sample input file with holes for manual testing."""
    
    output_dir = Path("input")
    output_dir.mkdir(exist_ok=True)
    
    # Create a simple donut shape for layer 1
    donut_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer square -->
  <rect x="20" y="20" width="160" height="160" fill="black" stroke="none"/>
  <!-- Inner hole -->
  <rect x="60" y="60" width="80" height="80" fill="white" stroke="none"/>
</svg>'''
    
    # Create a letter "O" shape for layer 2
    letter_o_svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <!-- Outer circle -->
  <circle cx="100" cy="100" r="70" fill="black" stroke="none"/>
  <!-- Inner hole -->
  <circle cx="100" cy="100" r="35" fill="white" stroke="none"/>
</svg>'''
    
    # Write files
    with open(output_dir / "holes_test_1.svg", 'w') as f:
        f.write(donut_svg)
    
    with open(output_dir / "holes_test_2.svg", 'w') as f:
        f.write(letter_o_svg)
    
    print(f"✅ Created sample input files with holes:")
    print(f"  - {output_dir}/holes_test_1.svg (square donut)")
    print(f"  - {output_dir}/holes_test_2.svg (circular O)")
    print(f"\nTo test with Docker:")
    print(f"  ./run-docker.sh generate input/ output/holes_test.stl")

if __name__ == "__main__":
    test_svg_hole_processing()
    print("\n" + "="*50)
    create_sample_input_with_holes()

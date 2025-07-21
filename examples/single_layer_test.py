#!/usr/bin/env python3
"""
Simple single-layer relief test for Docker.
Creates one SVG file and generates a relief with a single cut.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path to import relief_generator
sys.path.append(str(Path(__file__).parent.parent))

from relief_generator import ReliefGenerator


def create_single_layer_svg(output_dir: str):
    """Create a single SVG file for testing."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Simple rectangle
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
  <rect x="20" y="20" width="60" height="60" fill="blue" stroke="black" stroke-width="1"/>
</svg>'''
    
    # Write SVG file
    with open(os.path.join(output_dir, "test_1.svg"), 'w') as f:
        f.write(svg_content)
    
    print(f"Created single test SVG file in {output_dir}")


def main():
    """Main function to create single layer relief test."""
    # Use Docker-mounted output directory
    output_base = Path("/app/output")
    sample_dir = output_base / "single_layer_test"
    output_file = output_base / "single_layer_relief.stl"
    
    print("=== Single Layer Relief Test ===")
    print("Testing basic relief generation with one layer")
    print(f"Input: {sample_dir}")
    print(f"Output: {output_file}")
    
    # Create single test SVG file
    create_single_layer_svg(str(sample_dir))
    
    # Generate relief
    try:
        config_path = "/app/config.yaml"
        generator = ReliefGenerator(config_path)
        
        print("\nGenerating single layer relief...")
        generator.generate_relief(str(sample_dir), str(output_file))
        
        print(f"\n✅ Success!")
        print(f"Single layer relief saved to: {output_file}")
        
        # Check file size and provide feedback
        if output_file.exists():
            file_size = output_file.stat().st_size
            print(f"Output file size: {file_size} bytes")
            
            if file_size > 1000:  # Reasonable size for a relief model
                print("✅ File size looks reasonable for a relief model")
            else:
                print("⚠️  File size seems small - check if relief was generated correctly")
        
        print(f"\nExpected result:")
        print(f"  - Base block larger than the 60×60 rectangle")
        print(f"  - Rectangle area cut 1mm deep into the base")
        print(f"  - Total thickness should be base_thickness from config")
        
    except Exception as e:
        print(f"❌ Error generating single layer relief: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

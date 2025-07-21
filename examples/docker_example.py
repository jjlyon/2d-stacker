#!/usr/bin/env python3
"""
Docker-friendly example script to create sample SVG files and generate a relief model.
This version saves output to the mounted /app/output directory.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path to import relief_generator
sys.path.append(str(Path(__file__).parent.parent))

import numpy as np
from relief_generator import ReliefGenerator


def create_sample_svg_files(output_dir: str):
    """Create sample SVG files for testing."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Layer 1: Base rectangle
    svg_content_1 = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
  <rect x="10" y="10" width="80" height="80" fill="blue" stroke="black" stroke-width="1"/>
</svg>'''
    
    # Layer 2: Circle
    svg_content_2 = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="30" fill="red" stroke="black" stroke-width="1"/>
</svg>'''
    
    # Layer 3: Small rectangle
    svg_content_3 = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
  <rect x="35" y="35" width="30" height="30" fill="green" stroke="black" stroke-width="1"/>
</svg>'''
    
    # Write SVG files
    with open(os.path.join(output_dir, "sample_1.svg"), 'w') as f:
        f.write(svg_content_1)
    
    with open(os.path.join(output_dir, "sample_2.svg"), 'w') as f:
        f.write(svg_content_2)
    
    with open(os.path.join(output_dir, "sample_3.svg"), 'w') as f:
        f.write(svg_content_3)
    
    print(f"Created sample SVG files in {output_dir}")


def main():
    """Main function to create sample files and generate relief."""
    # Use Docker-mounted output directory
    output_base = Path("/app/output")
    sample_dir = output_base / "sample_layers"
    output_file = output_base / "sample_relief.stl"
    
    print("=== Relief Generator Docker Example ===")
    print("Creating a 3D relief with progressively deeper cuts:")
    print("  - Layer 1: Rectangle (1mm deep)")
    print("  - Layer 2: Circle (2mm deep)")  
    print("  - Layer 3: Small rectangle (3mm deep)")
    print(f"Creating sample files in: {sample_dir}")
    print(f"Output relief model: {output_file}")
    
    # Create sample SVG files
    create_sample_svg_files(str(sample_dir))
    
    # Generate relief
    try:
        config_path = "/app/config.yaml"
        generator = ReliefGenerator(config_path)
        generator.generate_relief(str(sample_dir), str(output_file))
        
        print(f"\n✅ Success!")
        print(f"Relief model saved to: {output_file}")
        
        # Check if preview was generated
        preview_file = output_file.with_suffix('.png')
        if preview_file.exists():
            print(f"Preview image saved to: {preview_file}")
        
        print(f"\nFiles created in output/ directory:")
        print(f"  - sample_layers/ (input SVG files)")
        print(f"  - sample_relief.stl (3D relief model)")
        if preview_file.exists():
            print(f"  - sample_relief.png (preview image)")
        
        print(f"\nRelief structure:")
        print(f"  - Base block with margin around all layers")
        print(f"  - Layer 1 (rectangle) cut 1mm deep")
        print(f"  - Layer 2 (circle) cut 2mm deep into layer 1")
        print(f"  - Layer 3 (small rect) cut 3mm deep into layer 2")
        print(f"  - Total relief depth: 3mm")
        
    except Exception as e:
        print(f"❌ Error generating relief: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

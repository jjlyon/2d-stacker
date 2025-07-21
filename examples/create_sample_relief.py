#!/usr/bin/env python3
"""
Example script to create sample SVG files and generate a relief model.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path to import relief_generator
sys.path.append(str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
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
    # Create sample directory
    sample_dir = Path(__file__).parent / "sample_layers"
    output_file = Path(__file__).parent / "sample_relief.stl"
    
    # Create sample SVG files
    create_sample_svg_files(str(sample_dir))
    
    # Generate relief
    try:
        config_path = Path(__file__).parent.parent / "config.yaml"
        generator = ReliefGenerator(str(config_path))
        generator.generate_relief(str(sample_dir), str(output_file))
        
        print(f"Relief model saved to: {output_file}")
        print(f"Preview image saved to: {output_file.with_suffix('.png')}")
        
    except Exception as e:
        print(f"Error generating relief: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""
Enhanced path analysis for debugging complex SVG files.
Provides detailed diagnostics on path parsing failures.
"""

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def analyze_heron_paths():
    """Analyze heron SVG files with detailed path diagnostics."""
    
    print("🔍 Enhanced Heron Path Analysis")
    print("=" * 50)
    
    heron_files = [
        "heron/heron_1.svg",
        "heron/heron_2.svg", 
        "heron/heron_3.svg",
        "heron/heron_4.svg"
    ]
    
    for file_path in heron_files:
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            continue
            
        print(f"\n📄 Analyzing {file_path}:")
        analyze_single_file(file_path)

def analyze_single_file(file_path):
    """Analyze a single SVG file with detailed path diagnostics."""
    
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # File statistics
        file_size = os.path.getsize(file_path)
        print(f"   File size: {file_size:,} bytes")
        
        # Find paths
        paths = root.findall('.//{http://www.w3.org/2000/svg}path')
        print(f"   Found {len(paths)} path elements")
        
        for i, path in enumerate(paths):
            analyze_path_element(path, i)
            
        # Test path parsing if possible
        test_path_parsing(file_path)
        
    except Exception as e:
        print(f"   ❌ Error analyzing file: {e}")

def analyze_path_element(path_elem, index):
    """Analyze individual path element."""
    
    d = path_elem.get('d', '')
    fill = path_elem.get('fill', 'default')
    css_class = path_elem.get('class', 'none')
    
    print(f"\n   Path {index + 1}:")
    print(f"     Length: {len(d):,} characters")
    print(f"     Fill: {fill}")
    print(f"     Class: {css_class}")
    
    # Analyze path commands
    commands = analyze_path_commands(d)
    print(f"     Commands: {commands}")
    
    # Check for potential issues
    issues = check_path_issues(d)
    if issues:
        print(f"     ⚠️  Potential issues: {', '.join(issues)}")

def analyze_path_commands(path_data):
    """Analyze SVG path commands in the data."""
    
    commands = {}
    command_chars = 'MmLlHhVvCcSsQqTtAaZz'
    
    for char in command_chars:
        count = path_data.count(char)
        if count > 0:
            commands[char] = count
    
    return commands

def check_path_issues(path_data):
    """Check for common path issues that could cause parsing failures."""
    
    issues = []
    
    # Check for very long coordinate sequences
    if len(path_data) > 50000:
        issues.append("Very long path data")
    
    # Check for potential precision issues
    if '.000000' in path_data or 'e-' in path_data:
        issues.append("High precision coordinates")
    
    # Check for complex curves
    curve_commands = path_data.count('C') + path_data.count('c') + path_data.count('S') + path_data.count('s')
    if curve_commands > 100:
        issues.append(f"Many curve commands ({curve_commands})")
    
    # Check for potential self-intersections (rough heuristic)
    if 'Z' not in path_data and 'z' not in path_data:
        issues.append("Path may not be closed")
    
    return issues

def test_path_parsing(file_path):
    """Test actual path parsing with the Relief Generator."""
    
    print(f"\n   🧪 Testing path parsing:")
    
    try:
        from parsers.svg_parser import SVGParser
        
        parser = SVGParser()
        polygons = parser.parse(file_path)
        
        print(f"     ✅ Parsed {len(polygons)} polygons")
        
        for i, poly in enumerate(polygons):
            if hasattr(poly, 'geoms'):
                # MultiPolygon
                components = len(poly.geoms)
                total_area = sum(p.area for p in poly.geoms if hasattr(p, 'area'))
                print(f"       Polygon {i}: MultiPolygon with {components} components, total area={total_area:.1f}")
                
                # Analyze each component
                for j, component in enumerate(poly.geoms):
                    if hasattr(component, 'area') and hasattr(component, 'is_valid'):
                        print(f"         Component {j}: area={component.area:.1f}, valid={component.is_valid}")
                        if not component.is_valid:
                            print(f"           ⚠️  Invalid component detected")
            else:
                # Single Polygon
                area = poly.area if hasattr(poly, 'area') else 0
                valid = poly.is_valid if hasattr(poly, 'is_valid') else False
                print(f"       Polygon {i}: area={area:.1f}, valid={valid}")
                
                if not valid:
                    print(f"         ⚠️  Invalid polygon detected")
        
    except ImportError:
        print(f"     ⚠️  SVG parser not available for testing")
    except Exception as e:
        print(f"     ❌ Path parsing test failed: {e}")

def provide_recommendations():
    """Provide recommendations based on analysis."""
    
    print(f"\n💡 Recommendations for Better Path Handling:")
    
    print(f"\n1. **Path Simplification:**")
    print(f"   - Reduce sampling points for very long paths")
    print(f"   - Use adaptive sampling based on path complexity")
    print(f"   - Pre-process paths to remove redundant points")
    
    print(f"\n2. **Better Error Handling:**")
    print(f"   - Catch specific geometry errors")
    print(f"   - Provide fallback methods for invalid polygons")
    print(f"   - Log detailed error information")
    
    print(f"\n3. **Component Analysis:**")
    print(f"   - Analyze each MultiPolygon component separately")
    print(f"   - Identify which components are failing")
    print(f"   - Skip only failed components, keep valid ones")
    
    print(f"\n4. **Quality Metrics:**")
    print(f"   - Measure polygon validity before processing")
    print(f"   - Track success/failure rates per layer")
    print(f"   - Report statistics on path complexity")

def main():
    """Main analysis function."""
    
    analyze_heron_paths()
    provide_recommendations()
    
    print(f"\n🎯 Next Steps:")
    print(f"   1. Run this analysis to identify specific issues")
    print(f"   2. Implement enhanced error handling")
    print(f"   3. Add component-level diagnostics")
    print(f"   4. Test with improved path processing")

if __name__ == "__main__":
    main()

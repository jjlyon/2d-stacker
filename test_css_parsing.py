#!/usr/bin/env python3
"""
Test CSS parsing for heron SVG files.
"""

import xml.etree.ElementTree as ET
import os

def test_css_parsing():
    """Test CSS parsing with heron files."""
    
    print("=== Testing CSS Parsing ===")
    
    # Test with heron_2.svg
    test_file = "heron/heron_2.svg"
    
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        return
    
    try:
        tree = ET.parse(test_file)
        root = tree.getroot()
        
        print(f"📄 Testing with: {test_file}")
        
        # Find style elements
        style_elements = root.findall('.//style')
        print(f"Found {len(style_elements)} style elements")
        
        for i, style_elem in enumerate(style_elements):
            if style_elem.text:
                print(f"\nStyle {i+1}:")
                print(f"  Content: {style_elem.text.strip()}")
                
                # Test CSS parsing logic
                css_styles = {}
                css_text = style_elem.text
                lines = css_text.split('\n')
                
                for line in lines:
                    line = line.strip()
                    if line.startswith('.') and '{' in line:
                        class_name = line.split('{')[0].strip()[1:]
                        print(f"  Found class: .{class_name}")
                        
                        if '}' in line:
                            props_text = line.split('{')[1].split('}')[0]
                            print(f"    Properties: {props_text}")
                            
                            # Parse properties
                            props = {}
                            for prop in props_text.split(';'):
                                prop = prop.strip()
                                if ':' in prop:
                                    key, value = prop.split(':', 1)
                                    props[key.strip()] = value.strip()
                            
                            css_styles[class_name] = props
                            print(f"    Parsed: {props}")
        
        # Find path elements
        path_elements = root.findall('.//path')
        print(f"\nFound {len(path_elements)} path elements")
        
        for i, path_elem in enumerate(path_elements[:3]):  # Show first 3
            css_class = path_elem.get('class', 'none')
            fill = path_elem.get('fill', 'none')
            d = path_elem.get('d', '')
            
            print(f"\nPath {i+1}:")
            print(f"  Class: {css_class}")
            print(f"  Direct fill: {fill}")
            print(f"  Path data length: {len(d)} characters")
            print(f"  Path sample: {d[:100]}{'...' if len(d) > 100 else ''}")
            
            # Test effective fill calculation
            if css_class in css_styles:
                effective_fill = css_styles[css_class].get('fill', 'default')
                print(f"  Effective fill: {effective_fill}")
            else:
                print(f"  Effective fill: {fill if fill != 'none' else 'black (default)'}")
        
    except Exception as e:
        print(f"❌ Error testing CSS parsing: {e}")

def test_namespace_handling():
    """Test namespace handling for heron files."""
    
    print(f"\n=== Testing Namespace Handling ===")
    
    test_file = "heron/heron_2.svg"
    
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        return
    
    try:
        tree = ET.parse(test_file)
        root = tree.getroot()
        
        print(f"Root tag: {root.tag}")
        print(f"Root attributes: {root.attrib}")
        
        # Test different namespace approaches
        namespaces = {'svg': 'http://www.w3.org/2000/svg'}
        
        # Method 1: Direct search
        paths1 = root.findall('.//path')
        print(f"Direct search found: {len(paths1)} paths")
        
        # Method 2: With namespace
        paths2 = root.findall('.//svg:path', namespaces)
        print(f"Namespace search found: {len(paths2)} paths")
        
        # Method 3: Combined
        paths3 = root.findall('.//path') + root.findall('.//svg:path', namespaces)
        print(f"Combined search found: {len(paths3)} paths")
        
        if paths1:
            print(f"✅ Direct search works - using this method")
        elif paths2:
            print(f"✅ Namespace search works - need namespace handling")
        else:
            print(f"❌ No paths found with either method")
        
    except Exception as e:
        print(f"❌ Error testing namespaces: {e}")

def main():
    """Main test function."""
    
    print("🎨 CSS and Namespace Parsing Test")
    print("=" * 40)
    
    test_css_parsing()
    test_namespace_handling()
    
    print(f"\n🎯 Key Findings:")
    print(f"   - Heron files use CSS classes (.st0) instead of direct fill attributes")
    print(f"   - CSS defines stroke properties, not fill (stroke-only graphics)")
    print(f"   - All shapes should be treated as solid (not holes)")
    print(f"   - Path parsing is the main challenge, not hole detection")
    
    print(f"\n🔧 Applied Fixes:")
    print(f"   1. CSS style parsing to understand class-based styling")
    print(f"   2. Improved element fill detection (direct + CSS)")
    print(f"   3. Better default handling for stroke-only graphics")
    print(f"   4. Enhanced path parsing with multiple fallback methods")
    
    print(f"\n🚀 Test the improvements:")
    print(f"   ./run-docker.sh generate heron/ output/heron_css_test.stl")

if __name__ == "__main__":
    main()

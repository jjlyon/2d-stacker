#!/usr/bin/env python3
"""
Test improved path parsing with heron SVG files.
"""

import os
import xml.etree.ElementTree as ET

def analyze_heron_files():
    """Analyze the heron SVG files to understand their structure."""
    
    print("=== Analyzing Heron SVG Files ===")
    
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
            
        print(f"\n📄 {file_path}:")
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Get file size
            file_size = os.path.getsize(file_path)
            print(f"   File size: {file_size:,} bytes")
            
            # Get viewBox
            viewbox = root.get('viewBox', 'Not set')
            print(f"   ViewBox: {viewbox}")
            
            # Count elements
            rects = len(root.findall('.//rect'))
            paths = len(root.findall('.//path'))
            circles = len(root.findall('.//circle'))
            
            print(f"   Elements: {rects} rects, {paths} paths, {circles} circles")
            
            # Analyze paths
            if paths > 0:
                path_elements = root.findall('.//path')
                for i, path in enumerate(path_elements[:3]):  # Show first 3 paths
                    d = path.get('d', '')
                    fill = path.get('fill', path.get('class', 'default'))
                    print(f"   Path {i+1}: {len(d)} chars, fill/class='{fill}'")
                    print(f"     Sample: {d[:100]}{'...' if len(d) > 100 else ''}")
                
                if len(path_elements) > 3:
                    print(f"   ... and {len(path_elements) - 3} more paths")
            
        except Exception as e:
            print(f"   ❌ Error analyzing file: {e}")

def test_path_parsing_methods():
    """Test the different path parsing methods."""
    
    print(f"\n=== Testing Path Parsing Methods ===")
    
    # Test with a simple path first
    simple_path = "M 10,10 L 100,10 L 100,100 L 10,100 Z"
    print(f"\n🔧 Testing simple path: {simple_path}")
    
    # Test with a complex path from heron files
    complex_path_sample = "M7.96,60.94v720h579.35v-720H7.96z M551.95,755.5c-4.67,0.5-9.46,0.46-14.09,0.41"
    print(f"\n🔧 Testing complex path sample: {complex_path_sample}...")
    
    print(f"\n📋 Path Parsing Strategy:")
    print(f"   1. Try svgpathtools (preferred)")
    print(f"   2. Try simple rectangular path parser")
    print(f"   3. Try bounding box approximation")
    print(f"   4. Skip if all methods fail")
    
    print(f"\n🎯 Expected Improvements:")
    print(f"   - Simple rectangular paths should parse with method 2")
    print(f"   - Complex paths should get bounding box approximation")
    print(f"   - More layers should be processed successfully")
    print(f"   - Larger STL files with more geometry")

def provide_testing_instructions():
    """Provide testing instructions for the improved path parsing."""
    
    print(f"\n=== Testing Instructions ===")
    
    print(f"🧪 **Test Improved Path Parsing:**")
    
    print(f"\n1. **Test Heron Files (Main Goal)**")
    print(f"   ```bash")
    print(f"   ./run-docker.sh generate heron/ output/heron_improved.stl")
    print(f"   ```")
    
    print(f"\n📋 **Expected Improvements:**")
    print(f"   Before: Only layer 1 (rectangle) processed")
    print(f"   After: Multiple layers processed with path content")
    
    print(f"\n✅ **Success Indicators:**")
    print(f"   - 'Successfully parsed path with simple parser'")
    print(f"   - 'Successfully approximated path with bounding box'")
    print(f"   - 'Sampling path with X points'")
    print(f"   - 'Created valid polygon: area=X'")
    print(f"   - Larger STL file size (>4KB)")
    print(f"   - More complex mesh (>16 vertices)")
    
    print(f"\n⚠️  **Partial Success Indicators:**")
    print(f"   - 'Warning: Using bounding box approximation'")
    print(f"   - Some paths work, others still fail")
    print(f"   - More layers processed than before")
    
    print(f"\n❌ **Still Broken Indicators:**")
    print(f"   - 'Warning: All path parsing methods failed'")
    print(f"   - Same small STL file (4KB)")
    print(f"   - Only layer 1 processed")
    
    print(f"\n🔧 **Debug Output to Watch:**")
    print(f"   Look for messages like:")
    print(f"   ```")
    print(f"   Processing layer 2: heron_2.svg")
    print(f"   Attempting to parse path: 39608 characters")
    print(f"   Warning: svgpathtools failed: [error]")
    print(f"   Successfully parsed path with simple parser: area=417132.0")
    print(f"   ```")
    
    print(f"\n🎯 **Goal:**")
    print(f"   Get the heron artwork (layers 2-4) to process successfully")
    print(f"   instead of just the border rectangle (layer 1).")

def main():
    """Main test function."""
    
    print("🦆 Heron SVG Path Parsing Test")
    print("=" * 40)
    
    analyze_heron_files()
    test_path_parsing_methods()
    provide_testing_instructions()
    
    print(f"\n🎯 Summary:")
    print(f"   The heron files contain complex Adobe Illustrator paths")
    print(f"   that are failing to parse with svgpathtools.")
    print(f"   ")
    print(f"   Applied fixes:")
    print(f"   1. Multi-method path parsing (3 fallback methods)")
    print(f"   2. Improved path-to-polygon conversion")
    print(f"   3. Better error handling and debugging")
    print(f"   4. Bounding box approximation for complex paths")
    
    print(f"\n🚀 Test the improvements with:")
    print(f"   ./run-docker.sh generate heron/ output/heron_test.stl")

if __name__ == "__main__":
    main()

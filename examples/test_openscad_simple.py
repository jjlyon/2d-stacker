#!/usr/bin/env python3
"""
Simple test to check if OpenSCAD is available and working.
"""

import subprocess
import tempfile
import os


def main():
    """Test OpenSCAD installation."""
    print("=== OpenSCAD Installation Test ===")
    
    # Test 1: Check if OpenSCAD is available
    try:
        result = subprocess.run(['which', 'openscad'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ OpenSCAD found at: {result.stdout.strip()}")
        else:
            print("❌ OpenSCAD not found in PATH")
            return 1
    except Exception as e:
        print(f"❌ Error checking OpenSCAD: {e}")
        return 1
    
    # Test 2: Check OpenSCAD version
    try:
        result = subprocess.run(['openscad', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ OpenSCAD version: {result.stderr.strip()}")  # Version goes to stderr
        else:
            print(f"⚠️  OpenSCAD version check failed: {result.stderr}")
    except Exception as e:
        print(f"⚠️  Error getting OpenSCAD version: {e}")
    
    # Test 3: Simple OpenSCAD execution
    print("\nTesting simple OpenSCAD execution...")
    try:
        # Create a simple test script
        test_script = """
// Simple test cube
cube([10, 10, 10]);
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.scad', delete=False) as scad_file:
            scad_file.write(test_script)
            scad_file.flush()
            
            with tempfile.NamedTemporaryFile(suffix='.stl', delete=False) as stl_file:
                # Run OpenSCAD
                cmd = ['openscad', '-o', stl_file.name, scad_file.name]
                print(f"Executing: {' '.join(cmd)}")
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    # Check if STL file was created
                    if os.path.exists(stl_file.name):
                        file_size = os.path.getsize(stl_file.name)
                        print(f"✅ OpenSCAD execution successful!")
                        print(f"   STL file created: {file_size} bytes")
                        
                        # Try to read the STL content
                        with open(stl_file.name, 'rb') as f:
                            stl_content = f.read()
                            if stl_content.startswith(b'solid'):
                                print("✅ STL file appears to be valid ASCII STL")
                            elif len(stl_content) > 80:
                                print("✅ STL file appears to be valid binary STL")
                            else:
                                print("⚠️  STL file may be invalid or empty")
                    else:
                        print("❌ STL file was not created")
                        return 1
                else:
                    print(f"❌ OpenSCAD execution failed:")
                    print(f"   Return code: {result.returncode}")
                    print(f"   STDOUT: {result.stdout}")
                    print(f"   STDERR: {result.stderr}")
                    return 1
                
        # Clean up
        try:
            os.unlink(scad_file.name)
            os.unlink(stl_file.name)
        except:
            pass
            
    except subprocess.TimeoutExpired:
        print("❌ OpenSCAD execution timed out")
        return 1
    except Exception as e:
        print(f"❌ OpenSCAD execution error: {e}")
        return 1
    
    print("\n🎉 OpenSCAD installation test PASSED!")
    print("OpenSCAD is ready for relief generation!")
    return 0


if __name__ == '__main__':
    exit(main())

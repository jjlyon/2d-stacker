# Single Layer Relief Test

## 🎯 Purpose

Test the basic relief generation with a single layer to debug the relief cutting system.

## 🔧 What We've Added

### 1. Simple Test Configuration
- Reduced base thickness to 5mm for easier testing
- Small margin (2mm) for simpler geometry
- Single 1mm cut depth

### 2. Single Layer Test Script
**File**: `examples/single_layer_test.py`
- Creates one simple SVG rectangle (60×60 pixels)
- Generates relief with single cut
- Provides detailed feedback

### 3. Enhanced Dependencies
**Updated**: `requirements.txt` and `Dockerfile`
- Added `rtree` and `pyglet` for trimesh boolean operations
- Added spatial indexing libraries
- Added 3D processing system dependencies

### 4. Improved Fallback Method
**Updated**: `generators/mesh_generator.py`
- Better error handling for boolean operations
- Simple relief block creation as fallback
- Detailed logging for debugging

### 5. New Docker Command
```bash
./run-docker.sh test-single
```

## 🚀 How to Test

### Step 1: Rebuild with New Dependencies
```bash
./run-docker.sh clean
./run-docker.sh build
```

### Step 2: Run Single Layer Test
```bash
./run-docker.sh test-single
```

### Step 3: Check Output
Expected files in `output/`:
- `single_layer_test/test_1.svg` - Input rectangle
- `single_layer_relief.stl` - Output relief model

## 🔍 Expected Behavior

### If Boolean Operations Work:
```
Relief Generator initialized:
  - Cut depth: 1.0mm
  - Base thickness: 10.0mm
  - Base margin: 5.0mm
Generating relief from 1 layers...
Base bounds: (15.0, 15.0, 85.0, 85.0)
Base block created with 8 vertices
Processing layer 1 (1/1)
✅ Boolean difference successful!
Result mesh: XXX vertices, XXX faces
Volume reduction: X.XX
```

### If Boolean Operations Fail:
```
Warning: Boolean operations not available, using simple relief method
Using simple relief method - creating basic relief geometry
Simple relief block created: 8 vertices, 12 faces
```

## 🎯 What We're Testing

### 1. Base Block Creation
- Should create a block larger than the 60×60 rectangle
- With 5mm margin: 70×70×10mm base block
- Bounds: (15, 15, 0) to (85, 85, 10)

### 2. Relief Cutting
- **Ideal**: Rectangle area cut 1mm deep (boolean difference)
- **Fallback**: Simple block without cutting (for now)

### 3. File Output
- STL file should be generated
- File size should be reasonable (>1KB)
- Mesh should have proper geometry

## 🔧 Debugging Information

The test provides detailed output:
- Configuration values
- Polygon validation
- Base bounds calculation
- Mesh creation statistics
- Boolean operation availability
- Volume calculations

## 📋 Next Steps

### If Test Passes:
- Boolean operations are working
- Proceed to multi-layer testing
- Refine relief cutting algorithm

### If Test Fails:
- Check boolean operation availability
- Improve fallback relief method
- Consider alternative approaches (OpenSCAD, manual geometry)

### Potential Issues:
1. **Missing Dependencies**: Boolean ops require additional libraries
2. **Trimesh Version**: Older versions may not support boolean operations
3. **System Libraries**: Missing spatial indexing or 3D processing libs
4. **Geometry Issues**: Invalid polygons or mesh topology

## 🎨 Simple Relief Approach

If boolean operations don't work, we can implement relief using:

### Method 1: Manual Geometry Construction
- Create base block manually
- Add relief surfaces at cut levels
- Connect with proper face topology

### Method 2: Height Map Approach
- Convert polygons to height maps
- Generate mesh from height data
- More predictable but less precise

### Method 3: OpenSCAD Integration
- Export to OpenSCAD format
- Use OpenSCAD's boolean operations
- Import resulting STL

The single layer test will help us determine which approach works best in the Docker environment.

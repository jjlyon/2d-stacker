# OpenSCAD Relief Generation

## 🎯 Problem & Solution

**Problem**: Trimesh boolean operations aren't working reliably for relief cutting.

**Solution**: Use OpenSCAD (already installed in Docker) for robust boolean operations.

## 🔧 How It Works

### 1. Generate OpenSCAD Script
- Create base block geometry
- Define cutting volumes for each layer
- Use OpenSCAD's `difference()` operation

### 2. Execute OpenSCAD
- Run `openscad` command to generate STL
- Load resulting STL back into trimesh
- Return as relief mesh

### 3. Fallback Strategy
1. **Try trimesh boolean operations** (fast, if available)
2. **Fall back to OpenSCAD** (reliable, slower)
3. **Fall back to simple base block** (last resort)

## 📋 Generated OpenSCAD Script Example

```openscad
// Relief Generator OpenSCAD Script
// Base dimensions: 24.00 x 24.00 x 5.00

// Create base block
module base_block() {
    translate([8.00, 8.00, 0])
        cube([24.00, 24.00, 5.00]);
}

// Layer 1 - Cut depth: 1.00mm
module layer_1_cut() {
    translate([0, 0, 4.00])
        linear_extrude(height = 2.00) {
            union() {
                polygon([
                    [10.000, 10.000],
                    [20.000, 10.000],
                    [20.000, 20.000],
                    [10.000, 20.000],
                ]);
            }
        }
}

// Generate relief
difference() {
    base_block();
    layer_1_cut();
}
```

## 🚀 Usage

### Test OpenSCAD Relief Generation
```bash
./run-docker.sh test-openscad
```

### Expected Output
```
✅ OpenSCAD relief imports successful
Test polygon: (10.0, 10.0, 20.0, 20.0)
Calculated bounds: (8.0, 8.0, 22.0, 22.0)
--- Generated OpenSCAD Script ---
[OpenSCAD script content]
--- End Script ---
Executing: openscad -o /tmp/xxx.stl /tmp/xxx.scad
OpenSCAD execution successful, STL size: XXXX bytes
✅ OpenSCAD relief generated successfully!
  - Volume reduction detected - relief cutting worked!
```

## 🔍 Advantages

### 1. Reliable Boolean Operations
- OpenSCAD has mature, tested boolean operations
- Handles complex geometry robustly
- No dependency issues

### 2. Precise Relief Cutting
- Clean, accurate cuts
- Proper mesh topology
- No manual geometry construction needed

### 3. Scalable
- Works with any number of layers
- Handles complex polygons
- Supports holes and complex shapes

## ⚙️ Technical Details

### OpenSCAD Command
```bash
openscad -o output.stl input.scad
```

### Process Flow
1. **Script Generation**: Convert polygons to OpenSCAD syntax
2. **File I/O**: Write script to temporary file
3. **Execution**: Run OpenSCAD subprocess
4. **STL Loading**: Load result back into trimesh
5. **Cleanup**: Remove temporary files

### Error Handling
- Timeout protection (60 seconds)
- Subprocess error capture
- Temporary file cleanup
- Fallback to simpler methods

## 🎯 Expected Results

### Single Layer Test
- **Input**: 60×60 rectangle
- **Base**: 70×70×5mm block (with 5mm margins)
- **Cut**: 1mm deep rectangle hole
- **Volume**: Base volume minus cut volume

### Multi-Layer Test
- **Layer 1**: Rectangle cut 1mm deep
- **Layer 2**: Circle cut 2mm deep
- **Layer 3**: Small rectangle cut 3mm deep
- **Result**: Stepped relief with progressive depths

## 🔧 Integration

The OpenSCAD relief generator is integrated as a fallback in the main mesh generator:

```python
# Method 1: Try trimesh boolean operations
# Method 2: Try OpenSCAD (if boolean ops failed)
# Method 3: Fallback to simple base block
```

This provides a robust relief generation system that should work reliably in the Docker environment.

## 🚀 Next Steps

1. **Test OpenSCAD approach**: `./run-docker.sh test-openscad`
2. **If successful**: Update main example to use OpenSCAD
3. **If failed**: Debug OpenSCAD installation or script generation
4. **Optimize**: Improve script generation for complex polygons

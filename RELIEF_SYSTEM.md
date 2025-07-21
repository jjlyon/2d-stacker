# Relief Generation System

## 🎯 Overview

The Relief Generator creates **true relief models** using OpenSCAD for reliable boolean operations. A relief is a base block with progressively deeper cuts carved into it, creating a stepped relief effect.

## 🏗️ How It Works

### Traditional Stacking (OLD)
```
Layer 3: ████
Layer 2: ████████
Layer 1: ████████████
```

### True Relief (NEW)
```
Base Block: ████████████████
Layer 1:    ████████████████  (1mm cut)
Layer 2:    ████████████████  (2mm cut into Layer 1)
Layer 3:    ████████████████  (3mm cut into Layer 2)
```

## 🔧 Technical Implementation

### OpenSCAD-Based Relief Generation
The system uses OpenSCAD for all boolean operations:

1. **Generate OpenSCAD Script**: Convert polygons to OpenSCAD syntax
2. **Execute OpenSCAD**: Run `openscad -o output.stl script.scad`
3. **Load Result**: Import STL back into trimesh for further processing

### Why OpenSCAD?
- **Reliable Boolean Operations**: Mature, tested boolean difference operations
- **No Dependency Issues**: Uses system OpenSCAD binary (pre-installed)
- **Handles Complex Geometry**: Works with any polygon complexity
- **Predictable Results**: Consistent output across different environments

## ⚙️ Configuration

### Relief Settings
```yaml
relief:
  # Depth of each relief cut (mm)
  cut_depth: 1.0
  # Base block thickness (mm) - should be larger than total relief depth
  base_thickness: 10.0
  # Margin around the relief area (mm)
  base_margin: 5.0
```

### Key Parameters

- **`cut_depth`**: How deep each layer cuts into the previous one (default: 1.0mm)
- **`base_thickness`**: Total thickness of the base block (default: 10.0mm)
- **`base_margin`**: Extra space around all layers for the base (default: 5.0mm)

## 📐 Relief Structure

### Layer Cutting Depths
- **Layer 1**: Cut `1 × cut_depth` deep (1mm)
- **Layer 2**: Cut `2 × cut_depth` deep (2mm)  
- **Layer 3**: Cut `3 × cut_depth` deep (3mm)
- **Layer N**: Cut `N × cut_depth` deep

### Generated OpenSCAD Script
```openscad
// Relief Generator OpenSCAD Script
difference() {
    base_block();     // Rectangular base
    layer_1_cut();    // 1mm deep cut
    layer_2_cut();    // 2mm deep cut  
    layer_3_cut();    // 3mm deep cut
}
```

### Base Block Sizing
The base block is automatically sized to:
1. Encompass all layer geometries
2. Add `base_margin` on all sides
3. Have thickness of `base_thickness`

## 📋 Example Output

### Input Files
```
sample_1.svg  # Rectangle (Layer 1)
sample_2.svg  # Circle (Layer 2)  
sample_3.svg  # Small rectangle (Layer 3)
```

### Generated Relief
- **Base**: 110×110×10mm block (100×100 content + 5mm margin each side)
- **Layer 1**: Rectangle cut 1mm deep
- **Layer 2**: Circle cut 2mm deep (into Layer 1 surface)
- **Layer 3**: Small rectangle cut 3mm deep (into Layer 2 surface)
- **Total relief depth**: 3mm
- **Remaining base thickness**: 7mm

## 🚀 Usage

### Docker Command
```bash
./run-docker.sh example
```

### Expected Output
```
Generating relief from 3 layers using OpenSCAD...
Executing: openscad -o /tmp/xxx.stl /tmp/xxx.scad
OpenSCAD execution successful, STL size: XXXX bytes
✅ OpenSCAD relief generation successful!
Final relief mesh: XXX vertices, XXX faces
✅ Success!
```

## 🎨 Design Considerations

### Relief Depth Planning
- Ensure `base_thickness > (max_layer_number × cut_depth)`
- Leave enough base material for structural integrity
- Consider 3D printing requirements

### Layer Ordering
- Layer 1 = shallowest cut
- Higher numbers = deeper cuts
- Use logical progression for visual effect

### File Naming
Files must follow the naming convention:
```
filename_1.svg  # First/shallowest layer
filename_2.svg  # Second layer
filename_3.svg  # Third/deepest layer
```

## 🔍 Troubleshooting

### Common Issues

1. **"OpenSCAD execution failed"**
   - Check OpenSCAD installation in container
   - Verify polygon geometry validity
   - Check available disk space for temp files

2. **"Cut depth exceeds base thickness"**
   - Increase `base_thickness` in config
   - Reduce `cut_depth` 
   - Reduce number of layers

3. **Empty relief output**
   - Check input file validity
   - Verify polygon geometry
   - Ensure proper file naming

### Debugging Tips
- Check console output for OpenSCAD execution details
- Verify layer bounds and cutting depths
- Test with simple geometric shapes first
- Use `./run-docker.sh test-openscad` to test OpenSCAD directly

## 🔄 Advantages Over Previous System

### Reliability
- **No trimesh boolean operation issues**
- **Consistent results across environments**
- **Handles complex polygon geometry**

### Simplicity
- **Single method for all relief generation**
- **No fallback complexity**
- **Predictable behavior**

### Quality
- **Clean, precise cuts**
- **Proper mesh topology**
- **Professional STL output**

## 🎯 Performance

### Typical Generation Times
- **Single layer**: 1-3 seconds
- **Multi-layer (3-5 layers)**: 3-10 seconds
- **Complex polygons**: 5-15 seconds

### Optimization Tips
- Use simpler polygon shapes when possible
- Reduce unnecessary vertices in input files
- Keep reasonable base dimensions

The OpenSCAD-based relief system provides reliable, high-quality relief generation suitable for:
- Architectural models
- Topographic maps  
- Artistic reliefs
- Educational models
- Decorative panels
- 3D printing applications

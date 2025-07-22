# Holes Feature - Even-Odd Rule Processing

## 🎯 Overview

The Relief Generator now supports **holes** in SVG input files using two complementary approaches:

1. **Fill Color Detection** (Recommended) - Uses SVG fill colors to identify holes
2. **Geometric Containment** (Fallback) - Uses the even-odd rule for nested shapes

This allows you to create complex shapes like donuts, letters with holes (A, B, D, O, P, Q, R), architectural elements with openings, and other intricate designs.

## 🔧 How It Works

### Method 1: Fill Color Detection (Recommended)

The **easiest and most reliable** method uses SVG fill colors:

- **Black, colored, or default fills** = **Solid** regions ✅
- **White, "none", or "transparent" fills** = **Hole** regions ⭕

```xml
<!-- Solid outer shape -->
<rect x="20" y="20" width="160" height="160" fill="black"/>
<!-- Hole inside (white fill) -->
<rect x="60" y="60" width="80" height="80" fill="white"/>
```

### Method 2: Even-Odd Rule (Fallback)

When fill colors aren't available, the system uses geometric containment with the even-odd rule:

- **Depth 0** (outermost): **Solid** regions ✅
- **Depth 1** (inside solid): **Hole** regions ⭕
- **Depth 2** (inside holes): **Solid** regions ✅
- **Depth 3** (inside solid): **Hole** regions ⭕
- And so on...

### Example: Complex Path with Holes
```xml
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="250" height="200">
  <!-- Outer shape using path -->
  <path d="M 20 20 L 230 20 L 230 180 L 20 180 Z" fill="black"/>
  <!-- Hole 1: rectangle -->
  <rect x="40" y="40" width="50" height="50" fill="white"/>
  <!-- Hole 2: circle -->
  <circle cx="150" cy="65" r="25" fill="white"/>
  <!-- Hole 3: triangular path -->
  <path d="M 180 120 L 220 120 L 200 160 Z" fill="white"/>
</svg>
```

### Example: Curved Path with Hole
```xml
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
  <!-- Curved outer shape -->
  <path d="M 50 20 Q 150 20 150 100 Q 150 180 50 180 Q 20 180 20 100 Q 20 20 50 20 Z" fill="black"/>
  <!-- Circular hole -->
  <circle cx="100" cy="100" r="30" fill="white"/>
</svg>
```

**Result**: 
```
┌─────────────────┐
│ ████████████████ │ ← Outer circle (solid)
│ ████┌──────┐████ │
│ ████│      │████ │ ← Inner circle (hole)
│ ████│      │████ │
│ ████└──────┘████ │
│ ████████████████ │
└─────────────────┘
```

## 🚀 Usage

### 1. Enable Hole Processing

In `config.yaml`:
```yaml
processing:
  # Enable hole processing
  process_holes: true
  # Choose detection method
  svg_hole_method: 'fill_color'  # Recommended
  # svg_hole_method: 'containment'  # Fallback
  # svg_hole_method: 'auto'  # Try fill_color first, then containment
```

### 2. Create SVG with Holes

#### Method A: Fill Color Based (Recommended)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
  <!-- Solid shapes: black, colored, or default fill -->
  <rect x="20" y="20" width="160" height="160" fill="black"/>
  
  <!-- Holes: white, none, or transparent fill -->
  <rect x="60" y="60" width="80" height="80" fill="white"/>
  <rect x="120" y="120" width="40" height="40" fill="none"/>
</svg>
```

#### Method B: Containment Based (Fallback)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
  <!-- Outer shape (will be solid) -->
  <rect x="20" y="20" width="160" height="160" fill="black"/>
  
  <!-- Inner shape (will be hole due to containment) -->
  <rect x="60" y="60" width="80" height="80" fill="black"/>
  
  <!-- Shape inside hole (will be solid again) -->
  <rect x="80" y="80" width="40" height="40" fill="black"/>
</svg>
```

### 3. Generate Relief

```bash
# Local usage
python relief_generator.py input/ output/relief_with_holes.stl

# Docker usage
./run-docker.sh generate input/ output/relief_with_holes.stl
```

## 📋 Requirements

### SVG Structure
- **Valid polygons**: All shapes must form closed, valid polygons
- **Proper containment**: For containment method, holes must be completely inside solids
- **Minimum area**: Very small shapes are filtered out (configurable)

### Supported Shapes
- **Rectangles**: `<rect>` elements
- **Circles**: `<circle>` elements  
- **Ellipses**: `<ellipse>` elements
- **Paths**: `<path>` elements (converted to polygons) ✨ **NEW!**
- **Polygons**: `<polygon>` elements ✨ **NEW!**
- **Polylines**: `<polyline>` elements ✨ **NEW!**
- **Mixed elements**: Combination of different element types ✨ **NEW!**

### Fill Colors for Holes
- **Hole indicators**: `white`, `none`, `transparent`
- **Solid indicators**: `black`, `red`, `blue`, or any other color
- **Case insensitive**: `WHITE`, `None`, `TRANSPARENT` also work

## ⚙️ Configuration Options

```yaml
processing:
  # Enable/disable hole processing
  process_holes: true
  
  # SVG hole detection method
  svg_hole_method: 'fill_color'  # Use fill colors (recommended)
  # svg_hole_method: 'containment'  # Use geometric containment
  # svg_hole_method: 'auto'  # Try fill_color first, fallback to containment
  
  # Minimum area threshold (prevents tiny artifacts)
  min_area_threshold: 0.1
  
  # Union overlapping shapes (applied after hole processing)
  union_overlapping: false  # Usually false for holes to work properly
```

## 🧪 Testing

### Test Files Included

The repository includes comprehensive test files:

```bash
# Fill color based (recommended)
input/fill_donut_1.svg          # Simple donut with fill colors
input/fill_letter_o_1.svg       # Letter O with fill colors
input/fill_complex_1.svg        # Complex nesting with fill colors
input/fill_multi_holes_1.svg    # Multiple holes with fill colors

# Path-based shapes (NEW!)
input/path_donut_1.svg          # Path-based donut
input/path_curved_1.svg         # Curved paths with holes
input/path_complex_1.svg        # Complex paths with multiple holes
input/polygon_test_1.svg        # Polygon elements
input/mixed_elements_1.svg      # Mixed element types

# Containment based (fallback)
input/holes_test_1.svg          # Square donut (containment)
input/holes_test_2.svg          # Circular O (containment)

# Comparison files
input/comparison_old_1.svg      # Old approach (containment only)
input/comparison_new_1.svg      # New approach (fill colors)
input/comparison_basic_1.svg    # Basic shapes version
input/comparison_path_1.svg     # Path-based version (should be identical)
```

### Run Tests

```bash
# Create test files
python3 test_fill_color_holes.py
python3 test_path_support.py  # NEW! Path support tests

# Test hole processing logic
python3 test_holes_core.py

# Generate reliefs with holes
./run-docker.sh generate input/ output/fill_donut_1_relief.stl
./run-docker.sh generate input/ output/path_donut_1_relief.stl  # NEW! Path-based
./run-docker.sh generate input/ output/mixed_elements_1_relief.stl  # NEW! Mixed types
```

## 🔍 Technical Details

### Algorithm Steps

#### Fill Color Method:
1. **Parse SVG**: Extract all shapes with fill color information
2. **Classify Shapes**: White/none/transparent = holes, others = solid
3. **Find Containment**: Determine which holes belong to which solids
4. **Create Polygons with Holes**: Use Shapely's hole support
5. **Generate OpenSCAD**: Use `difference()` operations for holes

#### Containment Method:
1. **Parse SVG**: Extract all shapes as polygons
2. **Build Hierarchy**: Determine which shapes contain which others
3. **Calculate Depth**: Find nesting level for each shape
4. **Apply Even-Odd Rule**: Classify as solid (even depth) or hole (odd depth)
5. **Create Polygons with Holes**: Use Shapely's hole support
6. **Generate OpenSCAD**: Use `difference()` operations for holes

### OpenSCAD Generation

Polygons with holes generate OpenSCAD code like:
```openscad
difference() {
    // Outer shape
    polygon([[x1,y1], [x2,y2], ...]);
    
    // Hole 1
    polygon([[hx1,hy1], [hx2,hy2], ...]);
    
    // Hole 2 (if multiple holes)
    polygon([[hx1,hy1], [hx2,hy2], ...]);
}
```

## 🎯 Use Cases

### Typography
- Letters: A, B, D, O, P, Q, R
- Numbers: 0, 4, 6, 8, 9
- Symbols: @, ©, ®

### Architecture
- Windows and doors in walls
- Arches and openings
- Floor plans with rooms

### Mechanical Parts
- Washers and gaskets
- Brackets with mounting holes
- Gears with center holes

### Artistic Designs
- Decorative patterns
- Stencils and templates
- Complex geometric shapes

## 🚨 Troubleshooting

### Common Issues

**Problem**: Holes not appearing in output
- **Solution**: Check `process_holes: true` in config
- **Solution**: Use `fill="white"` for holes in SVG
- **Solution**: Verify `svg_hole_method: 'fill_color'` in config

**Problem**: Wrong shapes becoming holes
- **Solution**: Check fill colors in SVG (white = hole, others = solid)
- **Solution**: Ensure proper containment (holes inside solids)

**Problem**: Invalid polygon errors
- **Solution**: Ensure shapes don't self-intersect
- **Solution**: Check minimum area threshold

### Debug Output

Enable verbose output to see hole processing:
```
Found 2 shapes in SVG:
  Shape 0: rect, fill=black, is_hole=False
  Shape 1: rect, fill=white, is_hole=True
    Found hole in solid: rect in rect
    Created polygon with 1 holes
SVG hole detection result: 1 polygons
```

## 🎉 Examples

### Simple Donut (Fill Color Method)
```xml
<rect x="0" y="0" width="100" height="100" fill="black"/>
<rect x="25" y="25" width="50" height="50" fill="white"/>
```
**Result**: 100×100 square with 50×50 hole

### Path-Based Donut (NEW!)
```xml
<path d="M 0 0 L 100 0 L 100 100 L 0 100 Z" fill="black"/>
<path d="M 25 25 L 75 25 L 75 75 L 25 75 Z" fill="white"/>
```
**Result**: Identical to above, but using path elements

### Letter "A" (Fill Color Method)
```xml
<!-- Outer triangle -->
<polygon points="50,10 10,90 90,90" fill="black"/>
<!-- Inner triangle (hole) -->
<polygon points="50,30 30,70 70,70" fill="white"/>
```
**Result**: Triangle with triangular hole

### Curved Shape with Path (NEW!)
```xml
<!-- Curved outer shape -->
<path d="M 50 20 Q 150 20 150 100 Q 150 180 50 180 Q 20 180 20 100 Q 20 20 50 20 Z" fill="black"/>
<!-- Circular hole -->
<circle cx="100" cy="100" r="30" fill="white"/>
```
**Result**: Curved shape with circular hole

### Multiple Holes (Fill Color Method)
```xml
<!-- Large outer rectangle -->
<rect x="0" y="0" width="200" height="100" fill="black"/>
<!-- First hole -->
<rect x="20" y="20" width="40" height="40" fill="white"/>
<!-- Second hole -->
<rect x="80" y="20" width="40" height="40" fill="white"/>
<!-- Third hole -->
<rect x="140" y="20" width="40" height="40" fill="white"/>
```
**Result**: Rectangle with three square holes

### Mixed Elements (NEW!)
```xml
<!-- Outer shape: path -->
<path d="M 20 20 L 230 20 L 230 180 L 20 180 Z" fill="black"/>
<!-- Hole 1: rectangle -->
<rect x="40" y="40" width="50" height="50" fill="white"/>
<!-- Hole 2: circle -->
<circle cx="150" cy="65" r="25" fill="white"/>
<!-- Hole 3: triangular path -->
<path d="M 180 120 L 220 120 L 200 160 Z" fill="white"/>
```
**Result**: Rectangle with mixed-type holes (square, circle, triangle)

## 📚 References

- [Even-Odd Rule (Wikipedia)](https://en.wikipedia.org/wiki/Even%E2%80%93odd_rule)
- [SVG Fill Rules](https://developer.mozilla.org/en-US/docs/Web/SVG/Attribute/fill-rule)
- [Shapely Polygon with Holes](https://shapely.readthedocs.io/en/stable/manual.html#polygons)
- [OpenSCAD Boolean Operations](https://openscad.org/documentation.html)

---

🎯 **The enhanced holes feature with fill color detection provides a reliable, intuitive way to create professional-quality relief models with complex internal structures. Simply use white fills for holes and any other color for solid regions!**

# Relief Generator

A professional tool for creating 3D relief models from layered 2D vector files (DXF/SVG), with advanced support for complex artwork and holes.

## Overview

The Relief Generator transforms multiple 2D vector files into detailed 3D relief models using progressive depth cutting. It excels at processing complex SVG artwork, including Adobe Illustrator files with curved paths, and supports sophisticated hole patterns using fill-color detection.

## Key Features

### 🎨 Advanced SVG Processing
- **Complex path support** - Handles curved paths, Bézier curves, and Adobe Illustrator files
- **Multi-element support** - Processes `<rect>`, `<circle>`, `<ellipse>`, `<path>`, `<polygon>`, and `<polyline>` elements
- **CSS parsing** - Supports class-based styling and stroke-only graphics
- **Adaptive sampling** - High-quality curve conversion with configurable detail levels

### 🕳️ Professional Holes Support
- **Fill-color detection** - Use `fill="white"` for holes, other colors for solid regions
- **Complex nesting** - Supports multiple holes, nested patterns, and even-odd rule processing
- **Mixed elements** - Holes work with any combination of SVG element types

### 🏗️ True Relief Generation
- **OpenSCAD-based cutting** - Reliable boolean operations for precise relief cuts
- **Progressive depths** - Each layer cuts deeper than the previous (1mm, 2mm, 3mm...)
- **Configurable parameters** - Adjustable cut depths, base thickness, and margins
- **Professional output** - Clean STL files ready for 3D printing or CNC machining

### 🐳 Production Ready
- **Docker support** - Containerized for consistent results across environments
- **Comprehensive documentation** - Detailed guides and examples
- **Robust error handling** - Graceful fallbacks and informative error messages

## Installation

### Option 1: Local Installation

```bash
pip install -r requirements.txt
```

### Option 2: Docker (Recommended)

```bash
# Build the Docker image
./run-docker.sh build

# Or use docker-compose
docker-compose build
```

## Usage

### Local Usage

```bash
python relief_generator.py input_folder/ output_file.stl
```

### Docker Usage

```bash
# Quick start with the run script
./run-docker.sh generate input/ output/model.stl

# Or using Docker directly
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output:rw \
  relief-generator \
  input/ output/model.stl
```

For detailed Docker usage, see [DOCKER.md](DOCKER.md).

### Input File Naming Convention

Files should be named with a numeric suffix indicating layer order:
- `example_1.svg` (bottom layer - shallowest cut)
- `example_2.svg` (middle layer - deeper cut)
- `example_3.svg` (top layer - deepest cut)

### Holes Support

Create holes using fill colors in your SVG files:
- **White fills** (`fill="white"`) = holes
- **Other colors** (`fill="black"`, `fill="red"`, etc.) = solid regions
- **No fill** (`fill="none"`) = solid regions (for stroke-only graphics)

The system also supports complex nesting with the even-odd rule and works with all SVG element types including complex paths from Adobe Illustrator.

See [HOLES_FEATURE.md](HOLES_FEATURE.md) for detailed documentation.

## Configuration

Edit `config.yaml` to adjust:
- Relief cut depths and base thickness
- Base margins and smoothing
- Scaling factors and output resolution
- **Hole processing settings**
- **Path sampling quality for smooth curves**

### Relief Settings
```yaml
relief:
  cut_depth: 1.0        # Depth of each relief cut (mm)
  base_thickness: 5.0   # Total base block thickness (mm)
  base_margin: 5.0      # Margin around relief area (mm)

processing:
  process_holes: true   # Enable hole processing
  svg_hole_method: 'fill_color'  # Use fill colors for hole detection
  path_sampling_quality: 'high'  # Smooth curve conversion
```

## Dependencies

- Python 3.8+
- OpenSCAD (for 3D operations)
- Required Python packages (see requirements.txt)

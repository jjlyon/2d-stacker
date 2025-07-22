# Relief Generator

A tool for creating 3D relief models from layered 2D vector files (DXF/SVG).

## Overview

This project takes multiple 2D vector files representing different layers of an image and extrudes them to create a stacked 3D relief model. The layers are automatically ordered based on the numeric suffix in the filename.

## Features

- Supports DXF and SVG input files
- Automatic layer ordering based on filename numbering
- **True relief generation using OpenSCAD** - creates base blocks with carved relief cuts
- **Holes support with even-odd rule** - handles nested shapes (donuts, letters, complex patterns)
- Configurable relief depths and base dimensions
- Exports to STL format for 3D printing
- Preview capabilities
- Docker support for easy deployment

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
- `example_1.svg` (bottom layer)
- `example_2.svg` 
- `example_3.svg` (top layer)

### Holes Support

SVG files can contain nested shapes that create holes using the even-odd rule:
- Outermost shapes = solid regions
- Shapes inside those = holes  
- Shapes inside holes = solid again
- And so on, alternating

See [HOLES_FEATURE.md](HOLES_FEATURE.md) for detailed documentation.

## Configuration

Edit `config.yaml` to adjust:
- Relief cut depths and base thickness
- Base margins and smoothing
- Scaling factors and output resolution
- **Hole processing settings**

### Relief Settings
```yaml
relief:
  cut_depth: 1.0        # Depth of each relief cut (mm)
  base_thickness: 10.0  # Total base block thickness (mm)
  base_margin: 5.0      # Margin around relief area (mm)

processing:
  process_holes: true   # Enable hole processing (NEW!)
```

For detailed configuration options, see [RELIEF_SYSTEM.md](RELIEF_SYSTEM.md).

## Dependencies

- Python 3.8+
- OpenSCAD (for 3D operations)
- Required Python packages (see requirements.txt)

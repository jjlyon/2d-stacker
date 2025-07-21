# Relief Generator

A tool for creating 3D relief models from layered 2D vector files (DXF/SVG).

## Overview

This project takes multiple 2D vector files representing different layers of an image and extrudes them to create a stacked 3D relief model. The layers are automatically ordered based on the numeric suffix in the filename.

## Features

- Supports DXF and SVG input files
- Automatic layer ordering based on filename numbering
- Configurable extrusion heights and layer spacing
- Exports to STL format for 3D printing
- Preview capabilities

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python relief_generator.py input_folder/ output_file.stl
```

### Input File Naming Convention

Files should be named with a numeric suffix indicating layer order:
- `example_1.svg` (bottom layer)
- `example_2.svg` 
- `example_3.svg` (top layer)

## Configuration

Edit `config.yaml` to adjust:
- Layer heights
- Base thickness
- Scaling factors
- Output resolution

## Dependencies

- Python 3.8+
- OpenSCAD (for 3D operations)
- Required Python packages (see requirements.txt)

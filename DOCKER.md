# Docker Setup for Relief Generator

This document explains how to run the Relief Generator application using Docker.

## Prerequisites

- Docker installed on your system
- Docker Compose (optional, for easier management)

## Quick Start

### 1. Build the Docker Image

```bash
# Using the provided script (recommended)
./run-docker.sh build

# Or manually
docker build -t relief-generator .
```

### 2. Prepare Your Input Files

Create an `input/` directory and place your DXF/SVG files:

```bash
mkdir -p input output
# Copy your vector files to input/
# Files should follow naming convention: example_1.svg, example_2.svg, etc.
```

### 3. Generate Relief Model

```bash
# Using the run script (recommended)
./run-docker.sh generate input/ output/my_relief.stl

# Or manually with Docker
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output:rw \
  -v $(pwd)/config.yaml:/app/config.yaml:ro \
  relief-generator \
  input/ output/my_relief.stl

# Run built-in example
docker run --rm \
  -v $(pwd)/output:/app/output:rw \
  relief-generator \
  example
```

### 4. Run Example (Optional)

To test the setup with sample data:

```bash
# Run the built-in example
./run-docker.sh example

# This will create:
# - output/sample_layers/ (sample SVG files)
# - output/sample_relief.stl (3D model)
# - output/sample_relief.png (preview image)
```

## Usage Methods

### Method 1: Using the Run Script (Recommended)

The `run-docker.sh` script provides convenient commands:

```bash
# Build the image
./run-docker.sh build

# Generate relief model
./run-docker.sh generate input/ output/model.stl

# Run built-in example
./run-docker.sh example

# Open interactive shell for debugging
./run-docker.sh shell

# Clean up Docker resources
./run-docker.sh clean

# Show help
./run-docker.sh help
```

### Method 2: Using Docker Compose

```bash
# Build and run with docker-compose
docker-compose up --build

# Run specific command
docker-compose run relief-generator input/ output/model.stl

# Interactive shell
docker-compose run relief-generator /bin/bash
```

### Method 3: Direct Docker Commands

```bash
# Build image
docker build -t relief-generator .

# Run relief generator
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output:rw \
  -v $(pwd)/config.yaml:/app/config.yaml:ro \
  relief-generator \
  input/ output/relief.stl

# Run example
docker run --rm \
  -v $(pwd)/output:/app/output:rw \
  relief-generator \
  example

# Interactive mode
docker run --rm -it \
  -v $(pwd)/input:/app/input:rw \
  -v $(pwd)/output:/app/output:rw \
  relief-generator \
  bash
```

## Volume Mounts

The Docker setup uses the following volume mounts:

- `./input:/app/input:ro` - Input vector files (read-only)
- `./output:/app/output:rw` - Output STL files (read-write)
- `./config.yaml:/app/config.yaml:ro` - Configuration file (read-only)

## Configuration

### Custom Configuration

You can modify the `config.yaml` file to adjust:
- Layer heights and spacing
- Mesh resolution
- Output format
- Processing options

The configuration file is automatically mounted into the container.

### Environment Variables

You can set environment variables for the container:

```bash
docker run --rm \
  -e PYTHONUNBUFFERED=1 \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output:rw \
  relief-generator \
  input/ output/model.stl
```

## Troubleshooting

### Common Issues

1. **Permission Errors**
   ```bash
   # Fix output directory permissions
   sudo chown -R $USER:$USER output/
   ```

2. **Input Files Not Found**
   - Ensure input files are in the `input/` directory
   - Check file naming convention (numeric suffixes)
   - Verify file permissions

3. **"Directory 'python' does not exist" Error**
   - This was fixed in the latest version with the smart entrypoint script
   - Make sure you're using the updated Docker image
   - Rebuild the image: `./run-docker.sh clean && ./run-docker.sh build`

4. **"'Trimesh' object has no attribute 'is_valid'" Error**
   - This was a compatibility issue with newer trimesh library versions
   - Fixed in the latest version of the mesh generator
   - Rebuild the image: `./run-docker.sh clean && ./run-docker.sh build`
   - See MESH_GENERATOR_FIX.md for detailed information

5. **"No valid meshes generated" Error**
   - Usually caused by invalid input polygons or triangulation failures
   - Check that your SVG/DXF files contain valid closed shapes
   - Ensure proper file naming convention (numeric suffixes)
   - Try with the built-in example first: `./run-docker.sh example`

6. **OpenSCAD Issues**
   - The container includes OpenSCAD for 3D operations
   - For GUI applications, you might need X11 forwarding

4. **Memory Issues**
   - For large models, increase Docker memory limits
   - Consider reducing mesh resolution in config.yaml

### Debug Mode

Run the container interactively to debug issues:

```bash
./run-docker.sh shell
# or
docker run --rm -it relief-generator /bin/bash
```

### Viewing Logs

```bash
# View container logs
docker logs relief-generator

# Run with verbose output
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output:rw \
  relief-generator \
  --verbose input/ output/model.stl
```

## Performance Considerations

### Resource Limits

You can limit container resources:

```bash
docker run --rm \
  --memory=4g \
  --cpus=2 \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output:rw \
  relief-generator \
  input/ output/model.stl
```

### Optimization Tips

1. **Reduce mesh resolution** in config.yaml for faster processing
2. **Use fewer layers** for initial testing
3. **Limit input file complexity** for better performance
4. **Use SSD storage** for input/output directories

## Security Notes

- The container runs as a non-root user (`appuser`)
- Input directory is mounted read-only
- Only output directory has write permissions
- No network access required for basic operations

## Cleanup

Remove Docker resources when done:

```bash
# Using the run script
./run-docker.sh clean

# Or manually
docker stop relief-generator 2>/dev/null || true
docker rm relief-generator 2>/dev/null || true
docker rmi relief-generator 2>/dev/null || true
```

## Integration with CI/CD

Example GitHub Actions workflow:

```yaml
name: Generate Relief Model
on: [push]
jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker image
        run: docker build -t relief-generator .
      - name: Generate model
        run: |
          mkdir -p output
          docker run --rm \
            -v ${{ github.workspace }}/input:/app/input:ro \
            -v ${{ github.workspace }}/output:/app/output:rw \
            relief-generator \
            input/ output/model.stl
      - name: Upload artifacts
        uses: actions/upload-artifact@v3
        with:
          name: relief-model
          path: output/
```

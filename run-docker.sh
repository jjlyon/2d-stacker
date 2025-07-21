#!/bin/bash

# Relief Generator Docker Runner Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    print_error "Docker Compose is not available. Please install Docker Compose."
    exit 1
fi

# Create necessary directories
mkdir -p input output

# Function to show usage
show_usage() {
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  build           Build the Docker image"
    echo "  run             Run the relief generator (interactive)"
    echo "  generate        Generate relief from input folder"
    echo "  example         Run the sample relief generation example"
    echo "  test-single     Test single layer relief generation"
    echo "  test-openscad   Test OpenSCAD relief generation"
    echo "  test-simple     Test OpenSCAD installation"
    echo "  shell           Open shell in container"
    echo "  clean           Remove Docker image and containers"
    echo "  help            Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 build                                    # Build the image"
    echo "  $0 generate input/ output/model.stl         # Generate relief"
    echo "  $0 run input/ output/model.stl              # Same as generate"
    echo "  $0 example                                  # Run sample example"
    echo "  $0 test-single                              # Test single layer"
    echo "  $0 shell                                    # Interactive shell"
}

# Build Docker image
build_image() {
    print_info "Building Relief Generator Docker image..."
    docker build -t relief-generator .
    print_info "Build completed successfully!"
}

# Run relief generator
run_generator() {
    if [ $# -lt 2 ]; then
        print_error "Usage: $0 run <input_folder> <output_file.stl>"
        exit 1
    fi
    
    local input_folder="$1"
    local output_file="$2"
    
    # Check if input folder exists
    if [ ! -d "$input_folder" ]; then
        print_error "Input folder '$input_folder' does not exist"
        exit 1
    fi
    
    print_info "Running Relief Generator..."
    print_info "Input: $input_folder"
    print_info "Output: $output_file"
    
    docker run --rm \
        -v "$(pwd)/$input_folder:/app/input:ro" \
        -v "$(pwd)/output:/app/output:rw" \
        -v "$(pwd)/config.yaml:/app/config.yaml:ro" \
        relief-generator \
        input/ "output/$(basename "$output_file")"
}

# Run example script
run_example() {
    print_info "Running Relief Generator example..."
    print_info "This will create sample SVG files and generate a relief model"
    
    # Ensure output directory exists
    mkdir -p output
    
    docker run --rm \
        -v "$(pwd)/output:/app/output:rw" \
        relief-generator \
        example
        
    print_info "Example completed! Check output/ directory for results."
    print_info "Files created:"
    print_info "  - output/sample_layers/ (input SVG files)"
    print_info "  - output/sample_relief.stl (3D model)"
    print_info "  - output/sample_relief.png (preview image, if enabled)"
}

# Run single layer test
run_single_test() {
    print_info "Running single layer relief test..."
    print_info "This will test basic relief generation with one layer"
    
    # Ensure output directory exists
    mkdir -p output
    
    docker run --rm \
        -v "$(pwd)/output:/app/output:rw" \
        relief-generator \
        python examples/single_layer_test.py
        
    print_info "Single layer test completed! Check output/ directory for results."
    print_info "Files created:"
    print_info "  - output/single_layer_test/ (input SVG file)"
    print_info "  - output/single_layer_relief.stl (test relief model)"
}

# Run simple OpenSCAD test
run_simple_test() {
    print_info "Testing OpenSCAD installation..."
    print_info "This will check if OpenSCAD is properly installed and working"
    
    docker run --rm \
        relief-generator \
        test-openscad-simple
        
    print_info "OpenSCAD installation test completed!"
}

# Run OpenSCAD test
run_openscad_test() {
    print_info "Testing OpenSCAD relief generation..."
    print_info "This will test relief generation using OpenSCAD boolean operations"
    
    # Ensure output directory exists
    mkdir -p output
    
    docker run --rm \
        -v "$(pwd)/output:/app/output:rw" \
        relief-generator \
        test-openscad
        
    print_info "OpenSCAD test completed!"
    print_info "Check output/openscad_test_relief.stl for the result"
}

# Open interactive shell
open_shell() {
    print_info "Opening interactive shell in Relief Generator container..."
    docker run --rm -it \
        -v "$(pwd)/input:/app/input:rw" \
        -v "$(pwd)/output:/app/output:rw" \
        -v "$(pwd)/config.yaml:/app/config.yaml:ro" \
        relief-generator \
        bash
}

# Clean up Docker resources
clean_docker() {
    print_info "Cleaning up Docker resources..."
    
    # Stop and remove containers
    if docker ps -a --format "table {{.Names}}" | grep -q "relief-generator"; then
        docker stop relief-generator 2>/dev/null || true
        docker rm relief-generator 2>/dev/null || true
    fi
    
    # Remove image
    if docker images --format "table {{.Repository}}" | grep -q "relief-generator"; then
        docker rmi relief-generator 2>/dev/null || true
    fi
    
    print_info "Cleanup completed!"
}

# Main script logic
case "${1:-help}" in
    build)
        build_image
        ;;
    run|generate)
        shift
        run_generator "$@"
        ;;
    example)
        run_example
        ;;
    test-single)
        run_single_test
        ;;
    test-simple)
        run_simple_test
        ;;
    test-openscad)
        run_openscad_test
        ;;
    shell)
        open_shell
        ;;
    clean)
        clean_docker
        ;;
    help|--help|-h)
        show_usage
        ;;
    *)
        print_error "Unknown command: $1"
        show_usage
        exit 1
        ;;
esac

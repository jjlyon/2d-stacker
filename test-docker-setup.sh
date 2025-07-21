#!/bin/bash

# Test script to verify Docker setup without actually running Docker

echo "=== Relief Generator Docker Setup Verification ==="
echo

# Check if all required files exist
echo "Checking required files..."
files=(
    "Dockerfile"
    "docker-compose.yml"
    ".dockerignore"
    "run-docker.sh"
    "docker-entrypoint.sh"
    "DOCKER.md"
    "requirements.txt"
    "config.yaml"
    "relief_generator.py"
    "examples/docker_example.py"
)

all_good=true
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file"
    else
        echo "❌ $file (missing)"
        all_good=false
    fi
done

echo
echo "Checking directory structure..."
dirs=("parsers" "generators" "examples")
for dir in "${dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo "✅ $dir/"
    else
        echo "❌ $dir/ (missing)"
        all_good=false
    fi
done

echo
echo "Checking file permissions..."
if [ -x "run-docker.sh" ]; then
    echo "✅ run-docker.sh is executable"
else
    echo "❌ run-docker.sh is not executable"
    all_good=false
fi

if [ -x "examples/docker_example.py" ]; then
    echo "✅ examples/docker_example.py is executable"
else
    echo "❌ examples/docker_example.py is not executable"
    all_good=false
fi

if [ -x "docker-entrypoint.sh" ]; then
    echo "✅ docker-entrypoint.sh is executable"
else
    echo "❌ docker-entrypoint.sh is not executable"
    all_good=false
fi

echo
echo "Checking Dockerfile syntax..."
if grep -q "FROM python:3.11-slim" Dockerfile; then
    echo "✅ Dockerfile has correct base image"
else
    echo "❌ Dockerfile base image issue"
    all_good=false
fi

if grep -q "WORKDIR /app" Dockerfile; then
    echo "✅ Dockerfile sets working directory"
else
    echo "❌ Dockerfile working directory issue"
    all_good=false
fi

echo
echo "Checking run script commands..."
if grep -q "build)" run-docker.sh; then
    echo "✅ Build command available"
else
    echo "❌ Build command missing"
    all_good=false
fi

if grep -q "example)" run-docker.sh; then
    echo "✅ Example command available"
else
    echo "❌ Example command missing"
    all_good=false
fi

echo
if [ "$all_good" = true ]; then
    echo "🎉 Docker setup verification PASSED!"
    echo
    echo "To use the dockerized Relief Generator:"
    echo "1. Build the image: ./run-docker.sh build"
    echo "2. Run example: ./run-docker.sh example"
    echo "3. Generate relief: ./run-docker.sh generate input/ output/model.stl"
    echo
    echo "For detailed usage, see DOCKER.md"
else
    echo "❌ Docker setup verification FAILED!"
    echo "Please fix the issues above before using Docker."
fi

#!/bin/bash

# Docker entrypoint script for Relief Generator

set -e

# If first argument is "python", execute it directly
if [ "$1" = "python" ]; then
    exec "$@"
fi

# If first argument is "bash" or "sh", execute shell
if [ "$1" = "bash" ] || [ "$1" = "sh" ]; then
    exec "$@"
fi

# If first argument starts with "-", it's probably a flag for relief_generator.py
if [ "${1#-}" != "$1" ]; then
    exec python relief_generator.py "$@"
fi

# If first argument is a directory or looks like a path, run relief_generator.py
if [ -d "$1" ] || [[ "$1" == *"/"* ]] || [[ "$1" == *"."* ]]; then
    exec python relief_generator.py "$@"
fi

# If first argument is "example", run the example script
if [ "$1" = "example" ]; then
    exec python examples/docker_example.py
fi

# If first argument is "test-single", run the single layer test
if [ "$1" = "test-single" ]; then
    exec python examples/single_layer_test.py
fi

# If first argument is "test-openscad", run the OpenSCAD test
if [ "$1" = "test-openscad" ]; then
    exec python examples/test_openscad.py
fi

# If first argument is "test-openscad-simple", run the simple OpenSCAD test
if [ "$1" = "test-openscad-simple" ]; then
    exec python examples/test_openscad_simple.py
fi

# If first argument is "help" or "--help", show help
if [ "$1" = "help" ] || [ "$1" = "--help" ]; then
    exec python relief_generator.py --help
fi

# Default: run relief_generator.py with all arguments
exec python relief_generator.py "$@"

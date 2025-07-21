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

# If first argument is "help" or "--help", show help
if [ "$1" = "help" ] || [ "$1" = "--help" ]; then
    exec python relief_generator.py --help
fi

# Default: run relief_generator.py with all arguments
exec python relief_generator.py "$@"

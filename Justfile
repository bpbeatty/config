image_name := env_var_or_default("IMAGE_NAME", "config")
image_registry := env_var_or_default("IMAGE_REGISTRY", "ghcr.io/bpbeatty")
tag := env_var_or_default("TAG", "latest")
engine := `command -v podman || command -v docker`

# List available recipes
default:
    @just --list

# Build the container image locally
build:
    {{ engine }} build -f Containerfile -t {{ image_name }}:{{ tag }} .

# Build and extract the compiled RPMs and files to ./output for inspection
extract: build
    #!/usr/bin/env bash
    set -euo pipefail
    rm -rf ./output
    mkdir -p ./output
    container_id=$({{ engine }} create {{ image_name }}:{{ tag }})
    trap '{{ engine }} rm -f "$container_id" >/dev/null' EXIT
    {{ engine }} cp "$container_id":/rpms ./output/rpms
    {{ engine }} cp "$container_id":/files ./output/files
    echo "Extracted build artifacts to ./output/"

# Validate policy.json syntax using jq or python
lint:
    @if command -v jq >/dev/null; then \
        jq empty files/usr/etc/containers/policy.json && echo "policy.json is valid JSON"; \
    else \
        python3 -m json.tool files/usr/etc/containers/policy.json >/dev/null && echo "policy.json is valid JSON"; \
    fi

# Tag and push the image to the registry
push: build
    {{ engine }} tag {{ image_name }}:{{ tag }} {{ image_registry }}/{{ image_name }}:{{ tag }}
    {{ engine }} push {{ image_registry }}/{{ image_name }}:{{ tag }}

# Sign the pushed image using cosign (requires COSIGN_PRIVATE_KEY or cosign.key)
sign:
    #!/usr/bin/env bash
    set -euo pipefail
    if [ -n "${COSIGN_PRIVATE_KEY:-}" ]; then
        cosign sign -y --key env://COSIGN_PRIVATE_KEY {{ image_registry }}/{{ image_name }}:{{ tag }}
    elif [ -f "cosign.key" ]; then
        cosign sign -y --key cosign.key {{ image_registry }}/{{ image_name }}:{{ tag }}
    else
        echo "Error: Set COSIGN_PRIVATE_KEY or place cosign.key in the repo root." >&2
        exit 1
    fi

# Remove local build artifacts and temporary images
clean:
    rm -rf ./output
    -{{ engine }} rmi {{ image_name }}:{{ tag }}

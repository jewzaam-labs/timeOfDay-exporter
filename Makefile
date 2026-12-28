# Container image only; the exporter itself is a single script (see README).
.PHONY: build-image push-image

IMAGE_NAME ?= timeofday-exporter
IMAGE_TAG ?= $(shell sed -n 's/^version *= *"\(.*\)"/\1/p' pyproject.toml)
VERSION_FILE ?= src/py/timeOfDay-exporter.py
VERSION_DIRS ?= src/py/ Dockerfile requirements.txt pyproject.toml
-include make/version-check.mk
REGISTRY ?= ghcr.io/jewzaam

# Container builder: prefer docker, fall back to podman. Override with DOCKER=<path>.
DOCKER ?= $(shell command -v docker 2>/dev/null || command -v podman 2>/dev/null)

build-image:  ## Build the OCI container image (docker or podman)
	@if [ -z "$(DOCKER)" ]; then echo "build-image: no container builder on PATH (docker or podman). Set DOCKER=<path> to override." >&2; exit 1; fi
	"$(DOCKER)" build -t $(IMAGE_NAME):$(IMAGE_TAG) .

push-image: build-image  ## Tag + push the OCI image to $(REGISTRY)
	"$(DOCKER)" tag $(IMAGE_NAME):$(IMAGE_TAG) $(REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG)
	"$(DOCKER)" tag $(IMAGE_NAME):$(IMAGE_TAG) $(REGISTRY)/$(IMAGE_NAME):latest
	"$(DOCKER)" push $(REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG)
	"$(DOCKER)" push $(REGISTRY)/$(IMAGE_NAME):latest

# Docker Layer Analyzer

[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/username/DockerLayerAnalyzer?style=social)](https://github.com/username/DockerLayerAnalyzer)
[![PyPI Version](https://img.shields.io/pypi/v/dev-docker-layer-analyzer.svg)](https://pypi.org/project/dev-docker-layer-analyzer/)

## Introduction

**Docker Layer Analyzer** (`dev-docker-layer-analyzer`) is a robust command-line interface (CLI) tool designed to help backend developers and DevOps engineers optimize containerized environments. By deep-diving into Docker image layers, this tool identifies inefficient constructions, detects redundant files, and proposes actionable Dockerfile improvements. The goal is to enable smaller, faster, and more secure container builds through automated analysis and historical tracking.

## Features

*   **Layer Inspection**: Granular extraction and parsing of individual layers within Docker images.
*   **Waste Detection**: Automated identification of redundant files, unnecessary caches, and bloat.
*   **Optimization Proposals**: Generation of concrete Dockerfile suggestions to reduce image size and build time.
*   **Historical Tracking**: Metrics recording system to track build improvements over time.
*   **CI/CD Integration**: Pre-built hooks for seamless analysis within your pipeline workflows.
*   **Visual Reporting**: High-quality, machine-readable, and visual reports using the `rich` library.
*   **Flexible Output**: Support for JSON and YAML export formats for downstream automation.

## Installation

To install the latest stable version, ensure you have Python 3.8 or higher installed on your system:

```bash
pip install dev-docker-layer-analyzer
```

**Requirements:**
*   Python 3.8+
*   `docker-py` (installs automatically with the package)
*   `docker` daemon running and accessible via socket

## Quick Start

Get started in seconds by analyzing an existing image. This example analyzes the official `nginx` image and generates a report.

```bash
# Analyze an image and print the summary to console
docker-layer-analyzer analyze nginx:latest

# Generate a JSON report for automation pipelines
docker-layer-analyzer analyze nginx:latest --format json > report.json

# Suggest optimizations and write them to a file
docker-layer-analyzer analyze nginx:latest --optimize --output dockerfile.suggestions
```

## Usage

The CLI provides several subcommands to cater to different workflow needs.

### Analyze an Image
Run a standard analysis to see layer breakdown and potential waste.

```bash
docker-layer-analyzer analyze <image-name> [options]

Options:
  --format, -f      Output format: [text, json, yaml] (default: text)
  --verbose, -v     Enable detailed logs
  --output, -o      Save output to a file
  --layers          Focus output on specific layer IDs
  --optimize, -s    Trigger optimization suggestions
```

### Compare Images
Compare two different versions of an image to see size deltas.

```bash
docker-layer-analyzer compare v1.0.0 v2.0.0 --report summary
```

### CI/CD Integration Hook
Use the hook for exit-code based pass/fail in CI environments.

```bash
# Fail the build if image size exceeds a threshold
docker-layer-analyzer hook --threshold 200MB --image my-app:latest
```

### Generate Historical Report
View build metrics recorded over time.

```bash
docker-layer-analyzer report --history --output stats.yaml
```

## Architecture

The project is modular, allowing for easy extension and integration into custom workflows.

| Module | Description |
| :--- | :--- |
| `Layer_Parser` | Extracts and parses individual layers from Docker images for inspection and metadata retrieval. |
| `Waste_Detector` | Scans layers to identify redundant files, unused caches, and security vulnerabilities within filesystem layers. |
| `Optimization_Proposer` | Analyzes parsing data to generate Dockerfile instructions that reduce size and improve layer caching. |
| `Build_Tracker` | Records historical build metrics (size, layers, time) to track improvements over time. |
| `Integration_Hook` | Provides standardized hooks to integrate analysis results into CI/CD pipelines (Jenkins, GitHub Actions, etc.).
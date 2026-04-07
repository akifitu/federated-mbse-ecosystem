# Federated MBSE Ecosystem

`Federated MBSE Ecosystem` is the largest umbrella repository in this portfolio. It links a program-office hub, an MBSE model registry hub, and a release-governance hub into one layered systems engineering ecosystem.

This repo is not just a collection of projects. It is a top-level entry point for a federated portfolio architecture where:

- one direct hub contains its own direct hubs
- one of those nested hubs contains six engineering workstreams
- parallel hubs add architecture and release-governance viewpoints

## Selected Theme

The selected ecosystem theme is **Federated MBSE Ecosystem for Autonomous Disaster Response**.

This theme works because it supports:

- architecture and model governance
- program-office organization
- nested engineering workstreams
- release and publication governance

Alternative ecosystem ideas are documented in [docs/ecosystem_ideas.md](docs/ecosystem_ideas.md).

## Direct Hubs

The ecosystem links these direct hubs under `hubs/`:

1. `autonomous-disaster-response-program-office`
2. `mbse-model-registry`
3. `release-readiness-command-center`

The first hub already contains three direct hubs of its own, and one of those contains six more workstreams. That makes this repository the top layer of a genuinely nested portfolio.

## Repository Map

```text
.
|-- data/                    # Ecosystem hub manifest
|-- docs/                    # Idea selection, architecture, recruiter guide, plan
|-- reports/                 # Generated ecosystem-level artifacts
|-- src/federated_ecosystem/ # Validators, exporters, and CLI
|-- tests/                   # Regression tests
|-- hubs/                    # Direct git submodules for ecosystem hubs
|-- .github/workflows/       # CI with recursive submodule checkout
|-- Makefile                 # Common commands
`-- README.md
```

## Quick Start

Clone recursively:

```bash
git clone --recurse-submodules https://github.com/akifitu/federated-mbse-ecosystem.git
```

Then run:

```bash
make test
make build-ecosystem
```

Or run the CLI directly:

```bash
PYTHONPATH=src python3 -m federated_ecosystem.cli build --manifest data/ecosystem_hubs.json --repo-root . --export-dir reports
```

## Generated Outputs

- `reports/ecosystem-summary.md`
- `reports/hub-inventory.csv`
- `reports/topology-inventory.csv`
- `reports/ecosystem-dashboard.html`

## Documentation

- [docs/README.md](docs/README.md)
- [docs/ecosystem_ideas.md](docs/ecosystem_ideas.md)
- [docs/program_plan.md](docs/program_plan.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/recruiter_guide.md](docs/recruiter_guide.md)

## Why This Is Strong For A Systems Engineering Portfolio

This repo shows layered scale, governance, architecture thinking, and configuration control in one place. It is the closest thing in this portfolio to a real multi-hub engineering ecosystem.

# ADR-NNNN: Short Decision Title

- **Status:** Proposed
- **Date:** YYYY-MM-DD
- **Owners:** Name or team
- **Decision scope:** Module, process, or cross-cutting concern
- **Supersedes:** ADR-NNNN or Not applicable
- **Superseded by:** Not applicable

## Context

Describe the problem, current constraints, target hardware impact, relevant
security/data boundaries, and why a durable architectural decision is needed.

## Decision drivers

- Measurable requirement or constraint
- Local-first and privacy impact
- Maintainability and replaceability
- Reliability and operational cost
- M1/16 GB resource impact

## Considered options

### Option 1: Name

Describe the design, benefits, costs, risks, and evidence.

### Option 2: Name

Describe the design, benefits, costs, risks, and evidence.

## Decision

State the selected option and the exact boundary or rule it establishes. Include
configuration or compatibility implications without embedding secrets or
machine-specific values.

## Consequences

### Positive

- Consequence

### Negative

- Consequence and mitigation

### Neutral

- Operational or organizational implication

## Security and privacy

Describe permissions, trust boundaries, data handling, logging, and failure
behavior.

## Resource impact

Describe expected memory, CPU/GPU, disk, network, startup, and concurrency cost.
State how it will be measured on the target Mac.

## Implementation plan

1. Session-sized task
2. Session-sized task

## Validation

- Test or benchmark
- Acceptance threshold
- Rollback or forward-recovery exercise

## Rollback or replacement

Explain how the decision can be reversed or superseded without corrupting data
or rewriting domain behavior.

## References

- Related requirement, RFC, issue, benchmark, or prior ADR

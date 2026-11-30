# ADR 0010: Compare planned removal with abrupt failure

**Status:** Proposed

## Context

The controlled failure test restored capacity but caused 1,026 failed HTTP requests. Reducing the client impact of instance removal is the highest-priority follow-up identified in the investigation.

## Decision

Investigate ALB health checks, routing, deregistration and application shutdown. Compare planned draining and graceful shutdown with abrupt EC2 termination, then repeat the same failure workload and compare client outcomes.

## Alternatives considered

- Increasing deregistration delay alone may help planned removal but cannot be assumed to fix abrupt failures.
- Adding more instances would increase spare capacity but would not directly address health detection and traffic routing.

## Consequences

- A controlled comparison could identify which changes reduce client-facing errors.
- Planned removal and unexpected failure require different handling.
- Further deployment, instrumentation and testing would incur time and infrastructure cost.

## Validation

Not implemented or tested. The [original failure summary](../../results/resilience/summary.csv) and [target connection errors](../../results/resilience/target-connection-errors.png) provide the comparison baseline.

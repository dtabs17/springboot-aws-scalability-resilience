# ADR 0007: Use request-based target tracking

**Status:** Implemented

## Context

Average CPU utilisation remained relatively low during earlier tests. CPU-based scaling might not trigger under the observed GET workload.

## Decision

Use `ALBRequestCountPerTarget` target tracking at 3,000 requests per target per minute with a 300-second instance warmup and scale-in enabled. Begin with one instance and permit up to three.

## Alternatives considered

- CPU-based scaling is a reasonable alternative for CPU-bound workloads but was less suited to demonstrating elasticity in these experiments.
- Fixed capacity provides a useful performance control but cannot demonstrate demand-driven elasticity.

## Consequences

- Request-based scaling responds to traffic demand and allows idle capacity to decrease.
- The threshold was selected to demonstrate elasticity, not establish maximum instance capacity.
- The warmup was a cautious configured allowance, not a measured readiness duration.

## Validation

The [policy configuration](../../results/elasticity/scaling-policy.png) and [CloudWatch history](../../results/elasticity/requests-per-target-and-healthy-hosts.png) show that a 150 RPS workload for 12 minutes led to one-to-three scale-out and subsequent scale-in to one. Exact launch-to-serving timings were not measured.

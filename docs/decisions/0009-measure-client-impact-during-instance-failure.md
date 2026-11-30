# ADR 0009: Measure client impact during instance failure

**Status:** Implemented

## Context

A replacement instance becoming healthy does not necessarily mean requests continued successfully during the failure.

## Decision

Fix Product ASG capacity at two, begin a 100 RPS GET workload for 15 minutes and deliberately terminate one instance. Record k6 HTTP failures and dropped iterations alongside ALB healthy target count, ALB-generated 5XX responses, connection errors and ASG activity.

## Alternatives considered

- Observing only the ASG replacement event would omit client-visible errors.
- A planned graceful removal would test a different failure scenario.
- AZ-wide, Coupon or RDS failure tests would investigate other failure domains and were outside this experiment.

## Consequences

- The experiment distinguishes infrastructure recovery from service continuity.
- Abrupt termination can interrupt requests while target health and routing converge.
- One-minute metrics support approximate recovery timing but not per-request causal attribution.

## Validation

The [failure summary](../../results/resilience/summary.csv) records 1,026 failed requests of 89,181 and 820 dropped iterations. [Healthy targets](../../results/resilience/healthy-hosts.png) returned from one to two in approximately one to two minutes after termination. The [ALB 5XX metric](../../results/resilience/alb-5xx-errors.png) recorded 1,026 responses during the failure minute. This does not prove a one-to-one mapping between individual requests and connection errors.

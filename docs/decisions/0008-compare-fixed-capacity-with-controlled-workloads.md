# ADR 0008: Compare fixed capacity with controlled workloads

**Status:** Implemented

## Context

The performance investigation needed to distinguish the effect of replica count from changes in offered traffic and other test conditions.

## Decision

Pin ASG minimum, desired and maximum capacity at one, then two. Use k6 constant-arrival-rate GET workloads at 30, 100, 200, 400 and 600 RPS for two minutes each. Record throughput, latency, HTTP failures and dropped iterations separately. Verify coupon-backed POST functionality independently and retest the 600 RPS condition when the VU ceiling is reached.

## Alternatives considered

- Closed-loop or concurrency-only tests could vary the offered rate as response times change.
- Mixed GET/POST workloads and longer repeated runs would improve realism but require additional test preparation and resources.

## Consequences

- Using the same endpoint and read workload makes the comparison easier to interpret.
- Dropped iterations are missed scheduled arrivals, not HTTP failures.
- One run per main condition, changing client networks and short durations limit the conclusions. GET tests do not exercise Coupon under load.

## Validation

The [fixed-capacity measurements](../../results/horizontal-scaling/fixed-capacity.csv) show p95 decreasing from 55.33 ms to 34.66 ms at 400 RPS. The [600 RPS retests](../../results/horizontal-scaling/600-rps-retests.csv) show sensitivity to VU capacity and network changes, so no firm server-side conclusion is justified at that load.

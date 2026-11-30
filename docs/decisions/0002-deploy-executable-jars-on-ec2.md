# ADR 0002: Deploy executable JARs on EC2

**Status:** Implemented

## Context

The investigation focused on EC2 scaling and replacement. The existing Spring Boot applications could already be packaged with Maven and target Java 17.

## Decision

Package each service as an executable JAR and run it using Java 17 on EC2, with `systemd` for process supervision. Use Maven Toolchains to select the project JDK.

## Alternatives considered

- Docker on EC2 would provide more consistent runtime packaging and portability, but require image and container runtime management.
- ECS would introduce another orchestration layer beyond the EC2-focused investigation.
- Interactive Java processes would simplify early debugging but are unsuitable for unattended startup.

## Consequences

- Fewer deployment components were required for the investigation.
- The host runtime and service configuration must remain consistent across instances.
- Process supervision can restart a failed application but cannot replace a failed EC2 instance.

## Validation

Both services were deployed and exercised on Java 17. Coupon service restart and persisted read-back were verified. Product replicas subsequently became healthy behind the ALB. No Docker performance comparison was performed.

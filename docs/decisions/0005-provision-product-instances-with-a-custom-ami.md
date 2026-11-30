# ADR 0005: Provision Product instances with a custom AMI

**Status:** Implemented

## Context

Automatically created Product EC2 instances needed the correct application artefact, Java runtime and startup configuration. A previous manual deployment accidentally downloaded the Coupon JAR under a Product filename.

## Decision

Use a prepared Product AMI containing Java 17, the Product JAR and systemd service configuration. Use a launch template and launch-time configuration retrieval to start equivalent instances without embedding secrets in the image. Verify application identity when preparing the artefact rather than trusting its filename.

## Alternatives considered

- Install the runtime and fetch the application from scratch on each launch, reducing image maintenance but increasing boot dependencies and variability.
- Use container images to package the application and runtime, introducing container tooling.

## Consequences

- Prepared images make replica provisioning more predictable.
- Application or runtime changes require a new image and updated launch template.
- The earlier incorrect JAR incident supports adding automated artefact identity and checksum validation in future; such a guard was not implemented.

## Validation

JAR manifest inspection identified the incorrect application. The correct JAR was deployed, and AMI-based replacements subsequently passed ALB health checks and served requests. Exact boot-to-ready timings were not measured.

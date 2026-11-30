# ADR 0004: Externalise configuration and use instance roles

**Status:** Implemented

## Context

Hardcoded credentials and service endpoints make the same artefact difficult to deploy in different environments. Automatically replaced Product instances also require configuration without copying secrets into a reusable image.

## Decision

Use Spring Boot configuration placeholders and external `.env` configuration. Retrieve Product configuration from an AWS Systems Manager Parameter Store SecureString at launch using an instance IAM role. Keep deployment JARs in private S3 storage with role-based access, and use Session Manager for instance administration instead of inbound SSH.

## Alternatives considered

- Hardcoded configuration would be simpler but risks exposing secrets and requires environment-specific changes.
- AWS Secrets Manager could provide a dedicated secret management alternative with additional integration and potential cost.
- SSH and static access keys would introduce additional credential and access management.

## Consequences

- Application artefacts and the reusable Product AMI do not need embedded database credentials.
- IAM roles avoid distributing long-lived AWS access keys to instances.
- Bootstrapping depends on permissions and network reachability of AWS services. Secret rotation and full permission auditing were not implemented as part of this investigation.

## Validation

Private S3 retrieval and Session Manager access worked. New Product instances served requests once the launch networking issue was corrected. Individual SecureString retrieval logs were not independently inspected for every replica.

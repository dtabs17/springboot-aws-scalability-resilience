# ADR 0003: Use a two-AZ VPC and security-group-based access

**Status:** Implemented

## Context

The ALB required subnets in two Availability Zones, and RDS needed a private database tier. The deployment avoided a NAT Gateway to reduce ongoing cost.

## Decision

Use a dedicated VPC with two public application subnets and two private database subnets across `eu-west-1a` and `eu-west-1b`. Restrict Product ingress to ALB port 9090, Coupon ingress to Product port 9091 and RDS ingress to both application security groups on port 3306. The public ALB listens on HTTP port 80. Enable public IPv4 assignment for Product instances in launch template version 2 to provide the required outbound connectivity in the no-NAT design.

## Alternatives considered

- Private application subnets with NAT or appropriate VPC endpoints would provide stronger isolation with additional configuration or cost.
- Fixed IP allowlists would be fragile when Product instances are replaced.
- The default VPC would require less setup but provide less explicit network separation.

## Consequences

- Security group references accommodate changing Product instance addresses.
- RDS remains private; public IPv4 assignment does not itself open Product port 9090 to arbitrary clients.
- Public application addresses, permissive outbound rules and plain HTTP are compromises.
- A DB subnet group covering two AZs does not make Single-AZ RDS highly available.

## Validation

The [architecture diagram](../architecture.png) records the deployed topology. Cross-service requests and ALB-routed GET/POST worked. Initial ASG targets were unhealthy when public IPv4 assignment was absent; the version 2 replacement became healthy. This supports an outbound bootstrap connectivity diagnosis, but no per-launch configuration retrieval trace or AZ outage experiment was recorded.

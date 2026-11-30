# ADR 0006: Scale Product behind an Application Load Balancer

**Status:** Implemented

## Context

Clients needed a stable endpoint while Product instances were added, removed or replaced. Manually managing individual server addresses would complicate scaling and recovery.

## Decision

Use an internet-facing ALB and an EC2 Auto Scaling Group spanning the two public subnets. Route traffic to Product on port 9090 and use `GET /productapi/products` with HTTP 200 as the target health check. Keep Coupon on one dedicated EC2 instance to isolate Product scaling. During the elasticity experiment allow one to three Product instances.

## Alternatives considered

- Direct instance addresses would remove the ALB cost but expose clients to changing server addresses.
- Manual replica management would not demonstrate automatic elasticity or replacement.
- Keeping a minimum of two Product instances would provide spare capacity at higher idle cost.

## Consequences

- Product instances can be added and replaced without changing the client endpoint.
- The GET health check exercises the Product API but not the coupon-backed write workflow.
- ALB and ASG incur infrastructure overhead; Coupon and RDS remain shared dependencies.
- Automatic replacement does not guarantee uninterrupted client service.

## Validation

The [scaling activity](../../results/elasticity/asg-activity.png) shows automatic capacity changes. The [replacement activity](../../results/resilience/asg-replacement.png) shows instance recovery following termination. Client failures still occurred.

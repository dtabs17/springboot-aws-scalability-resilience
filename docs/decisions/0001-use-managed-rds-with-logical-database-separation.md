# ADR 0001: Use managed RDS with separate logical databases

**Status:** Implemented

## Context

Both services initially used a shared local database. Product instances needed to be replaceable without losing persistent records, while the investigation needed to keep database costs manageable.

## Decision

Use one private, Single-AZ Amazon RDS MySQL instance with `productdb` and `coupondb`. Give each service a separate database account scoped to its own database. Product obtains coupon information through the Coupon API rather than querying its database.

## Alternatives considered

- A shared logical database would simplify configuration but weaken data ownership boundaries.
- Separate RDS instances would improve infrastructure isolation at additional cost.
- Self-managed MySQL on EC2 would require more database administration.
- Multi-AZ RDS would provide standby failover at additional cost.

## Consequences

- Persistent data is independent of Product EC2 instances.
- Separate database accounts and schemas improve data ownership, but share one physical database service and failure domain.
- Single-AZ RDS does not provide automatic cross-AZ standby failover. Schema-update permissions were granted during setup and could be narrowed afterwards.

## Validation

Both services successfully wrote and retrieved data. A [coupon-backed Product POST](../../results/validation/coupon-backed-post.png) returned HTTP 200 with a discounted price of 290.00 from 300.00. Negative cross-database permission tests and database failover were not recorded.

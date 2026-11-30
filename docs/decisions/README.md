# Architecture Decision Records

These records retrospectively consolidate the engineering decisions made during the AWS investigation in October 2026. They describe the historical deployment, not a currently running environment. The ADR numbering is new and groups related entries from the original engineering register. Implemented does not imply that every possible failure or security scenario was tested.

| ADR | Decision | Status |
| --- | --- | --- |
| 0001 | [Use managed RDS with separate logical databases](0001-use-managed-rds-with-logical-database-separation.md) | Implemented |
| 0002 | [Deploy executable JARs on EC2](0002-deploy-executable-jars-on-ec2.md) | Implemented |
| 0003 | [Use a two-AZ VPC and security-group-based access](0003-use-two-az-network-and-security-groups.md) | Implemented |
| 0004 | [Externalise configuration and use instance roles](0004-externalise-configuration-and-use-instance-roles.md) | Implemented |
| 0005 | [Provision Product instances with a custom AMI](0005-provision-product-instances-with-a-custom-ami.md) | Implemented |
| 0006 | [Scale Product behind an Application Load Balancer](0006-scale-product-behind-an-application-load-balancer.md) | Implemented |
| 0007 | [Use request-based target tracking](0007-use-request-based-target-tracking.md) | Implemented |
| 0008 | [Compare fixed capacity with controlled workloads](0008-compare-fixed-capacity-with-controlled-workloads.md) | Implemented |
| 0009 | [Measure client impact during instance failure](0009-measure-client-impact-during-instance-failure.md) | Implemented |
| 0010 | [Compare planned removal with abrupt failure](0010-compare-planned-removal-with-abrupt-failure.md) | Proposed |

See the [project overview](../../README.md), [load-testing methodology](../../experiments/README.md) and [experimental evidence](../../results/README.md) for additional context.

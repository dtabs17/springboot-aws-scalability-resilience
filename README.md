# Spring Boot AWS Scalability and Resilience

[![Repository validation](https://github.com/dtabs17/springboot-aws-scalability-resilience/actions/workflows/validate.yml/badge.svg?branch=main&event=push)](https://github.com/dtabs17/springboot-aws-scalability-resilience/actions/workflows/validate.yml)

An investigation into how horizontal scaling affects the performance and resilience of a Spring Boot application deployed on AWS.

I used two pre-existing Spring Boot REST services, **Product Service** and **Coupon Service**, as the experimental workload. My work focused on designing and deploying the AWS infrastructure, horizontally scaling Product Service, measuring performance under load and evaluating recovery following an EC2 instance failure.

## Architecture

![AWS architecture used for the scalability and resilience experiments](docs/architecture.png)

- **Product Service:** Spring Boot application running on EC2, behind an Application Load Balancer (ALB) and managed by an Auto Scaling Group (ASG) across two Availability Zones.
- **Coupon Service:** Separate Spring Boot application running on a single EC2 instance, called by Product Service when creating a product with a coupon.
- **Database:** Amazon RDS MySQL, with separate logical `productdb` and `coupondb` databases hosted on one Single-AZ DB instance.
- **Deployment:** Executable Java 17 JARs managed by `systemd`, with a custom AMI and launch template for repeatable Product instance provisioning.
- **Configuration:** AWS Systems Manager Parameter Store and instance IAM roles for externalised Product Service configuration.
- **Networking:** Dedicated VPC with public and private subnets across two Availability Zones and security-group-based access controls.
- **Monitoring and testing:** Amazon CloudWatch and Grafana k6.

## Experiments and Results

See [Load Testing](experiments/README.md) for the reusable k6 script, workload configurations and execution instructions. The [experimental evidence](results/README.md) contains the original screenshots, comparison graphs and transcribed measurement datasets.

### 1. Horizontal Scaling

Grafana k6 was used to generate two-minute, constant-arrival-rate GET workloads through the ALB at five fixed request rates. Each workload was executed with one Product instance and then with two.

| Target RPS | Achieved RPS (1 / 2 instances) | p95 latency, ms (1 / 2 instances) | Dropped iterations (1 / 2 instances) |
| ---: | ---: | ---: | ---: |
| 30 | 30.00 / 29.97 | 44.47 / 49.65 | 0 / 0 |
| 100 | 99.94 / 99.98 | 42.54 / 50.09 | 0 / 0 |
| 200 | 199.96 / 199.96 | 45.20 / 62.88 | 0 / 0 |
| 400 | 399.43 / 399.60 | 55.33 / 34.66 | 57 / 38 |
| 600 | 598.06 / 580.68 | 28.23 / 100.20 | 199 / 1,220 |

At **400 RPS**, two instances reduced p95 latency by approximately **37%**. At lower request rates, there was no clear performance benefit.

![p95 HTTP response time for one and two Product instances](results/horizontal-scaling/p95-latency.png)

All HTTP requests issued during the fixed-capacity tests returned HTTP 200. See the [fixed-capacity measurements](results/horizontal-scaling/fixed-capacity.csv) and [dropped iterations graph](results/horizontal-scaling/dropped-iterations.png) for the complete comparison.

The initial two-instance test at 600 RPS reached k6's configured limit of 300 virtual users (VUs), prompting further investigation.

| Two-instance test at 600 RPS | Maximum VUs | Client network | Achieved RPS | Dropped iterations |
| --- | ---: | --- | ---: | ---: |
| Original test | 300 | Wi-Fi | 580.68 | 1,220 |
| Increased VU limit | 600 | Wi-Fi | 594.17 | 683 |
| Increased VU limit, phone hotspot | 600 | Phone hotspot | 598.91 | 102 |

Dropped iterations are scheduled k6 iterations that could not start, rather than failed HTTP requests.

Changing the VU limit and client network reduced dropped iterations from **1,220 to 102**, although the hotspot test recorded a higher p95 latency of 205.10 ms.

These results demonstrate the influence of load-generation capacity and network conditions on the measurements. They do not establish whether the second Product instance improved or degraded performance at 600 RPS.

### 2. Automatic Scaling

A target-tracking scaling policy was configured using the following settings:

| Configuration | Value |
| --- | --- |
| Scaling metric | `ALBRequestCountPerTarget` |
| Target value | 3,000 requests per target per minute |
| Minimum capacity | 1 instance |
| Maximum capacity | 3 instances |
| Initial desired capacity | 1 instance |
| Instance warmup | 300 seconds |

During a sustained workload of 150 RPS over 12 minutes, the ASG automatically scaled from **one to three Product instances**. Once the workload ended, capacity gradually returned to one instance without manual intervention.

![CloudWatch requests per target and healthy Product targets during automatic scaling](results/elasticity/requests-per-target-and-healthy-hosts.png)

The scaling threshold was selected to demonstrate elasticity rather than represent a production-validated capacity limit. See the [scaling activity history](results/elasticity/asg-activity.png) for the recorded AWS events.

### 3. Controlled Failure and Recovery

With two healthy Product instances serving traffic, one EC2 instance was deliberately terminated during a 15-minute workload of 100 RPS.

The ASG automatically launched a replacement, restoring healthy target capacity within approximately one to two minutes.

| Metric | Result |
| --- | ---: |
| Completed HTTP requests | 89,181 |
| Successful HTTP requests | 88,155 |
| Failed HTTP requests | 1,026 |
| HTTP failure rate | 1.15% |
| Dropped iterations | 820 |
| ALB-generated 5XX responses | 1,026 |

Although automatic instance replacement worked, the failure caused a temporary interruption to client requests.

![Healthy Product targets during deliberate instance termination and recovery](results/resilience/healthy-hosts.png)

The results highlight the distinction between automatic infrastructure recovery and uninterrupted service availability. The [ALB 5XX graph](results/resilience/alb-5xx-errors.png), [target connection errors](results/resilience/target-connection-errors.png) and [k6 output](results/resilience/k6-summary.png) provide supporting evidence.

### Functional validation

A coupon-backed Product POST through the ALB returned HTTP 200, applying a discount to the original product price of 300.00 and returning 290.00. See the [Postman evidence](results/validation/coupon-backed-post.png). This was a functional integration check, not a load test of Coupon Service.

## Engineering Decisions

See the [Architecture Decision Records](docs/decisions/README.md) for the context, alternatives, consequences and validation behind the main engineering decisions.

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| Executable JAR deployment instead of Docker | Reduced deployment complexity for the EC2-focused investigation. | Less portable runtime packaging and greater reliance on instance configuration. |
| Separate logical databases | Established clearer data ownership between services. | Both databases still share the same underlying RDS instance. |
| Dedicated database accounts | Scoped each application's database permissions to its own logical database. | Additional credential and permission management. |
| Custom AMI and launch template | Improved consistency and repeatability of Product instance provisioning. | Application and runtime updates require image maintenance. |
| Parameter Store and IAM roles | Externalised runtime configuration without embedding credentials in the reusable AMI. | Introduced configuration retrieval and network dependencies during startup. |
| Request-based Auto Scaling | Allowed scaling to respond to request volume despite relatively low observed CPU utilisation. | The target value requires further validation before production use. |
| Single-AZ RDS and one Coupon instance | Reduced infrastructure costs and isolated the Product scaling investigation. | Retained shared dependencies and single points of failure. |
| Security-group-based access controls | Restricted communication between infrastructure components without relying on fixed Product instance IP addresses. | Requires careful management of network access rules. |

## Limitations

- Fixed-capacity load tests were short, and most test conditions were executed only once.
- Client network conditions varied between experiments, limiting the reliability of higher-load comparisons.
- GET workloads did not exercise coupon-backed product creation under load.
- Coupon Service and Single-AZ RDS remain potential single points of failure in the architecture.
- Availability Zone failure and database failover were not tested.
- Public IPv4 assignment and unencrypted HTTP were deployment compromises. A production environment would require stronger network isolation and HTTPS.

The results demonstrate observed system behaviour under specific experimental conditions rather than establish production capacity limits.

## Future Improvements

- Compare graceful instance removal with abrupt EC2 termination.
- Investigate ALB health detection, traffic routing and connection draining to reduce client-facing errors during instance failure.
- Repeat load tests using a dedicated load generator and consistent network conditions.
- Evaluate Coupon Service redundancy and Multi-AZ RDS deployment.
- Introduce private application networking and HTTPS.
- Define AWS infrastructure using infrastructure as code to support repeatable deployments.

## Repository Validation

[GitHub Actions](https://github.com/dtabs17/springboot-aws-scalability-resilience/actions/workflows/validate.yml) checks local documentation links, CSV structure and request-count consistency, and runs the k6 workload against a local HTTP stub on pushes and pull requests to `main`. These checks do not reproduce the AWS experiments or validate cloud infrastructure performance.

To run the checks locally, install Python 3.9 or later and [k6](https://grafana.com/docs/k6/latest/set-up/install-k6/), then run from the repository root:

```sh
python scripts/check_repository.py
python tests/smoke_test.py
```

Use `python3` if that is how Python is installed on your system.

## Repository Structure

```text
.
├── .github/
├── docs/
│   ├── architecture.png
│   └── decisions/
├── experiments/
│   ├── k6/
│   │   └── product-get.js
│   └── README.md
├── results/
│   ├── horizontal-scaling/
│   ├── elasticity/
│   ├── resilience/
│   ├── validation/
│   └── README.md
├── scripts/
├── tests/
└── README.md
```

This repository focuses on the cloud infrastructure, engineering decisions, experimental methodology and measured results. The underlying application source code is outside its scope.

## Deployment Status

The AWS infrastructure was provisioned and configured manually during the investigation and has since been decommissioned.

The repository serves as a record of the architecture and experimental findings rather than an automated deployment solution.

## Author

David Adebanwo

# Experimental Results and Evidence

The results below were recorded during the AWS investigation on 19 and 20 October 2026. All load tests used the Product GET endpoint through the ALB. The [experiment instructions](../experiments/README.md) describe how to repeat the workloads against an equivalent deployment.

## Data provenance

- CSV files are transcriptions of recorded experiment summaries and terminal output, not original k6 JSON exports or per-request measurements. Values retain the precision available in the records.
- Graphs and screenshots are original investigation assets. Browser and AWS account headers, and the local command path in the k6 screenshot, have been cropped where necessary for publication. The displayed measurements and event descriptions have not been altered.
- The 600 RPS initial two-instance run appears in both comparison datasets so the retests have a reference point. It is not an additional run.
- The original AWS environment has been decommissioned. These are historical observations, not live metrics or production capacity benchmarks.

## Horizontal scaling

The ASG was held at one instance and then two. Each configuration received the same five target request rates for two minutes per run. All issued HTTP requests returned 200; dropped iterations were not sent.

| File | Evidence |
| --- | --- |
| [Fixed-capacity results](horizontal-scaling/fixed-capacity.csv) | Ten recorded runs, with achieved throughput, mean and p95 HTTP latency, failed requests and dropped iterations. |
| [600 RPS retests](horizontal-scaling/600-rps-retests.csv) | Initial two-instance run and two diagnostic retests with different VU limits and client network. |
| [p95 latency graph](horizontal-scaling/p95-latency.png) | Comparison across the five offered request rates. |
| [Dropped iterations graph](horizontal-scaling/dropped-iterations.png) | Scheduled iterations that could not start at each request rate. |

At 400 RPS, p95 fell from 55.33 to 34.66 ms with two instances. The 600 RPS measurements are inconclusive because the load generator reached its VU limit and client network conditions changed. The graphs represent the initial fixed-capacity comparison, not the subsequent retests.

## Elasticity

A 150 RPS workload ran for 12 minutes. The request-based scaling policy used a target of 3,000 ALB requests per target per minute and a 300-second warmup. Healthy capacity increased from one to three and later returned to one.

| File | Evidence |
| --- | --- |
| [Workload summary](elasticity/summary.csv) | Achieved throughput, HTTP checks, latency, drops and observed capacity. |
| [Scaling policy](elasticity/scaling-policy.png) | Configured target tracking and warmup. |
| [CloudWatch metrics](elasticity/requests-per-target-and-healthy-hosts.png) | Requests per target and healthy host count during scale-out and scale-in. |
| [ASG activity](elasticity/asg-activity.png) | Policy-triggered launches and subsequent scale-in events. |

The workload completed 107,888 HTTP requests with no HTTP failures and 113 dropped iterations. One-minute metric periods do not establish an exact launch-to-ready time, and the configured warmup was not measured startup latency.

## Resilience

With capacity fixed at two, a 100 RPS workload ran for 15 minutes while one Product EC2 instance was deliberately terminated. All times shown in AWS screenshots use Irish local time for the test date (UTC+01:00 on 20 October 2026), unless the activity text explicitly shows UTC.

| File | Evidence |
| --- | --- |
| [Workload summary](resilience/summary.csv) | Recorded client results and ALB-generated error count. |
| [Healthy targets](resilience/healthy-hosts.png) | Healthy target count changed from two to one and returned to two. |
| [ASG replacement](resilience/asg-replacement.png) | Replacement launch following the terminated instance's health event. |
| [k6 summary](resilience/k6-summary.png) | Original check counts, HTTP durations and dropped iterations. |
| [k6 completion](resilience/k6-completion.png) | Run completion and execution statistics from the same test. |
| [ALB 5XX responses](resilience/alb-5xx-errors.png) | 1,026 ALB-generated 5XX responses around the failure. |
| [Target connection errors](resilience/target-connection-errors.png) | Approximately 1,020 connection errors around the same time. |

Healthy capacity recovered in approximately one to two minutes, but 1,026 of 89,181 issued requests failed (1.15%). The matching k6 and ALB error counts support the diagnosis of a temporary interruption. Aggregated counters do not establish a per-request mapping or the precise duration of client-facing disruption. The 820 dropped iterations are separate from HTTP failures.

## Functional validation

[Coupon-backed Product POST](validation/coupon-backed-post.png) shows an HTTP 200 response through the ALB, with a product price of 300.00 reduced to 290.00 using a coupon. This validates the inter-service workflow separately from the GET load tests. It does not demonstrate Coupon Service resilience under load.

## Interpretation limits

The fixed-capacity conditions were generally run once, with short durations and inconsistent client network conditions. The GET workloads did not exercise the Coupon API. Neither an Availability Zone outage nor RDS failover was tested. The evidence supports conditional performance improvements, automatic scaling and instance replacement, but not uninterrupted availability or a definitive capacity limit.

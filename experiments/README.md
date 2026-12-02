# Load Testing

The k6 script generates a constant-arrival-rate workload against `GET /productapi/products`, with one request and an HTTP 200 check per iteration. It is adapted from the script used in the original AWS experiments. The workload settings are now configurable through environment variables rather than source edits.

## Prerequisites

- [Grafana k6](https://grafana.com/docs/k6/latest/set-up/install-k6/)
- A reachable deployment of Product Service with the expected endpoint and test data.
- Permission to generate the intended load against the target environment.

The original AWS environment has been decommissioned. These instructions describe how to repeat the workloads against an equivalent deployment; they do not provision infrastructure.

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `BASE_URL` | Required | HTTP or HTTPS origin of the Product ALB, without the API path. |
| `RATE` | 30 | Target iterations per second (one GET per iteration). |
| `DURATION` | `2m` | Workload duration, excluding graceful stop. |
| `PRE_ALLOCATED_VUS` | 100 | Virtual users allocated before the test starts. |
| `MAX_VUS` | 300 | Maximum virtual users available during the run. |

Run the following PowerShell commands from the repository root, replacing the example origin with an authorised test endpoint.

```powershell
$baseUrl = 'http://your-test-alb.example.com'
New-Item -ItemType Directory -Force local-results | Out-Null
k6 run -e "BASE_URL=$baseUrl" -e RATE=1 -e DURATION=10s -e PRE_ALLOCATED_VUS=2 -e MAX_VUS=5 experiments/k6/product-get.js
```

This optional smoke test verifies endpoint reachability at a low request rate before running the historical workloads.

## Experiment workloads

| Experiment | Rate (iterations/s) | Duration | Preallocated VUs | Max VUs |
| --- | ---: | --- | ---: | ---: |
| Fixed capacity (one and two Product instances) | 30, 100, 200, 400, 600 | 2m | 100 | 300 |
| Two-instance 600 RPS retests | 600 | 2m | 300 | 600 |
| Automatic scaling | 150 | 12m | 100 | 300 |
| Controlled failure | 100 | 15m | 100 | 300 |

### Fixed-capacity comparison

Set ASG minimum, desired and maximum capacity to one and wait for one healthy ALB target. Run each rate separately, then repeat with capacity fixed at two and two healthy targets. Keep the application, dataset, endpoint and client network consistent. Allow the system to settle between runs.

```powershell
k6 run -e "BASE_URL=$baseUrl" -e RATE=400 -e DURATION=2m -e PRE_ALLOCATED_VUS=100 -e MAX_VUS=300 --summary-export=local-results/one-instance-400rps.json experiments/k6/product-get.js
```

Change `RATE` and the output filename for each test. For the 600 RPS retests, use `PRE_ALLOCATED_VUS=300` and `MAX_VUS=600`. Record the network and VU settings with the results.

### Automatic scaling

Start with one healthy Product instance and ASG minimum/desired/maximum capacities of 1/1/3. The historical target-tracking policy used 3,000 ALB requests per target per minute and a 300-second warmup. Observe healthy targets, requests per target and ASG activity during the test and after traffic stops.

```powershell
k6 run -e "BASE_URL=$baseUrl" -e RATE=150 -e DURATION=12m -e PRE_ALLOCATED_VUS=100 -e MAX_VUS=300 --summary-export=local-results/elasticity-150rps.json experiments/k6/product-get.js
```

### Controlled failure and recovery

Use a disposable test environment with ASG capacity fixed at two and two healthy targets. Start the workload, then deliberately terminate one Product instance while requests are flowing. Record the failure time, healthy target count, replacement activity, ALB-generated 5XX responses and target connection errors. Do not perform this test against production infrastructure.

```powershell
k6 run -e "BASE_URL=$baseUrl" -e RATE=100 -e DURATION=15m -e PRE_ALLOCATED_VUS=100 -e MAX_VUS=300 --summary-export=local-results/resilience-100rps.json experiments/k6/product-get.js
```

The script generates traffic only; AWS capacity changes and the controlled termination are performed separately.

## Interpreting results

Record achieved throughput, mean and p95 HTTP latency, failed requests, dropped iterations, and relevant CloudWatch metrics. Dropped iterations are scheduled iterations that could not start, not failed HTTP requests. The script retains the original HTTP 200 check without adding pass/fail thresholds that would change the experiment's acceptance criteria. A check failure alone does not make k6 exit with a non-zero status.

The examples retain `--summary-export` to match the original JSON summary workflow; Grafana now recommends `handleSummary()` for new custom summary exports. Save newly generated results in `local-results/`, which Git ignores, and keep them separate from the historical evidence.

See the [project findings](../README.md#experiments-and-results) for the observed results and limitations. The historical runs are not production capacity benchmarks.

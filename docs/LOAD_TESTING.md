# Load testing with Locust

Locust simulates concurrent virtual users and reports request throughput,
response-time percentiles, and failures. The starter scenario exercises only
the API root and database/Redis health endpoints; it does not create or modify
business data and does not require login credentials.

## Prerequisites

- Start the local Docker Compose stack and wait until the API is healthy.
- Install project dependencies in your active virtual environment:

  ```bash
  python3 -m pip install -r requirements.txt
  ```

- Confirm the API responds:

  ```bash
  curl http://localhost:8000/
  curl http://localhost:8000/health/database
  curl http://localhost:8000/health/redis
  ```

## Start the Locust web UI

From the repository root:

```bash
locust -f locustfile.py --host http://localhost:8000
```

Open http://localhost:8089. Start with **5 users** and a **spawn rate of 1
user/second**, and run for about **1 minute**. Review failures and response
times before increasing the load.

## Run headlessly

The same conservative baseline can run without the web UI:

```bash
locust -f locustfile.py \
  --host http://localhost:8000 \
  --users 5 \
  --spawn-rate 1 \
  --run-time 1m \
  --headless
```

## Reading the results

- **Requests/s:** completed requests per second.
- **Failures:** requests that returned an error or could not complete.
- **Median / p95 / p99:** typical and slower-tail response times.
- **Response-time chart:** shows whether latency rises as users increase.

Record the user count, spawn rate, duration, and results so later runs can be
compared consistently. Check the API logs and Grafana/Prometheus metrics when
failures or latency spikes appear.

## Safety

Run load tests only against a system you own or have explicit permission to
test. Start with low concurrency on local/staging environments. Do not point
Locust at production or increase traffic aggressively without an approved
capacity-test window and monitoring. The starter scenarios call health checks,
which exercise database and Redis connectivity; they are not a full workload
for authenticated gym, member, or membership operations.

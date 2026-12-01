"""Conservative baseline load scenarios for the local Gym Management API.

Run with: locust -f locustfile.py --host http://localhost:8000
"""

from locust import HttpUser, between, task


class GymManagementUser(HttpUser):
    """Simulate a visitor checking API and dependency health."""

    wait_time = between(1, 3)

    @task(5)
    def read_api_root(self):
        self.client.get("/", name="GET /")

    @task(2)
    def check_database_health(self):
        self.client.get("/health/database", name="GET /health/database")

    @task(1)
    def check_redis_health(self):
        self.client.get("/health/redis", name="GET /health/redis")

from locust import HttpUser, task, between
import os


class BookingUser(HttpUser):

    wait_time = between(1, 3)

    def on_start(self):
        self.client.headers.update({
            "Authorization":
                f"Bearer {os.environ['TEST_TOKEN']}"
        })

    @task(3)
    def get_venues(self):
        self.client.get("/api/venue/")

    @task(2)
    def get_events(self):
        self.client.get("/api/venue/1/events")

    @task(1)
    def get_bookings(self):
        self.client.get("/api/bookings")
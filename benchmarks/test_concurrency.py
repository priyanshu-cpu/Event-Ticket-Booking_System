import asyncio
import httpx
import os
import time
from collections import Counter

BASE_URL = "http://127.0.0.1:8000"

TOKEN = os.environ["TEST_TOKEN"]
TOTAL_REQUESTS = int(os.getenv("REQUEST_COUNT", "100"))

HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}

PAYLOAD = {
    "event_id": 4,
    "seat_id": 19,
    "status": "held"
}


async def book_seat(client, start_event):
    await start_event.wait()

    try:
        response = await client.post(
            "/api/bookings",
            json=PAYLOAD
        )

        if response.status_code not in (200, 201, 409):
            print("Status:", response.status_code)
            print("Response:", response.text)

        return response.status_code

    except httpx.RequestError as exc:
        print("Request error:", str(exc))
        return type(exc).__name__
    

async def main():
    start_event = asyncio.Event()

    limits = httpx.Limits(
        max_connections=TOTAL_REQUESTS,
        max_keepalive_connections=TOTAL_REQUESTS
    )

    async with httpx.AsyncClient(
        base_url=BASE_URL,
        headers=HEADERS,
        limits=limits,
        timeout=60
    ) as client:

        tasks = [
            asyncio.create_task(
                book_seat(client, start_event)
            )
            for _ in range(TOTAL_REQUESTS)
        ]

        await asyncio.sleep(0)

        start = time.perf_counter()
        start_event.set()

        results = await asyncio.gather(*tasks)

        duration = time.perf_counter() - start

    counts = Counter(results)

    successful = counts[200] + counts[201]
    conflicts = counts[409]

    print("Total requests:", TOTAL_REQUESTS)
    print("Successful bookings:", successful)
    print("Booking conflicts:", conflicts)
    print("Response counts:", dict(counts))
    print("Execution time:", round(duration, 2))

    assert successful == 1
    assert conflicts == TOTAL_REQUESTS - 1

    print("Concurrency test passed!")


if __name__ == "__main__":
    asyncio.run(main())
# Generate baseline order traffic before injecting an incident.
import time
import httpx

URL = "http://localhost:8001/orders"
PAYLOAD = {"customer_id":"CUS-001","sku":"LAPTOP-001","quantity":1,"amount":1200.0}

def main():
    with httpx.Client(timeout=8) as client:
        for index in range(30):
            try:
                response = client.post(URL, json=PAYLOAD)
                print(index + 1, response.status_code, response.text[:160])
            except httpx.HTTPError as exc:
                print(index + 1, "ERROR", str(exc))
            time.sleep(1)

if __name__ == "__main__":
    main()

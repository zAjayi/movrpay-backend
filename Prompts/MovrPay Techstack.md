# **Tech Stack & Backend Architecture Documentation: MovrPay**

---

## **1\. Overview**

MovrPay is built as a **high-concurrency, type-safe, and asynchronous** financial platform. The chosen stack—centered around **Python (FastAPI)** and **PostgreSQL**—is designed to handle the specific rigors of fintech: strict data integrity (ACID), rapid API response times, and the ability to process heavy background tasks (like bulk payroll) without locking the main execution thread.

### **Key Design Principles:**

* **Asynchronicity:** Non-blocking I/O for high throughput.  
* **Idempotency:** Ensuring payment actions are never duplicated.  
* **Security by Design:** Layered authentication and PII encryption.  
* **Observability:** Structured JSON logging for auditability.

---

## **2\. Architecture Design: The Modular Monolith**

For the initial scaling phase of MovrPay, we have adopted a **Modular Monolith** architecture.

* **Why not Microservices yet?** Avoids unnecessary network latency and distributed transaction complexity (Sagas) while the team is small.  
* **The Structure:** Code is organized by domain (e.g., `/payments`, `/auth`, `/payroll`). Each module is self-contained with its own service layer and models, allowing for an easy transition to microservices if specific modules (like Payments) need independent scaling later.

---

## **3\. Backend Framework: FastAPI**

FastAPI is our core engine because it leverages Python's modern `async/await` syntax and provides automatic OpenAPI (Swagger) documentation.

* **Performance:** Comparable to Node.js and Go in many I/O-bound benchmarks.  
* **Dependency Injection:** We use FastAPI’s `Depends` for managing database sessions and authentication, ensuring clean, testable code.  
* **Type Safety:** Uses Python type hints to catch errors before they hit production.

---

## **4\. Server Layer: Uvicorn**

**Uvicorn** serves as our ASGI (Asynchronous Server Gateway Interface) server.

* **Production Setup:** We deploy Uvicorn behind **Gunicorn** using the `uvicorn.workers.UvicornWorker` class. This provides a process manager (Gunicorn) to handle worker heartbeats and restarts, while Uvicorn handles the async execution.

---

## **5\. Background Jobs: Celery**

Fintech operations often involve tasks that take longer than a standard HTTP request/response cycle.

* **Broker:** **Redis** (for speed) or **RabbitMQ** (for high-durability message delivery).  
* **Use Cases:**  
  * **Payment Settlement:** Polling Kora/Webhooks for transaction finality.  
  * **Bulk Payroll:** Processing 500+ transfers in a loop without timing out the API.  
  * **PDF Invoicing:** Heavy CPU task of generating and uploading files to S3.  
* **Retry Logic:** Exponential backoff for failed external API calls.

---

## **6\. Database Design: PostgreSQL**

PostgreSQL is the industry standard for financial ledgers due to its robust **ACID compliance**.

* **Transaction Integrity:** We use explicit database transactions to ensure that if a "wallet debit" succeeds, the "ledger entry" and "receiver credit" must also succeed, or the entire operation rolls back.  
* **Constraints:** Strict use of foreign keys and unique constraints to prevent "Ghost" accounts or duplicate transactions.

---

## **7\. ORM: SQLAlchemy (Async)**

We utilize **SQLAlchemy 2.0** with the `ext.asyncio` extension.

* **Pattern:** We recommend the **Repository Pattern**. This abstracts the database logic away from the FastAPI routes, making the code cleaner and easier to unit test.  
* **Example Flow:**  
  1. Route receives request.  
  2. Service layer validates business logic.  
  3. Repository layer executes async SQL via SQLAlchemy.

---

## **8\. Database Migrations: Alembic**

Alembic handles our schema evolution.

* **Workflow:** Every change to a SQLAlchemy model requires an `alembic revision --autogenerate`.  
* **Safety:** Migrations are checked into version control and run as part of the CI/CD pipeline before the new code is deployed.

---

## **9\. Authentication & Security**

* **JWT Strategy:** \* **Access Tokens:** Short-lived (15 mins) for API authorization.  
  * **Refresh Tokens:** Long-lived (7 days), stored in the database to allow for session revocation.  
* **RBAC:** Role-Based Access Control implemented via FastAPI dependencies (e.g., `current_user.is_admin`).  
* **Hashing:** Argon2 or BCrypt for secure password storage.

---

## **10\. Data Validation: Pydantic**

Pydantic V2 is used for all Request (Inbound) and Response (Outbound) schemas.

* **The Contract:** It ensures that if the frontend sends an invalid "amount" (e.g., a string instead of a float), the API rejects it with a clear 422 error before it ever touches the business logic.

---

## **11\. Infrastructure: Docker**

We containerize the entire environment for parity across Dev, Staging, and Prod.

* **Services defined in `docker-compose.yml`:**  
  * `api`: FastAPI application.  
  * `worker`: Celery worker instance.  
  * `beat`: Celery Beat for scheduled tasks (Payroll).  
  * `db`: PostgreSQL 15+.  
  * `redis`: Message broker and cache.

---

## **12\. Logging & Monitoring**

We use **Structured Logging** (via `structlog`).

* **Format:** Logs are output as JSON strings.  
* **Benefit:** This makes logs easily searchable in tools like ELK (Elasticsearch, Logstash, Kibana) or AWS CloudWatch.  
* **Auditability:** Every transaction log includes a `correlation_id` to track a request from the API entry point to the background worker.

---

## **13\. API Design Standards**

* **Versioning:** Prefix all routes with `/api/v1/`.

**Responses:** Standardized JSON structure:  
JSON  
{  
  "status": "success",  
  "data": { ... },  
  "message": "Transaction initiated"  
}

* 

---

## **14\. Scalability & Reliability**

* **Horizontal Scaling:** Since FastAPI is stateless, we can spin up multiple `api` containers behind a Load Balancer (Nginx/AWS ALB).  
* **Idempotency Keys:** Every payment request must include an `X-Idempotency-Key` header. If the same key is sent twice, the server returns the cached result of the first request instead of processing it again.

---

## **15\. Development Workflow**

1. **Local:** `docker-compose up`.  
2. **Linting:** `ruff` for extremely fast linting and formatting.  
3. **Testing:** `pytest` with `httpx` for async API testing.  
4. **Deployment:** GitHub Actions builds the Docker image, pushes to a Registry, and triggers a rolling update on the server.
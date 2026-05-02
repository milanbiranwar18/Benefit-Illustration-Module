# Benefit Illustration Module

This project implements a backend system and a modern React frontend for generating insurance benefit illustrations.

## Architecture & Tech Stack

### Backend
- **Framework:** Django & Django REST Framework (DRF)
- **Architecture:** Layered (API Views → Pure Python Engine → Repositories for Data Access)
- **Database:** PostgreSQL
- **Testing:** Django `TestCase`
- **Authentication:** JWT (JSON Web Tokens) via `djangorestframework-simplejwt`

### Frontend
- **Framework:** React + Vite
- **Routing:** React Router DOM
- **Forms:** React Hook Form
- **API Calls:** Axios

## Setup Instructions

### 1. Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create your .env file
cp .env.example .env

# Generate a secure Fernet key and add it to your .env file:
python -c "from cryptography.fernet import Fernet; print('ENCRYPTION_KEY=' + Fernet.generate_key().decode())"
```

**Database setup:**
Ensure you have a PostgreSQL database running, then update the `.env` file with your DB credentials (`DB_NAME`, `DB_USER`, `DB_PASSWORD`).

```bash
# Run migrations
python manage.py makemigrations authentication calculations
python manage.py migrate

# Run unit tests
python manage.py test apps.calculations

# Start the server
python manage.py runserver
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Functional Implementation Details

### Security & Data Protection
- **PII Encryption at Rest:** Customer-sensitive fields (Name, DOB, Mobile) are encrypted using symmetric Fernet encryption before being saved to the database. They are decrypted only when requested by the authenticated user.
- **Stateless Auth:** Uses short-lived JWT access tokens and rotatable refresh tokens.
- **Environment Secrets:** All secrets (Secret Key, DB Credentials, Encryption Keys) are managed securely via `.env`.

### Calculation Engine
- Located in `apps/calculations/engine.py`.
- **Completely deterministic** and decoupled from the Django ORM/API transport layer.
- Age is accurately calculated based on **Age Completed Birthday (ACB)**.
- Input validations (e.g. minimum age, sum assured multiples) are securely applied in the DRF Serializers.

---

## Scalability & Performance Strategy (Bulk Processing)

While this application currently handles single-request HTTP processing synchronously, it is architected to scale for massive bulk workloads (millions of records).

If we were to implement bulk processing, the system would scale as follows:

1. **Asynchronous Processing (Queues & Workers):**
   - The user uploads a massive CSV. The API immediately returns an `HTTP 202 Accepted` and offloads the file to cloud storage (e.g., S3).
   - A task is placed into a message broker like **RabbitMQ** or **Redis**.
   - A cluster of **Celery workers** picks up the task. Because our `BenefitIllustrationEngine` is pure Python and isolated from the API, it can be executed safely by hundreds of horizontal workers simultaneously.

2. **Batch Processing vs Streaming:**
   - Instead of processing the file row-by-row synchronously, the worker streams the file using generators to keep memory overhead low.
   - Database writes are batched using `bulk_create` (as demonstrated in the single request implementation) to optimize DB I/O.

3. **Database Optimization:**
   - **Indexing:** Indexes are placed on `user_id` and `created_at` in the `IllustrationRequest` table for fast querying.
   - **Horizontal Scaling:** Read-heavy workloads (like users checking their dashboard) can be routed to read-replicas, while heavy calculation results are bulk-written to a master database.

4. **Idempotency & Retry Handling:**
   - Task IDs would ensure idempotency. If a Celery worker dies mid-calculation, the queue can retry the task without duplicating results in the database.
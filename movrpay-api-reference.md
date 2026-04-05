# MovrPay API Reference

This document provides a complete reference for all implemented frontend-facing REST API endpoints for the MovrPay application.

## Base URL
All requests are structured around the root endpoint URL `http://<your-backend-host>:<port>`

---

## Authentication Endpoints (`/auth`)

### 1. Register a New User
- **Endpoint**: `POST /auth/register`
- **Description**: Registers a new user account.
- **Request Body** (JSON):
  ```json
  {
    "email": "user@example.com",
    "password": "securepassword",
    "phone_number": "08012345678",
    "business_name": "My Business"
  }
  ```
- **Response** (201 Created): Returns the registered `User` object (excluding sensitive data like password hash).

### 2. Login
- **Endpoint**: `POST /auth/login`
- **Description**: Authenticates a user and returns an access and refresh token pair.
- **Request Format**: `application/x-www-form-urlencoded`
- **Request Body**:
  - `username` (use email here)
  - `password`
- **Response** (200 OK):
  ```json
  {
    "access_token": "eyJhbG...",
    "refresh_token": "eyJhbG...",
    "token_type": "bearer"
  }
  ```

### 3. Refresh Token
- **Endpoint**: `POST /auth/refresh`
- **Description**: Obtains a new set of tokens using a valid refresh token.
- **Query Parameter**:
  - `refresh_token` (string, required)
- **Response** (200 OK): Returns a new `access_token` and `refresh_token`.

---

## Invoices Endpoints (`/invoices`)
*Note: All endpoints require a valid Bearer token.*

### 1. Create Invoice
- **Endpoint**: `POST /invoices/invoices/`
- **Description**: Creates a new invoice for a customer.
- **Request Body** (JSON): Expects `InvoiceCreate` payload. 
- **Response** (200 OK): Returns the fully created `InvoiceResponse` object.

### 2. Get All Invoices
- **Endpoint**: `GET /invoices/invoices/`
- **Description**: Retrieves a paginated list of all invoices belonging to the current business/user.
- **Query Parameters**:
  - `skip` (integer, default: 0)
  - `limit` (integer, default: 20)
- **Response** (200 OK): Array of `InvoiceResponse` objects.

### 3. Get an Invoice by ID
- **Endpoint**: `GET /invoices/invoices/{invoice_id}`
- **Description**: Retrieves specific details of a single invoice by its UUID.
- **Path Parameter**:
  - `invoice_id` (UUID, required)
- **Response** (200 OK): Returns the matching `InvoiceResponse` object.

---

## Payments Endpoints (`/payments`)

### 1. Fund Wallet (Init Transaction)
- **Endpoint**: `POST /payments/fund`
- **Description**: Initializes a transaction to fund the user's wallet via Paystack.
- **Request Body** (JSON):
  ```json
  {
    "email": "user@example.com",
    "amount": 5000.0,
    "currency": "NGN"
  }
  ```
- **Response** (200 OK): Returns `message` and `data` (which includes Paystack checkout URL and access code).

### 2. Verify Transaction
- **Endpoint**: `POST /payments/verify`
- **Description**: Verifies the status of a Paystack transaction after user payment.
- **Request Body** (JSON):
  ```json
  {
    "reference": "paystack-transaction-reference"
  }
  ```
- **Response** (200 OK): Full transaction verification status and success details.

---

## Payouts Endpoints (`/payouts`)
*Note: Depending on implementation, you might need a valid Bearer token for these endpoints too.*

### 1. Create a Payout
- **Endpoint**: `POST /payouts/`
- **Description**: Initiates a bank transfer payout to a recipient via Paystack.
- **Request Body** (JSON):
  ```json
  {
    "recipient_name": "John Doe",
    "recipient_account_number": "0001234567",
    "recipient_bank_code": "058",
    "recipient_email": "john@example.com",
    "amount": 10000.50,
    "currency": "NGN",
    "narration": "Monthly Salary"
  }
  ```
- **Response** (200 OK): Returns the database `Payout` record containing Paystack transfer reference and processing status.

### 2. List Payouts
- **Endpoint**: `GET /payouts/`
- **Description**: Retrieves all recorded payouts.
- **Response** (200 OK): Array of `PayoutResponse` objects.

---

## Transactions & Wallet Endpoints (`/transactions`)
*Note: All endpoints require a valid Bearer token.*

### 1. Get Wallet Balance
- **Endpoint**: `GET /transactions/wallet`
- **Description**: Retrieves the current authenticated user's digital wallet. If none exists, one is automatically created.
- **Response** (200 OK): Returns `WalletResponse` object containing the balance, currency code, and wallet status.

### 2. Get Transaction History
- **Endpoint**: `GET /transactions/`
- **Description**: Retrieves paginated transaction history attached to the user's wallet.
- **Query Parameters**:
  - `skip` (integer, default: 0)
  - `limit` (integer, default: 50, max: 100)
- **Response** (200 OK): Array of `TransactionResponse` objects.

---

## Audit Logs Endpoints (`/audit-logs`)
*Note: All endpoints require a valid Bearer token.*

### 1. Get My Audit Logs
- **Endpoint**: `GET /audit-logs/me`
- **Description**: Retrieve the activity log related strictly to the current authenticated user.
- **Query Parameters**:
  - `skip` (integer, default: 0)
  - `limit` (integer, default: 50, max: 100)
- **Response** (200 OK): Array of user's `AuditLogResponse` objects.

### 2. Get All System Audit Logs (Admin Only)
- **Endpoint**: `GET /audit-logs/`
- **Description**: Retrieves paginated audit logs for the whole system. Restricted to Admin users.
- **Query Parameters**:
  - `skip` (integer, default: 0)
  - `limit` (integer, default: 50, max: 100)
- **Response** (200 OK): Array of overall `AuditLogResponse` objects. If non-admin requests, returns 403 Forbidden.

---

## Webhooks (`/webhooks`)

### 1. Paystack Webhook Receptor
- **Endpoint**: `POST /webhooks/paystack`
- **Description**: Receives verified webhooks from Paystack to handle asynchronous payment success/failure statuses in the background. Requires `x_paystack_signature` header matching payload.
- **Response**: `{"status": "success"}` on valid verified events.

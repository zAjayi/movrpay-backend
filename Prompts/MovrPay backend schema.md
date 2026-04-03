# **Backend Schema & Database Architecture Documentation: MovrPay**

---

## **1\. Overview**

The **MovrPay** database architecture is designed with a **"Ledger-First"** mentality. In fintech, the database isn't just a storage bin; it is the ultimate source of truth for financial integrity.

### **Design Principles:**

* **Financial Accuracy:** All monetary values use NUMERIC(20, 4\) to prevent rounding errors associated with floating-point math.  
* **Double-Entry Principles:** Every movement of money is recorded as a transaction that affects balances in a strictly atomic fashion.  
* **Auditability:** Every change to sensitive data (KYC, Balances, Roles) is captured in an immutable audit\_logs table with JSONB diffs.  
* **Scalability:** High-volume tables like transactions and audit\_logs are designed with partitioning and indexing strategies to handle millions of rows without performance degradation.

---

## **2\. Core Entities & Relationships (Textual ERD)**

* **Users & Auth:** Users (1) ↔ (M) Wallets | Users (1) ↔ (M) RefreshTokens  
* **Financials:** Wallets (1) ↔ (M) Transactions | Wallets (1) ↔ (1) Currencies  
* **Invoicing:** Business (User) (1) ↔ (M) Invoices ↔ (M) InvoiceItems | Invoices (1) ↔ (1) Customers  
* **Payroll:** Business (1) ↔ (M) Payrolls ↔ (M) PayrollItems ↔ (1) Employees

---

## **3\. Table Definitions**

### **🔐 Authentication & Identity**

#### **Table: users**

| Column | Type | Constraints | Default |
| :---- | :---- | :---- | :---- |
| id | UUID | PK | gen\_random\_uuid() |
| email | VARCHAR(255) | UNIQUE, NOT NULL |  |
| password\_hash | TEXT | NOT NULL |  |
| phone\_number | VARCHAR(20) | UNIQUE |  |
| kyc\_level | INT | NOT NULL (0, 1, 2, 3\) | 0 |
| is\_active | BOOLEAN | NOT NULL | true |
| created\_at | TIMESTAMPTZ | NOT NULL | NOW() |
| deleted\_at | TIMESTAMPTZ |  | NULL (Soft delete) |

#### **Table: roles & user\_roles**

* Standard RBAC implementation linking users to specific permissions (Admin, Business, Individual).

---

### **💰 Wallet & Payments**

#### **Table: currencies**

| Column | Type | Constraints | Note |
| :---- | :---- | :---- | :---- |
| code | VARCHAR(3) | PK (e.g., 'NGN') | ISO 4217 Code |
| name | VARCHAR(50) | NOT NULL | e.g., 'Nigerian Naira' |
| symbol | VARCHAR(5) | NOT NULL | e.g., '₦' |

#### **Table: wallets**

| Column | Type | Constraints | Note |
| :---- | :---- | :---- | :---- |
| id | UUID | PK |  |
| user\_id | UUID | FK (users.id), NOT NULL |  |
| currency\_code | VARCHAR(3) | FK (currencies.code) |  |
| balance | NUMERIC(20, 4\) | NOT NULL | **Check: balance \>= 0** |
| locked\_balance | NUMERIC(20, 4\) | NOT NULL | For pending payouts |

#### **Table: transactions**

| Column | Type | Constraints | Note |
| :---- | :---- | :---- | :---- |
| id | UUID | PK |  |
| wallet\_id | UUID | FK (wallets.id) | Wallet affected |
| amount | NUMERIC(20, 4\) | NOT NULL | Positive (Credit), Negative (Debit) |
| type | VARCHAR(20) | NOT NULL | P2P, PAYROLL, INVOICE, FUNDING |
| status | VARCHAR(20) | NOT NULL | PENDING, SUCCESS, FAILED |
| idempotency\_key | VARCHAR(255) | UNIQUE | Prevents duplicate processing |
| metadata | JSONB |  | Extra info (IP, Device ID) |
| created\_at | TIMESTAMPTZ | INDEXED |  |

---

### **🧾 Invoice System**

#### **Table: customers**

* Stores metadata for clients billed by businesses (Email, Name, Address).

#### **Table: invoices**

| Column | Type | Constraints | Default |
| :---- | :---- | :---- | :---- |
| id | UUID | PK |  |
| business\_id | UUID | FK (users.id) | The sender |
| customer\_id | UUID | FK (customers.id) | The payer |
| total\_amount | NUMERIC(20, 4\) | NOT NULL |  |
| status | VARCHAR(20) | NOT NULL | DRAFT, SENT, PAID, OVERDUE |
| due\_date | TIMESTAMPTZ |  |  |

---

### **💼 Payroll (Premium Feature)**

#### **Table: employees**

* Linked to business\_id (User). Stores bank details, salary grade, and employment status.

#### **Table: payrolls**

| Column | Type | Constraints | Note |
| :---- | :---- | :---- | :---- |
| id | UUID | PK |  |
| business\_id | UUID | FK (users.id) |  |
| total\_disbursement | NUMERIC(20, 4\) | NOT NULL | Sum of all items |
| status | VARCHAR(20) | NOT NULL | PROCESSING, COMPLETED |

---

### **🛡️ Audit Logging**

#### **Table: audit\_logs**

| Column | Type | Constraints | Note |
| :---- | :---- | :---- | :---- |
| id | BIGINT | PK (Identity) |  |
| actor\_id | UUID | FK (users.id) | Who did it? |
| action | VARCHAR(100) | NOT NULL | e.g., 'KYC\_UPGRADE' |
| entity\_name | VARCHAR(50) | NOT NULL | e.g., 'users' |
| entity\_id | UUID | NOT NULL |  |
| old\_values | JSONB |  | State before change |
| new\_values | JSONB |  | State after change |
| created\_at | TIMESTAMPTZ | INDEXED |  |

---

## **4\. Data Flow Examples**

### **Flow: Peer-to-Peer Transfer (Atomic)**

1. **START TRANSACTION**  
2. **Verify:** Check if SenderWallet.balance \>= amount.  
3. **Debit:** UPDATE wallets SET balance \= balance \- :amount WHERE id \= :sender\_id.  
4. **Credit:** UPDATE wallets SET balance \= balance \+ :amount WHERE id \= :receiver\_id.  
5. **Log:** INSERT INTO transactions (Two entries: one for debit, one for credit).  
6. **COMMIT** (If any step fails, the whole flow rolls back).

### **Flow: Idempotency Check**

1. API receives request with X-Idempotency-Key.  
2. Backend checks transactions table for the key.  
3. If key exists, return the existing transaction status without re-processing.

---

## **5\. Scalability & Security Considerations**

### **Scalability**

* **Table Partitioning:** The transactions table will be partitioned by range (created\_at) on a monthly basis. This ensures that queries for "Recent History" don't have to scan years of data.  
* **Indexes:** \* B-tree index on wallet\_id and created\_at for fast statement generation.  
  * GIN index on metadata (JSONB) for searching specific tags or device IDs.

### **Security**

* **Encryption:** PII like BVN, NIN, and bank account numbers are encrypted at the application level using **AES-256-GCM** before being saved to PostgreSQL.  
* **Row-Level Security (RLS):** For an extra layer of protection, PostgreSQL RLS can be configured to ensure a database session belonging to User A can never physically select rows belonging to User B.
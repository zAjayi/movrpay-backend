# **Product Requirements Document (PRD): MovrPay**

---

## **1\. Product Overview**

**MovrPay** is a premium, high-performance financial operations platform designed to bridge the gap between local commerce and global financial standards. Focused on emerging markets—specifically Nigeria—MovrPay provides a developer-first experience for individuals, freelancers, and businesses to manage the movement of money with the elegance of Stripe and the efficiency of Wise.

---

## **2\. Goals & Objectives**

* **Speed:** Instant wallet-to-wallet and rapid bank settlement.  
* **Security:** Bank-grade encryption and tiered KYC compliance.  
* **Developer-Centric:** Clean API documentation and robust webhook support.  
* **Financial Inclusion:** Simplifying multi-currency handling and cross-border payments for Nigerian businesses.

---

## **3\. Target Users / Personas**

| Persona | Use Case |
| :---- | :---- |
| **The Freelancer** | Needs to send professional invoices and receive payments in NGN/USD. |
| **The SME Owner** | Needs a central dashboard to pay vendors and manage staff payroll. |
| **The Tech Startup** | Needs to integrate MovrPay APIs for automated payment disbursements. |

---

## **4\. Key Features (Detailed Breakdown)**

### **4.1 Authentication & Identity**

* **Tiered KYC:** \* *Tier 1:* Name/Phone (Limited transactions).  
  * *Tier 2:* BVN/NIN verification (Medium limits).  
  * *Tier 3:* Address verification/Government ID (Unlimited).  
* **RBAC:** Granular permissions (e.g., a "Payroll Manager" can view staff but not change bank settings).  
* **Security:** 2FA via TOTP (Authy/Google Authenticator) or SMS/Email OTP.

### **4.2 Payments & Wallet System**

* **Ledger Integrity:** Double-entry bookkeeping system to ensure the wallet balance always matches transaction history.  
* **Funding:** Integration with **Kora** for bank transfers (Virtual Accounts) and card processing.  
* **P2P:** Zero-fee instant transfers between MovrPay handles.  
* **Webhooks:** Asynchronous notifications for payment.success, transfer.failed, and wallet.funded.

### **4.3 Invoice Management**

* **Dynamic Links:** Shareable URLs that allow customers to pay via card, transfer, or USSD.  
* **Automated Reminders:** System-generated emails for overdue invoices.  
* **PDF Engine:** On-the-fly generation of branded receipts and invoices.

### **4.4 Audit Logging & Transaction History**

* **Immutability:** Logs stored in a write-once-read-many (WORM) style.  
* **Timeline View:** A human-readable list of actions (e.g., "User changed password from IP 192.168.1.1").  
* **Categorization:** Machine-learning-ready tags for spending habits (e.g., "Utilities," "Payroll").

### **4.5 Payroll Management (Premium)**

* **Batch Processing:** Upload a CSV or use an API to pay 100+ employees at once.  
* **Schedules:** Automated payments on the 25th of every month.  
* **Compliance:** Automatic calculation of tax/pension deductions (Nigerian context).

---

## **5\. User Flows**

### **Flow: Business Onboarding**

1. User signs up via Email/Phone.  
2. Selection: "Individual" vs. "Business".  
3. Identity verification (BVN/NIN check via third-party API).  
4. Business Dashboard access granted upon successful KYC Tier 2\.

### **Flow: Creating an Invoice**

1. User clicks "New Invoice."  
2. Selects customer (or creates one).  
3. Adds line items, tax, and currency.  
4. Generates link \-\> Sends via WhatsApp/Email.

---

## **6\. System Architecture**

### **6.1 Suggested Stack**

* **Backend:** **Golang (Gin)** – Chosen for high-concurrency performance and strict typing in financial calculations.  
* **Frontend:** **React** (Admin Dashboard) and **React Native** (Mobile App).  
* **Database:** **PostgreSQL** – Utilizing ACID compliance for transaction safety.  
* **Caching:** **Redis** for session management and rate-limiting.

### **6.2 Data Model (High-Level)**

* **Users:** id, email, kyc\_status, role\_id, password\_hash  
* **Wallets:** id, user\_id, balance, currency, last\_updated  
* **Transactions:** id, sender\_id, receiver\_id, amount, fee, status, type (p2p, withdrawal, funding)  
* **AuditLogs:** id, actor\_id, action, metadata (JSONB), created\_at

---

## **7\. Non-Functional Requirements**

* **Reliability:** 99.99% uptime for payment processing APIs.  
* **Scalability:** Horizontal scaling of Golang microservices via Kubernetes.  
* **Performance:** API response times \< 200ms for core wallet operations.  
* **Security:** AES-256 encryption for PII (Personally Identifiable Information) and TLS 1.3 for data in transit.

---

## **8\. Pricing & Monetization Strategy**

* **Standard (Free):** Pay-as-you-go. 1.5% fee on incoming payments. Basic invoicing.  
* **Premium (Monthly Subscription):** \* Access to **Payroll Module**.  
  * Reduced transaction fees (1%).  
  * Advanced analytics and multi-user RBAC.

---

## **9\. Edge Cases & Failure Handling**

* **Double Spend:** Implementation of **Idempotency Keys** on all POST requests to prevent duplicate charges if a user clicks "Pay" twice.  
* **Insufficient Funds:** Immediate UI feedback and webhook trigger to prevent downstream service delivery.  
* **Kora Downtime:** Automatic fallback to secondary provider or "System Maintenance" mode for specific payment channels.

---

## **10\. Analytics & Metrics**

* **TPV (Total Processing Volume):** Monthly/Daily.  
* **Churn Rate:** Users leaving after their first failed transaction.  
* **KYC Success Rate:** Measuring friction in the onboarding funnel.
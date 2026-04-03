# **App Flow & UX Architecture Document: MovrPay**

---

## **1\. Product Experience Overview**

MovrPay is designed with a **"High-Fidelity Minimalism"** philosophy. The aesthetic centers on a clean, white canvas accented by a **signature deep burgundy (\#2b0307)** to evoke a sense of security and luxury.

* **Navigation Style:** \* **Mobile:** 5-pillar bottom tab bar for high-frequency actions.  
  * **Desktop:** Collapsible left-hand sidebar for data-heavy management (Invoices/Payroll).  
* **Tactile Feedback:** Every successful payment or biometric auth is met with subtle haptic feedback and micro-animations to confirm system integrity.  
* **Depth & Hierarchy:** Use of soft 3D shadows and layered "glass" cards to separate transaction data from background elements, ensuring a modern, premium feel.

---

## **2\. Global Navigation Structure**

### **Main Navigation (User/Business)**

1. **Dashboard (Home):** Total balance, quick actions (Send/Fund), recent activity.  
2. **Payments:** Send money, P2P handles, currency exchange.  
3. **Invoices:** Billing, customer list, recurring setups.  
4. **Wallet/Cards:** Virtual card management, bank linked accounts.  
5. **Settings:** KYC status, Security, Notifications.

### **Secondary/Admin Navigation**

* **Audit Logs:** System-wide event tracking.  
* **User Management:** KYC approvals, dispute resolution.  
* **Revenue Metrics:** Real-time fee tracking and system liquidity.

---

## **3\. User Roles & Access Levels**

* **Individual:** Personal wallet, P2P transfers, basic KYC.  
* **Business:** Invoice creation, customer directory, API access keys.  
* **Premium (Business+):** Full **Payroll Management** suite, bulk transfers, lower FX rates.  
* **Admin:** Read/Write access to Audit Logs, transaction reversals, and system health monitors.

---

## **4\. End-to-End User Flows**

### **🔐 Authentication Flow**

1. **Entry:** App Splash Screen \-\> "Get Started."  
2. **Registration:** Input Email/Phone \-\> Set Password \-\> Agree to Terms.  
3. **Verification:** \* System sends 6-digit OTP.  
   * *Success:* Proceed to Bio-auth setup.  
   * *Failure:* "Resend" timer active for 60s.  
4. **KYC Onboarding (Tier 1):** Input Full Name \+ BVN/NIN (Nigeria-specific).  
   * *Verification Logic:* Real-time check against government databases.  
5. **Exit:** Dashboard (Home) with "Identity Verified" badge.

### **💸 Payments Flow (Send Money)**

1. **Entry:** Dashboard \-\> "Send" Button.  
2. **Recipient Selection:** Search by @Handle, Bank Account, or Saved Contact.  
3. **Amount Entry:** Input amount \-\> Toggle currency (NGN/USD/GBP).  
4. **Review Screen:** Display FX rate, service fee, and arrival time.  
5. **Authentication:** FaceID/TouchID or 6-digit Transaction PIN.  
6. **State Handling:** \* *Processing:* Animated "Moving your money" transition.  
   * *Success:* High-res receipt generated \+ Share button.

### **🧾 Invoice Flow**

1. **Entry:** Sidebar/Tab \-\> Invoices \-\> "Create New."  
2. **Customer Info:** Select from directory or "Add New Customer."  
3. **Itemization:** Add line items, quantity, and tax percentage.  
4. **Review & Brand:** Preview the PDF with **MovrPay Premium Branding**.  
5. **Deployment:** Generate Link \-\> Copy to Clipboard or Send via WhatsApp/Email.  
6. **Payment Experience:** Customer opens link \-\> Selects payment method (Card/Transfer) \-\> Confirms \-\> User receives "Invoice Paid" push notification.

### **💼 Payroll Flow (Premium Gated)**

1. **Entry:** Sidebar \-\> Payroll.  
2. **Gating Logic:** If \!Premium \-\> Trigger **Upgrade Modal** (Feature highlight).  
3. **Setup:** Upload CSV of Employee Bank Details/Emails.  
4. **Scheduling:** Select "One-time" or "Recurring (25th of month)."  
5. **Approval:** Manager reviews Total Disbursement \-\> System checks Wallet Balance.  
   * *If Balance \< Total:* Prompt "Fund Wallet."  
6. **Execution:** Bulk API triggers individual transfers \-\> Automated Payslips sent via Email.

---

## **5\. Screen Inventory**

* **Auth:** Login, Signup, OTP, KYC Tier 1/2/3, Password Reset.  
* **Payments:** Transfer Hub, Currency Converter, Receipt View, Success/Error Screens.  
* **Invoices:** Invoice Dashboard, Builder, Customer Details, PDF Preview.  
* **History:** Search/Filter Modal, Transaction Detail View, Export Configuration.  
* **Payroll:** Payroll Overview, Add Employee, Run Payroll Review, Payslip Detail.  
* **Admin:** Audit Log Feed, Detailed JSON Event Viewer, KYC Approval Queue.

---

## **6\. State Handling**

| State | UX Implementation |
| :---- | :---- |
| **Loading** | Shimmer/Skeleton effects on card elements; no full-page blockers. |
| **Empty** | "No invoices yet. Start your first one to get paid." \+ Primary CTA. |
| **Error** | Red inline text for form errors; Haptic "double-tap" vibration for failed auth. |
| **Success** | Confetti micro-interaction for first payment; green checkmark animations. |

---

## **7\. Edge Cases & Failure Scenarios**

* **Duplicate Detection:** If a user submits two identical transfers within 30 seconds, trigger: *"Are you sure? This looks like a duplicate."*  
* **Network Dip:** If the connection is lost during a payment, show: *"Connection lost. We're checking your transaction status..."* (Poll server to see if the ledger updated).  
* **Partial Payroll Failure:** If 98/100 employees are paid, highlight the 2 failures with specific error codes (e.g., "Invalid Account Number").

---

## **8\. UX Considerations**

* **Trust:** Always display the "Regulated by \[Authority\]" badge in the footer of the login and settings screens.  
* **Speed:** Use **Optimistic UI**—update the local balance immediately, then sync with the backend.  
* **Security:** Mask sensitive balances (\*\*\*\*) on the home screen until the user taps the "Eye" icon.

---

## **9\. Monetization Touchpoints**

* **The "Payroll Tease":** Show the Payroll tab in the sidebar for all users, but apply a blurred overlay/upsell modal when clicked by non-premium users.  
* **FX Premium:** Highlight "Best Rates" for Premium users in the currency conversion flow.

---

## **10\. Future Flow Considerations**

* **Webhook Logs:** A dedicated screen for developers to see if their server successfully received MovrPay payment notifications.  
* **Multi-Device:** "Active Sessions" manager in settings to log out of other devices.


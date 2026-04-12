Authentication
All requests to the Paystack API must be authenticated. Authentication identifies which Paystack integration a request belongs to and determines whether it’s authorized to perform the requested action.

The Paystack API uses API keys to authenticate requests. Every request must include your secret key in the Authorization header, using the Bearer scheme.

API keys
Every Paystack integration provides two types of API keys for each environment:

Type	Prefix	Description
Public Key	pk_	Used on the frontend when integrating using Paystack Inline and in our Mobile SDKs only. By design, public keys can only initiate transactions to your account.
Secret Key	sk_	Used on the backend when making API requests. The secret keys must be stored securely.
You can find your API keys on the API Keys & Webhooks section of the Paystack Dashboard.

It's good practice to rotate your API keys periodically to enhance security. You can rotate your keys by generating new ones in the API Keys & Webhooks section of the Paystack Dashboard. If you suspect that your secret key has been compromised, you should rotate it immediately.

Secure your secret key
Don't commit your secret keys to git, or use them in client-side code.

Authorization headers should be in the following format: Authorization: Bearer SECRET_KEY

Sample Authorization Header
Authorization: Bearer sk_test_r3m3mb3r2pu70nasm1l3

API requests made without authentication fail with the status code 401: Unauthorized. All API requests must be made over HTTPS.

Secure your requests
Don't set VERIFY_PEER to FALSE. Ensure your server verifies the SSL connection to Paystack.

Test and live modes
Paystack provides two separate environments for integration:

Test mode – For development and quality assurance. Transactions and API calls here don't involve real money.

Live mode – For production. Transactions and settlements are real and processed through your live Paystack account.

Each environment has its own set of public and secret keys. Test keys are prefixed with pk_test_ and sk_test_, while live keys are prefixed with pk_live_ and sk_live_.

Test mode limitations
The test environment aims to closely mirror live behavior, but not all features are available. For example, settlements aren't processed in test mode, and some payment channels are unavailable.

IP whitelisting
IP whitelisting is a security feature that allows only specific IP addresses to make API requests using your secret keys. This provides an added layer of security by preventing unauthorized usage of your secret keys from unknown IP addresses.

When IP whitelisting is enabled, Paystack checks the IP address that each secret key request originates from and compares it with your list of whitelisted IP addresses. If the request's IP address is whitelisted, Paystack allows the request. If not, Paystack blocks the request.

You can whitelist up to 10 IP addresses for each environment from your Paystack Dashboard. Only admin users or users with permission to manage API Keys and Webhooks can whitelist IPs on your Paystack account. We will send an email to the main owner of the integration when a user updates the whitelisted IPs for your live secret keys.

Accepted IP addresses
Only valid public IPv4 addresses are accepted. IPv6 addresses, IP ranges, and private IP addresses aren't supported.

Key management best practices
Never embed your secret key in frontend code, mobile apps, or public repositories.
Store keys securely using environment variables or a secrets manager.
Rotate keys periodically, especially if you suspect exposure.
Restrict who can view or manage API keys in your Dashboard.
Navigated to Authentication

Pagination
Pagination allows you to efficiently retrieve large sets of data from the Paystack API. Instead of returning all results at once, which, could slow and resource intensive, pagination breaks the sets of data into smaller chunks before sending them. This approach improves performance, reduces network load, and enhances the overall user experience when working with large datasets.

Pagination Types
The Paystack API supports two types of pagination:

Offset Pagination
Cursor Pagination
Each type has its own use cases and implementation details.

Offset Pagination
Offset pagination allows you to request specific page and perPage values when fetching records. The page parameter specifies which page of records to retrieve, while the perPage parameter specifies how many records you want to retrieve per page.

To use offset pagination, include the page and perPage parameters as query parameters in your API request:

Query Parameters
page
Number
The page to retrieve
perPage
Number
This specifies the number of records to return per request. Default: 50
Additional Meta Parameter
The meta object in the JSON response from GET /transaction includes a total_volume parameter, which is the sum of all the transactions that have been fetched.

GET
/transaction?page=1&perPage=50

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transaction?page=1&perPage=50"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Offset Pagination Metadata
{
  "meta": {
    "total": 7316,
    "total_volume": 397800,
    "skipped": 0,
    "perPage": 50,
    "page": 1,
    "pageCount": 147
  }
}
Cursor Pagination
Cursor pagination uses a unique identifier called a cursor to keep track of where in the dataset to continue from. This method is more efficient for retrieving large datasets and provides more consistent results when items are being added or removed frequently.

To use cursor pagination, include the use_cursor query parameter and set it to true on your first fetch request. The meta object in the JSON response will contain a parameter called next that contains the cursor for the next set of records, and a previous parameter for the previous page. Include these as query parameters in subsequent requests to fetch the next or previous set of data.

Query Parameters
use_cursor
Boolean
Set this to true to retrieve results using cursor pagination
next
String
A cursor to use in pagination, next points to the next page of the dataset. Set this to the next cursor received in the meta object of a previous request.
previous
String
A cursor to use in pagination, previous previous page of the dataset. Set this to the previous cursor received in the meta object of a previous request.
perPage
Number
The number of records to return per request. Default: 50
Cursor Pagination Availability
Cursor-based pagination is currently only available on the following endpoints:

Transactions
Customers
Dedicated Accounts
Transfer Recipient
Transfers
Disputes
GET
/transaction?use_cursor=true&perPage=50

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transaction?use_cursor=true&perPage=50"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Cursor Pagination Metadata
{
  "meta": {
    "next": "dW5kZWZpbmVkOjQwOTczNTgxNTg=",
    "previous": "null",
    "perPage": 49
  }
}
Best Practices
Choose the Right Pagination Type: Use offset-based pagination for smaller, static datasets. For larger or frequently updated datasets, prefer cursor-based pagination.
Set Reasonable Page Sizes: Start with the default of 50 items per page. Adjust based on your specific needs, but avoid requesting too many items at once more than 1000 items at once to prevent performance issues.
Handle Edge Cases: Always check if there are more pages available. For offset-based pagination, it’s best to fetch pages until no results are returned. For cursor-based pagination, the absence of a next cursor indicates you've reached the end.
Implement Error Handling: Be prepared to handle pagination-related errors, such as invalid page numbers or cursors.
Consider Rate Limits: Be mindful of Paystack's rate limits when implementing pagination, especially if you're fetching large amounts of data. Implement appropriate delays between requests if necessary.
Cache Wisely: If you're caching paginated results, ensure your cache invalidation strategy accounts for potential changes in the dataset.
By following these best practices, you'll be able to efficiently work with large datasets in the Paystack API while providing a smooth experience for your users.

Dedicated Virtual Accounts
The Dedicated Virtual Account API enables Nigerian and Ghanaian merchants to manage unique payment accounts of their customers.

Create Dedicated Virtual Account
Create a dedicated virtual account for an existing customer

Bank Availability
You can get supported banks by calling the Fetch Providers endpoint.

Headers
authorization
String
Set value to Bearer SECRET_KEY

content-type
String
Set value to application/json

Body Parameters
customer
String
Customer ID or code

preferred_bank
String
optional
The bank slug for preferred bank. To get a list of available banks, use the List Providers endpoint.

subaccount
String
optional
Subaccount code of the account you want to split the transaction with

split_code
String
optional
Split code consisting of the lists of accounts you want to split the transaction with

first_name
String
optional
Customer's first name

last_name
String
optional
Customer's last name

phone
String
optional
Customer's phone number

POST
/dedicated_account

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"
data='{ "customer": 481193, 
        "preferred_bank":"wema-bank"
      }'

curl "$url" -H "$authorization" -H "$content_type" -d "$data" -X POST
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "NUBAN successfully created",
  "data": {
    "bank": {
      "name": "Wema Bank",
      "id": 20,
      "slug": "wema-bank"
    },
    "account_name": "KAROKART / RHODA CHURCH",
    "account_number": "9930000737",
    "assigned": true,
    "currency": "NGN",
    "metadata": null,
    "active": true,
    "id": 253,
    "created_at": "2019-12-12T12:39:04.000Z",
    "updated_at": "2020-01-06T15:51:24.000Z",
    "assignment": {
      "integration": 100043,
      "assignee_id": 7454289,
      "assignee_type": "Customer",
      "expired": false,
      "account_type": "PAY-WITH-TRANSFER-RECURRING",
      "assigned_at": "2020-01-06T15:51:24.764Z"
    },
    "customer": {
      "id": 7454289,
      "first_name": "RHODA",
      "last_name": "CHURCH",
      "email": "rhodachurch@email.com",
      "customer_code": "CUS_kpb3qj71u1m0rw8",
      "phone": "+2349053267565",
      "risk_action": "default"
    }
  }
}
Assign Dedicated Virtual Account
With this endpoint, you can create a customer, validate the customer, and assign a DVA to the customer.

Bank Availability
You can get supported banks by calling the Fetch Providers endpoint.

Headers
authorization
String
Set value to Bearer SECRET_KEY

content-type
String
Set value to application/json

Body Parameters
email
String
Customer email address

first_name
String
Customer's first name

last_name
String
Customer's last name

phone
String
Customer's phone number

preferred_bank
String
The bank slug for preferred bank. To get a list of available banks, use the List Providers endpoint.

country
String
Currently accepts NG and GH only

account_number
String
optional
Customer's account number

bvn
String
optional
Customer's Bank Verification Number (Nigeria only)

bank_code
String
optional
Customer's bank code

subaccount
String
optional
Subaccount code of the account you want to split the transaction with

split_code
String
optional
Split code consisting of the lists of accounts you want to split the transaction with

POST
/dedicated_account/assign

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account/assign"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"
data='{ 
      "email": "janedoe@test.com",
      "first_name": "Jane",
      "middle_name": "Karen",
      "last_name": "Doe",
      "phone": "+2348100000000",
      "preferred_bank": "test-bank",
      "country": "NG"
    }'

curl "$url" -H "$authorization" -H "$content_type" -d "$data" -X POST
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Assign dedicated account in progress"
}
List Dedicated Virtual Accounts
List dedicated virtual accounts available on your integration.

Headers
authorization
String
Set value to Bearer SECRET_KEY

Query Parameters
active
Boolean
Status of the dedicated virtual account

currency
String
The currency of the dedicated virtual account. Only NGN and GHS are currently allowed

provider_slug
String
optional
The bank's slug in lowercase, without spaces e.g. wema-bank

bank_id
String
optional
The bank's ID e.g. 035

customer
String
optional
The customer's ID

GET
/dedicated_account

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Managed accounts successfully retrieved",
  "data": [
    {
      "customer": {
        "id": 1530104,
        "first_name": "yinka",
        "last_name": "Ojo",
        "email": "hello@company.co",
        "customer_code": "CUS_dy1r7ts03zixbq5",
        "phone": "08154239386",
        "risk_action": "default",
        "international_format_phone": null
      },
      "bank": {
        "name": "Wema Bank",
        "id": 20,
        "slug": "wema-bank"
      },
      "id": 173,
      "account_name": "KAROKART/A YINKA",
      "account_number": "9930020212",
      "created_at": "2019-12-09T13:31:38.000Z",
      "updated_at": "2020-06-11T14:04:28.000Z",
      "currency": "NGN",
      "split_config": {
        "subaccount": "ACCT_xdrne0tcvr5jkei"
      },
      "active": true,
      "assigned": true
    }
  ],
  "meta": {
    "total": 1,
    "skipped": 0,
    "perPage": 50,
    "page": 1,
    "pageCount": 1
  }
}
Fetch Dedicated Virtual Account
Get details of a dedicated virtual account on your integration.

Headers
authorization
String
Set value to Bearer SECRET_KEY

Path Parameters
dedicated_account_id
Integer
ID of dedicated virtual account

GET
/dedicated_account/:dedicated_account_id

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account/:dedicated_account_id"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Managed account successfully retrieved",
  "data": {
    "customer": {
      "id": 42200598,
      "first_name": "Rose",
      "last_name": "Sharon",
      "email": "rose@sharon.com",
      "customer_code": "CUS_lfq5hi7rsnub7gl",
      "phone": "8091234650",
      "metadata": {
        "calling_code": "+234"
      },
      "risk_action": "default",
      "international_format_phone": null
    },
    "bank": {
      "name": "Wema Bank",
      "id": 20,
      "slug": "wema-bank"
    },
    "id": 1234553,
    "account_name": "BOOMBOOMINDUS/Sharon Rose",
    "account_number": "1234709987",
    "created_at": "2021-02-13T00:29:50.000Z",
    "updated_at": "2021-03-30T10:03:54.000Z",
    "currency": "NGN",
    "split_config": "{\"subaccount\":\"ACCT_f651f39t7x9a9c6\"}",
    "active": true,
    "assigned": true
  }
}
Requery Dedicated Account
Requery Dedicated Virtual Account for new transactions

Headers
authorization
String
Set value to Bearer SECRET_KEY

Query Parameters
account_number
String
Virtual account number to requery

provider_slug
String
The bank's slug in lowercase, without spaces e.g. wema-bank

date
String
optional
The day the transfer was made in YYYY-MM-DD format

GET
/dedicated_account/requery/:account_number

cURL
cURL
Copy
#!/bin/sh
accountNumber="1234567890"
providerSlug="example-provider"
date="2023-05-30"

url="https://api.paystack.co/dedicated_account/requery?account_number=$accountNumber&provider_slug=$providerSlug&date=$date"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"

curl "$url" -H "$authorization" -H "$content_type" -X GET
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "We are checking the status of your transfer. We will send you a notification once it is confirmed"
}
Deactivate Dedicated Account
Deactivate a dedicated virtual account on your integration.

Headers
authorization
String
Set value to Bearer SECRET_KEY

Path Parameters
dedicated_account_id
Integer
ID of dedicated virtual account

DEL
/dedicated_account/:dedicated_account_id

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account/:dedicated_account_id"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X DELETE
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Managed Account Successfully Unassigned",
  "data": {
    "bank": {
      "name": "Wema Bank",
      "id": 20,
      "slug": "wema-bank"
    },
    "account_name": "KAROKART/A YINKA",
    "account_number": "9930020212",
    "assigned": false,
    "currency": "NGN",
    "metadata": null,
    "active": true,
    "id": 173,
    "created_at": "2019-12-09T13:31:38.000Z",
    "updated_at": "2020-08-28T10:04:25.000Z",
    "assignment": {
      "assignee_id": 1530104,
      "assignee_type": "Integration",
      "assigned_at": "2019-12-09T13:40:21.000Z",
      "integration": 100043,
      "account_type": "PAY-WITH-TRANSFER-RECURRING"
    }
  }
}
Split Dedicated Account Transaction
Split a dedicated virtual account transaction with one or more accounts

Headers
authorization
String
Set value to Bearer SECRET_KEY

content-type
String
Set value to application/json

Body Parameters
customer
String
Customer ID or code

subaccount
String
optional
Subaccount code of the account you want to split the transaction with

split_code
String
optional
Split code consisting of the lists of accounts you want to split the transaction with

preferred_bank
String
optional
The bank slug for preferred bank. To get a list of available banks, use the List Providers endpoint

POST
/dedicated_account/split

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"
data='{ "customer": 481193, 
        "preferred_bank":"wema-bank", 
        "split_code": "SPL_e7jnRLtzla" 
      }'

curl "$url" -H "$authorization" -H "$content_type" -d "$data" -X POST
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Assigned Managed Account Successfully Created",
  "data": {
    "bank": {
      "name": "Wema Bank",
      "id": 20,
      "slug": "wema-bank"
    },
    "account_name": "KAROKART/YINKA ADE",
    "account_number": "6731105168",
    "assigned": true,
    "currency": "NGN",
    "metadata": null,
    "active": true,
    "id": 97,
    "created_at": "2019-11-13T13:52:39.000Z",
    "updated_at": "2020-03-17T07:52:23.000Z",
    "assignment": {
      "integration": 100043,
      "assignee_id": 17328,
      "assignee_type": "Customer",
      "expired": false,
      "account_type": "PAY-WITH-TRANSFER-RECURRING",
      "assigned_at": "2020-03-17T07:52:23.023Z",
      "expired_at": null
    },
    "split_config": {
      "split_code": "SPL_e7jnRLtzla"
    },
    "customer": {
      "id": 17328,
      "first_name": "YINKA",
      "last_name": "ADE",
      "email": "yinka@testemail.com",
      "customer_code": "CUS_xxxxxxxx",
      "phone": null,
      "metadata": null,
      "risk_action": "default"
    }
  }
}
Remove Split from Dedicated Account
If you've previously set up split payment for transactions on a dedicated virtual account, you can remove it with this endpoint

Headers
authorization
String
Set value to Bearer SECRET_KEY

content-type
String
Set value to application/json

Body Parameters
account_number
String
Dedicated virtual account number

DEL
/dedicated_account/split

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account/split"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"
data='{
 "account_number": "0033322211" 
}'

curl "$url" -H "$authorization" -H "$content_type" -d "$data" -X DELETE


Sample Response

200 Ok
200 Ok
Copy
{
  "status": "success",
  "message": "Subaccount unassigned",
  "data": {
    "id": 22173,
    "split_config": {},
    "account_name": "KAROKART/YINKA ADE",
    "account_number": "0033322211",
    "currency": "NGN",
    "assigned": true,
    "active": true,
    "createdAt": "2020-03-11T15:14:00.707Z",
    "updatedAt": "2020-03-11T15:14:00.707Z"
  }
}
Fetch Bank Providers
Get available bank providers for a dedicated virtual account

Headers
authorization
String
Set value to Bearer SECRET_KEY

GET
/dedicated_account/available_providers

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/dedicated_account/available_providers"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Dedicated account providers retrieved",
  "data": [
    {
      "provider_slug": "access-bank",
      "bank_id": 1,
      "bank_name": "Access Bank",
      "id": 6
    },
    {
      "provider_slug": "wema-bank",
      "bank_id": 20,
      "bank_name": "Wema Bank",
      "id": 5
    }
  ]
}

Transfers
The Transfers API allows you automate sending money to your customers.

Initiate Transfer
Send money to your customers.

Status of transfer object returned will be pending if OTP is disabled. In the event that an OTP is required, status will read otp.

Headers
authorization
String
Set value to Bearer SECRET_KEY

content-type
String
Set value to application/json

Body Parameters
source
String
Where should we transfer from? Only balance for now

amount
Integer
Amount to transfer in kobo if currency is NGN and pesewas if currency is GHS.

recipient
String
Code for transfer recipient

reference
String
min: 16
max: 50
A unique identifier containing lowercase letters (a-z), digits (0-9) and these symbols: dash (-), underscore(_).

reason
String
optional
The reason for the transfer. This would also show up in the narration of the customer's credit notification

currency
String
optional
Specify the currency of the transfer. Defaults to NGN

account_reference
String
optional
A unique identifier required in Kenya for MPESA Paybill and Till transfers

POST
/transfer

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transfer"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"
data='{ 
  "source": "balance",
  "amount": 100000,
  "recipient": "RCP_gd9vgag7n5lr5ix",
  "reference": "acv_9ee55786-2323-4760-98e2-6380c9cb3f68",
  "reason": "Bonus for the week"
}'

curl "$url" -H "$authorization" -H "$content_type" -d "$data" -X POST
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Transfer has been queued",
  "data": {
    "transfersessionid": [],
    "transfertrials": [],
    "domain": "test",
    "amount": 100000,
    "currency": "NGN",
    "reference": "acv_9ee55786-2323-4760-98e2-6380c9cb3f68",
    "source": "balance",
    "source_details": null,
    "reason": "Bonus for the week",
    "status": "success",
    "failures": null,
    "transfer_code": "TRF_v5tip3zx8nna9o78",
    "titan_code": null,
    "transferred_at": null,
    "id": 860703114,
    "integration": 463433,
    "request": 1068439313,
    "recipient": 56824902,
    "createdAt": "2025-08-04T10:32:40.000Z",
    "updatedAt": "2025-08-04T10:32:40.000Z"
  }
}
Finalize Transfer
Finalize an initiated transfer

Headers
authorization
String
Set value to Bearer SECRET_KEY

content-type
String
Set value to application/json

Body Parameters
transfer_code
String
The transfer code you want to finalize

otp
String
OTP sent to business phone to verify transfer

POST
/transfer/finalize_transfer

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transfer/finalize_transfer"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"
data='{ 
  "transfer_code": "TRF_vsyqdmlzble3uii", 
  "otp": "928783"
}'

curl "$url" -H "$authorization" -H "$content_type" -d "$data" -X POST
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Transfer has been queued",
  "data": {
    "domain": "test",
    "amount": 1000000,
    "currency": "NGN",
    "reference": "n7ll9pzl6b",
    "source": "balance",
    "source_details": null,
    "reason": "E go better for you",
    "status": "success",
    "failures": null,
    "transfer_code": "TRF_zuirlnr9qblgfko",
    "titan_code": null,
    "transferred_at": null,
    "id": 529410,
    "integration": 123460,
    "recipient": 225204,
    "createdAt": "2018-08-02T10:02:55.000Z",
    "updatedAt": "2018-08-02T10:12:05.000Z"
  }
}
Initiate Bulk Transfer
Batch multiple transfers in a single request.

You need to disable the Transfers OTP requirement to use this endpoint.

Headers
authorization
String
Set value to Bearer SECRET_KEY

content-type
String
Set value to application/json

Body Parameters
source
String
Where should we transfer from? Only balance for now

transfers
Array
A list of transfer object.

Show parameters




POST
/transfer/bulk

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transfer/bulk"
authorization="Authorization: Bearer YOUR_SECRET_KEY"
content_type="Content-Type: application/json"
data='{
  "currency": "NGN",
  "source": "balance",
  "transfers": [
    {
      "amount": 20000,
      "reference": "acv_2627bbfe-1a2a-4a1a-8d0e-9d2ee6c31496",
      "reason": "Bonus for the week",
      "recipient": "RCP_gd9vgag7n5lr5ix"
    },
    {
      "amount": 35000,
      "reference": "acv_1bd0c1f8-78c2-463b-8bd4-ed9eeb36be50",
      "reason": "Bonus for the week",
      "recipient": "RCP_zpk2tgagu6lgb4g"
    },
    {
      "amount": 15000,
      "reference": "acv_11bebfc3-18b3-40aa-a4df-c55068c93457",
      "reason": "Bonus for the week",
      "recipient": "RCP_dfznnod8rwxlwgn"
    }
  ]
}'

curl "$url" -H "$authorization" -H "$content_type" -d "$data" -X POST
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "3 transfers queued.",
  "data": [
    {
      "reference": "acv_2627bbfe-1a2a-4a1a-8d0e-9d2ee6c31496",
      "recipient": "RCP_gd9vgag7n5lr5ix",
      "amount": 20000,
      "transfer_code": "TRF_o0mv5dc2lv4t2wdb",
      "currency": "NGN",
      "status": "success"
    },
    {
      "reference": "acv_1bd0c1f8-78c2-463b-8bd4-ed9eeb36be50",
      "recipient": "RCP_zpk2tgagu6lgb4g",
      "amount": 35000,
      "transfer_code": "TRF_tlvxomz43gjso2py",
      "currency": "NGN",
      "status": "success"
    },
    {
      "reference": "acv_11bebfc3-18b3-40aa-a4df-c55068c93457",
      "recipient": "RCP_dfznnod8rwxlwgn",
      "amount": 15000,
      "transfer_code": "TRF_yt2y2gcd3dmli8av",
      "currency": "NGN",
      "status": "success"
    }
  ]
}
List Transfers
List the transfers made on your integration.

Headers
authorization
String
Set value to Bearer SECRET_KEY

Query Parameters
perPage
Integer
Specify how many records you want to retrieve per page. If not specify we use a default value of 50.

page
Integer
Specify exactly what transfer you want to page. If not specify we use a default value of 1.

recipient
Integer
Filter by the recipient ID

from
Datetime
optional
A timestamp from which to start listing transfer e.g. 2016-09-24T00:00:05.000Z, 2016-09-21

to
Datetime
optional
A timestamp at which to stop listing transfer e.g. 2016-09-24T00:00:05.000Z, 2016-09-21

GET
/transfer

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transfer"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Transfers retrieved",
  "data": [
    {
      "integration": 100073,
      "recipient": {
        "domain": "test",
        "type": "nuban",
        "currency": "NGN",
        "name": "Flesh",
        "details": {
          "account_number": "olounje",
          "account_name": null,
          "bank_code": "044",
          "bank_name": "Access Bank"
        },
        "description": "Eater",
        "metadata": null,
        "recipient_code": "RCP_2x5j67tnnw1t98k",
        "active": true,
        "id": 28,
        "integration": 100073,
        "createdAt": "2017-02-02T19:39:04.000Z",
        "updatedAt": "2017-02-02T19:39:04.000Z"
      },
      "domain": "test",
      "amount": 4400,
      "currency": "NGN",
      "source": "balance",
      "source_details": null,
      "reason": "Eater",
      "status": "otp",
      "failures": null,
      "transfer_code": "TRF_1ptvuv321ahaa7q",
      "id": 14,
      "createdAt": "2017-02-03T17:21:54.000Z",
      "updatedAt": "2017-02-03T17:21:54.000Z"
    },
    {
      "integration": 100073,
      "recipient": {
        "domain": "test",
        "type": "nuban",
        "currency": "USD",
        "name": "FleshUSD",
        "details": {
          "account_number": "1111111111",
          "account_name": null,
          "bank_code": "044",
          "bank_name": "Access Bank"
        },
        "description": "EaterUSD",
        "metadata": null,
        "recipient_code": "RCP_bi84k5gguakuqmg",
        "active": true,
        "id": 22,
        "integration": 100073,
        "createdAt": "2017-01-23T16:52:48.000Z",
        "updatedAt": "2017-01-23T16:52:48.000Z"
      },
      "domain": "test",
      "amount": 3300,
      "currency": "NGN",
      "source": "balance",
      "source_details": null,
      "reason": "I love you",
      "status": "otp",
      "failures": null,
      "transfer_code": "TRF_5pr8ypzb0htx0cn",
      "id": 13,
      "createdAt": "2017-01-23T16:55:59.000Z",
      "updatedAt": "2017-01-23T16:55:59.000Z"
    }
  ],
  "meta": {
    "total": 2,
    "skipped": 0,
    "perPage": 50,
    "page": 1,
    "pageCount": 1
  }
}
Fetch Transfer
Get details of a transfer on your integration.

Headers
authorization
String
Set value to Bearer SECRET_KEY

Path Parameters
id_or_code
String
The transfer ID or code you want to fetch

GET
/transfer/:id_or_code

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transfer/{id_or_code}"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Transfer retrieved",
  "data": {
    "amount": 20000,
    "createdAt": "2024-02-01T08:32:21.000Z",
    "currency": "NGN",
    "domain": "test",
    "failures": null,
    "id": 451930323,
    "integration": 463433,
    "reason": "Life go better for you",
    "reference": "ge-bzrf8u8k2pygxrnqf",
    "source": "balance",
    "source_details": null,
    "status": "success",
    "titan_code": null,
    "transfer_code": "TRF_fpmd0l8uta8upow7",
    "request": 502643104,
    "transferred_at": null,
    "updatedAt": "2024-02-01T08:34:07.000Z",
    "recipient": {
      "active": true,
      "createdAt": "2021-10-21T11:08:04.000Z",
      "currency": "NGN",
      "description": null,
      "domain": "test",
      "email": "jake@jill.com",
      "id": 19643784,
      "integration": 463433,
      "metadata": {
        "custom_fields": [
          {
            "display_name": "Branch Name",
            "variable_name": "branchName",
            "value": "funny place, Alabama"
          },
          {
            "display_name": "Branch ID",
            "variable_name": "branchID",
            "value": "123"
          }
        ]
      },
      "name": "Abbey Baker",
      "recipient_code": "RCP_rjs1szi4ax5hoeo",
      "type": "nuban",
      "updatedAt": "2023-03-29T08:39:39.000Z",
      "is_deleted": false,
      "isDeleted": false,
      "details": {
        "authorization_code": null,
        "account_number": "0123456789",
        "account_name": "Abbey Baker",
        "bank_code": "058",
        "bank_name": "Guaranty Trust Bank"
      }
    },
    "session": {
      "provider": null,
      "id": null
    },
    "fee_charged": 0,
    "fees_breakdown": null,
    "gateway_response": null
  }
}
Verify Transfer
Verify the status of a transfer on your integration.

Headers
authorization
String
Set value to Bearer SECRET_KEY

Path Parameters
reference
String
Transfer reference

GET
/transfer/verify/:reference

cURL
cURL
Copy
#!/bin/sh
url="https://api.paystack.co/transfer/verify/{reference}"
authorization="Authorization: Bearer YOUR_SECRET_KEY"

curl "$url" -H "$authorization" -X GET
Sample Response

200 Ok
200 Ok
Copy
{
  "status": true,
  "message": "Transfer retrieved",
  "data": {
    "amount": 100000,
    "createdAt": "2025-08-04T09:59:19.000Z",
    "currency": "NGN",
    "domain": "test",
    "failures": null,
    "id": 860670817,
    "integration": 463433,
    "reason": "Bonus for the week",
    "reference": "acv_9ee55786-2323-4760-98e2-6380c9cb3f67",
    "source": "balance",
    "source_details": null,
    "status": "success",
    "titan_code": null,
    "transfer_code": "TRF_8opchtrhtjlfz90n",
    "request": 1068403325,
    "transferred_at": null,
    "updatedAt": "2025-08-04T09:59:19.000Z",
    "recipient": {
      "active": true,
      "createdAt": "2023-07-11T15:42:27.000Z",
      "currency": "NGN",
      "description": "",
      "domain": "test",
      "email": null,
      "id": 56824902,
      "integration": 463433,
      "metadata": null,
      "name": "Jekanmo Padie",
      "recipient_code": "RCP_gd9vgag7n5lr5ix",
      "type": "nuban",
      "updatedAt": "2023-07-11T15:42:27.000Z",
      "is_deleted": false,
      "isDeleted": false,
      "details": {
        "authorization_code": null,
        "account_number": "9876543210",
        "account_name": null,
        "bank_code": "044",
        "bank_name": "Access Bank"
      }
    },
    "session": {
      "provider": null,
      "id": null
    },
    "fee_charged": 1000,
    "fees_breakdown": null,
    "gateway_response": null
  }
}
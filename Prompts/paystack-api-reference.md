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


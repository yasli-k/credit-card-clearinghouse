# Semester Project Requirements Document

**Project Title:** Simulated Credit Card Transaction Hub  
**Developer Name:** Yasli Kanimba

## Business Context

### Business Drivers and Goals

The primary goal is to build a fast, educational simulation of a credit card processing system.  
It must respond quickly (like real checkout), log transactions accurately, and teach API design and basic security all without real money or card data.

### Description of the Domain

The system works as a simulated clearinghouse between merchants (stores) and banks.  
Merchants send purchase requests → the API processes them → routes to a fake bank → returns approved or denied.  
Key players: merchants, the API, simulated banks, and transaction logs.

## Problem Statement

Real credit card processing is complex and involves many parties, making it hard to teach safely in class.  
This project solves that by creating a simple, realistic simulation that lets students build and test a transaction API while understanding the flow, speed, and basic validation needed in payment systems.

## Scope

**In scope:**

- AWS-based API that accepts simulated transaction requests
- Basic merchant authentication (approved merchant list)
- Card format validation and bank routing by prefix
- Simulated bank interaction using provided fake account data
- Logging of transactions
- Accept/deny responses with reasons
- Basic replay prevention (later versions)

**Out of scope:**

- Real credit card numbers or payments
- Advanced fraud detection
- Refunds, voids, or recurring payments
- User interface or mobile apps
- Actual bank integrations
- Multi-currency support

Future releases may add refunds or better fraud checks.

## Functional Requirements

1. The API shall provide a POST endpoint `/process-transaction` for merchants to submit requests.
2. The request payload shall include: fake card number, expiration date (MM/YY), CVV, amount, merchant ID, unique transaction ID.
3. The API shall require all mandatory fields in the payload.
4. The API shall verify the merchant ID is in the approved merchants list.
5. The API shall validate the card number using the Luhn algorithm or similar format check.
6. The API shall determine the issuing bank from the card number prefix (e.g., 4 = Visa-like).
7. The API shall simulate sending transaction details to the correct fake bank.
8. The API shall receive and process a simulated response (accept/deny) from the bank.
9. The API shall log every transaction: timestamp, merchant ID, amount, card type, transaction ID, response code/reason.
10. The API shall return HTTP 200 with JSON {"status": "Accepted", "confirmation_code": "..."} on approval.
11. The API shall return HTTP 200 or 4xx with JSON {"status": "Denied", "reason": "..."} on rejection.
12. The API shall detect and reject duplicate transaction IDs (replay protection) in later versions.
13. The API shall use a provided JSON/CSV file of fake bank accounts for validation and balance simulation.
14. The API shall support at least two simulated card networks (e.g., Visa, MasterCard style).
15. The API shall reject transactions with expired cards (compare to current date).
16. The API shall verify CVV matches the fake account record.
17. The API shall decrease the simulated account balance on approved transactions.
18. The API shall reject transactions exceeding the simulated account balance.
19. The API shall generate a unique confirmation code for each accepted transaction.
20. The API shall provide a GET endpoint `/logs` (authenticated) to view recent transaction logs.

## Non-Functional Requirements

1. The API shall respond to 95% of requests within 2 seconds.
2. The system shall handle at least 100 transactions per minute during testing.
3. All transaction logs shall be stored in AWS CloudWatch or similar for at least 30 days.
4. The API shall be deployed using AWS Lambda and API Gateway for auto-scaling.
5. Access to the API shall require an API key or basic merchant authentication.
6. The system shall achieve simulated 99% availability in the development environment.
7. Sensitive fields (fake card numbers, CVV) shall be masked in logs.
8. All requests and responses shall use JSON format.
9. Error messages shall be clear, consistent, and avoid exposing internal details.
10. The API shall be fully testable using only fake data and local simulation.
11. Sample request/response payloads shall be included in API documentation.
12. The API shall support versioning (e.g., /v1/process-transaction) for future changes.
13. Logging shall capture enough detail for debugging without performance impact.
14. The system shall run in a low/no-cost AWS development environment.
15. Basic input validation shall prevent malformed requests from crashing the API.

# Project Overview

## 1. Problem

At the target restaurant, customers should be able to access the restaurant menu by scanning a QR code on their table without installing a dedicated application. They should be able to select food and add-ons, authenticate with a mobile number, place and pay for an order, and view its preparation status.

Kitchen staff need an operational view of paid orders so that the preparation status of each food item can be updated independently. Service staff need a separate handover queue for orders whose items are all ready. The manager can use both operational workflows and manages catalog, tables, staff accounts, and restaurant settings through Django Admin.

## 2. Product Goal

Build a responsive web-based ordering system with a dedicated QR code for each table and a simple ordering flow. The MVP focuses on three outcomes:

1. Accept valid orders and prevent unpaid orders from entering the kitchen queue.
2. Clearly display the status of each order item.
3. Provide the manager with essential control over the menu, tables, and order-acceptance window.

## 3. Users and Actors

| Actor | Primary responsibility |
|---|---|
| Customer | Browse the menu, verify a phone number, create an order, pay, and view invoices and order history. |
| Kitchen Staff (`KITCHEN`) | View paid orders and update the preparation status of individual items. `MANAGER` can also access this workflow. |
| Service Staff (`SERVICE`) | View READY orders and confirm the actual handover to the customer. `MANAGER` can also access this workflow. |
| Manager (`MANAGER`) | Access Kitchen and Service workflows; manage catalog, tables, staff accounts, and restaurant settings through Django Admin. |
| Payment Gateway | Receive payment requests and report results through a return flow or webhook/callback. |
| SMS Gateway | Send one-time passwords to customers' mobile numbers. |

A lightweight Service screen is included at `/staff/service`; it is an operational handover workflow rather than a separate standalone application. The full React management portal is not implemented.

## 4. High-Level System Flow

1. The customer scans the table's permanent QR code.
2. The system resolves the QR token and identifies the related table.
3. The customer browses the public menu and food details without signing in.
4. To place an order, the customer enters a mobile number and verifies it with an OTP.
5. The customer selects foods and add-ons in the frontend cart.
6. During checkout, the backend revalidates prices, food and add-on availability, the table, and whether the restaurant can accept a new order.
7. An order is created in a pending-payment state and payment is initiated.
8. The backend verifies the payment result through a trusted gateway mechanism.
9. The order becomes visible to the kitchen only after successful and valid payment verification.
10. Kitchen staff update each `OrderItem` through `QUEUED → IN_PREPARATION → READY`; the customer follows item status on the order page.
11. When every item is READY, Service staff or a Manager confirms the actual handover. The system records `delivered_at`, `delivered_by`, and an `ORDER_DELIVERED` activity.

## 5. Selected Architecture and Technology

- Backend architecture: `Modular Monolith`
- Frontend: `React` with `Vite`
- Backend: `Django` and `Django REST Framework`
- Database: `PostgreSQL`
- Communication: `REST/JSON` over HTTPS
- Order status updates in the MVP: periodic API retrieval (Polling)

These choices are documented in the ADRs. Some operational details remain open.

## 6. MVP Success Criteria

- Each table QR code opens the correct menu context.
- An order can only be placed by a customer with a verified mobile number.
- The backend calculates and validates the final amount.
- An unpaid order is never exposed in the kitchen queue.
- Multiple configurations of the same food can be recorded in one order.
- Each order item has an independent preparation status.
- A paid order can be marked `COMPLETED` only after all items are READY and a Service/Manager user confirms handover.
- The manager can manage foods, add-ons, tables, staff accounts, and order acceptance through Django Admin.

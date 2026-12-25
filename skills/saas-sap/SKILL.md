---
name: saas-sap
description: Use when an agent needs to inspect or operate SAP S/4HANA Cloud and SAP BTP - confirm the system, client and communication arrangement, read business objects through OData, manage BTP resources, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# SAP

SAP S/4HANA Cloud exposes business objects such as business partners, sales orders, purchase orders, invoices and journal entries through OData APIs, while SAP BTP and Cloud Foundry CLIs manage subaccounts, service instances and destinations. Agents confirm the system, client and communication arrangement before reading or changing anything.

## When to use

- Confirm the S/4HANA system, client, environment and communication arrangement before any call.
- Read business partners, sales orders, purchase orders, invoices and journal entries through OData.
- Inspect BTP subaccounts, service instances, destinations and role collections with `btp` and `cf`.
- Create or update a business object, or deploy a service instance, after review and explicit approval.
- Not for: posting or reversing journal entries, changing pricing or master data in production, or changing security roles without a human owner.

## Preconditions

- Credentials come from a communication user and password or OAuth client in the environment (`SAP_BASE_URL`, `SAP_USERNAME`, `SAP_PASSWORD` or `SAP_CLIENT_ID` and `SAP_CLIENT_SECRET`), and `btp login` for BTP. Never print the password, client secret, access token or business data.
- Confirm the system and client first: `GET https://<s4-host>/sap/opu/odata/sap/API_BUSINESS_PARTNER/$metadata` or `GET /sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner?$top=1`, and `btp target` or `cf target`.
- Least privilege: use a communication user or OAuth client scoped to the communication scenario and OData service the task needs; prefer read-only for investigation; never use an administrator role for routine reads.
- CLI: SAP BTP CLI (`btp --version`) and Cloud Foundry CLI (`cf --version`); no first-party S/4HANA CLI, use `curl` for OData. API: SAP S/4HANA Cloud OData APIs (`https://<s4-host>/sap/opu/odata/sap/<service>/...`) and SAP BTP REST APIs.

## Commands

### CLI

```bash
btp --version
btp login --url https://<btp-api-endpoint> --user <email>
btp target
btp list accounts/subaccount
btp list services/instance --subaccount <subaccount-id>
btp list connectivity/destination --subaccount <subaccount-id>
cf --version
cf api https://api.cf.<region>.hana.ondemand.com
cf login
cf target -o <org> -s <space>
cf services
```

### API

```bash
# Use a scoped communication user or OAuth client; never echo the password or token.
curl -s -u "$SAP_USERNAME:$SAP_PASSWORD" -H "Accept: application/json" \
  "https://<s4-host>/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner?%24top=10&%24select=BusinessPartner,BusinessPartnerFullName"
curl -s -u "$SAP_USERNAME:$SAP_PASSWORD" -H "Accept: application/json" \
  "https://<s4-host>/sap/opu/odata/sap/API_SALES_ORDER_SRV/A_SalesOrder?%24top=10"
curl -s -u "$SAP_USERNAME:$SAP_PASSWORD" -H "Accept: application/json" \
  "https://<s4-host>/sap/opu/odata/sap/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrder?%24top=10"
# Writes: read the object first; show the change and get approval.
curl -s -u "$SAP_USERNAME:$SAP_PASSWORD" -H "Content-Type: application/json" -H "Accept: application/json" \
  -X PATCH "https://<s4-host>/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner('<business-partner-id>')" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no password, client secret, access token or business data in output or logs.
- Least privilege: use a communication user or OAuth client scoped to the communication scenario and OData service the task needs; prefer read-only for investigation; never use an administrator role for routine reads.
- Read before write: read the business object, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (delete, post or reverse a journal entry, close a period, change roles) are irreversible; they need explicit confirmation and a named target.
- Bound every OData query with `$top`, `$filter` and `$select`; never run an unbounded query or a bulk update against production data.
- Never change production master data, pricing or security roles without a human owner; treat business and financial data as confidential.

## Dirgha here

Dirgha gates each SAP call before it runs, records a signed receipt of the allowed or denied action, and scans communication arrangements, OAuth scopes and OData writes for over-broad access, unbounded queries and changes without an owner.

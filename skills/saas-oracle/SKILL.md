---
name: saas-oracle
description: Use when an agent needs to inspect or change Oracle Cloud Infrastructure - confirm the tenancy, compartment and region, read compute, storage, IAM or audit state, run OCI CLI or signed API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Oracle Cloud Infrastructure

Oracle Cloud Infrastructure (OCI) exposes identity, compute, storage, networking, logging and audit through the OCI CLI (`oci`) and the signed REST API. Every call is scoped to a tenancy, compartment and region, so an agent confirms all three before reading or changing anything.

## When to use

- Confirm the tenancy, compartment, region and caller before any call.
- Read inventory or logs: compartments, instances, buckets, OKE clusters, vault secret metadata, audit events.
- Run a scoped lifecycle action on an instance after review and approval.
- Not for: tenancy or IAM policy changes, deleting compartments or buckets, or anything touching the root compartment without a human owner.

## Preconditions

- Credentials come from `~/.oci/config` (profile via `--profile`) or instance/workload principal; never print the config file, API signing private key, fingerprints or auth tokens.
- Confirm the caller, tenancy and region first: `oci iam region-subscription list --output table`, `oci os ns get`, and `oci iam compartment list --compartment-id <tenancy-ocid> --output table`.
- Least privilege: use a user or instance principal with a policy scoped to the exact compartment and verbs; prefer read-only for investigation; never use tenancy administrator credentials for routine reads.
- CLI: OCI CLI (`oci --version`). API: OCI REST API with HTTP Signature authentication, or `oci raw-request` which signs a call with the CLI's credentials.

## Commands

### CLI

```bash
oci --version
oci iam region-subscription list --output table
oci os ns get
oci iam compartment list --compartment-id <tenancy-ocid> --output table
oci compute instance list --compartment-id <compartment-ocid> --output table
oci compute instance get --instance-id <instance-ocid>
oci os bucket list --compartment-id <compartment-ocid> --namespace <namespace>
oci os object list --bucket-name <bucket> --namespace <namespace> --limit 20
oci ce cluster list --compartment-id <compartment-ocid> --output table
oci vault secret list --compartment-id <compartment-ocid> --output table
oci logging log-group list --compartment-id <compartment-ocid> --output table
oci audit event list --compartment-id <compartment-ocid> \
  --start-time 2026-01-01T00:00:00Z --end-time 2026-01-01T01:00:00Z --limit 20
# Writes: read the instance first; show the action and get approval.
oci compute instance action --instance-id <instance-ocid> --action STOP
```

### API

```bash
# OCI REST calls are signed with HTTP Signature; oci raw-request signs with the CLI profile.
oci raw-request --http-method GET \
  --target-uri "https://iaas.<region>.oraclecloud.com/20160918/instances?compartmentId=<compartment-ocid>"
oci raw-request --http-method GET \
  --target-uri "https://objectstorage.<region>.oraclecloud.com/n/<namespace>/b/<bucket>/o?limit=20"
# Raw curl calls need Signature version 1 headers; use the SDK or CLI rather than hand-rolling signatures.
```

## Safety rules

- Never print secrets: no `~/.oci/config`, private key, fingerprint, auth token, vault secret value or object content containing personal data in output or logs.
- Least privilege: scope IAM policies to the exact compartment and resource; read-only for investigation; never use tenancy administrator credentials for routine work.
- Read before write: get/list, then plan, then act. Show the compartment, resource OCID and action and get approval before create, update, stop or delete.
- Destructive calls (delete instance, bucket or compartment, terminate resources, change IAM policies) need explicit confirmation and a named target.
- Never open a security list or network security group to `0.0.0.0/0`; never disable audit logging or delete audit trails.
- Pass `--compartment-id` and `--region` explicitly so a command cannot hit the wrong compartment or region.

## Dirgha here

Dirgha gates each OCI call before it runs, records a signed receipt of the allowed or denied action, and scans the target for exposed credentials and risky IAM, network or bucket configuration.

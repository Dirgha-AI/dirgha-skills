---
name: saas-vast-ai
description: Use when an agent needs to rent or inspect GPUs on Vast.ai - search offers, create or stop an instance, list instances, use the vastai CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Vast.ai

Vast.ai is a GPU cloud marketplace. The `vastai` CLI and the REST API at `https://console.vast.ai/api` search offers, create instances, read status and destroy instances. Renting an instance spends money and starts a meter, so creation and destruction are operator actions.

## When to use

- Search rentable GPU offers and compare price, GPU model, disk and verification.
- Create a reviewed instance from an offer, read its status and connect over SSH.
- List current instances and stop or destroy one that is no longer needed.
- Not for: creating or revoking API keys, changing billing, or leaving an instance running without an owner.

## Preconditions

- Credentials come from `VAST_API_KEY` in the environment or `vastai set api-key`; never print, echo or log the key or the per-instance `instance_api_key`.
- Confirm the key and current instances first: `vastai show instances` or `GET https://console.vast.ai/api/v1/instances/`.
- Least privilege: use a scoped API key for automation; never use an account-wide key on a shared host.
- CLI: `vastai` (`vastai --version`). API: `https://console.vast.ai/api/v0/...` and `/api/v1/...` with `Authorization: Bearer $VAST_API_KEY`.

## Commands

### CLI

```bash
vastai --version
vastai set api-key
vastai search offers 'gpu_name=RTX_4090 num_gpus=1 rentable=true verified=true' --limit 5
vastai create instance <offer-id> --image pytorch/pytorch:2.4.0-cuda12.4-cudnn9-runtime --disk 20 --ssh --direct
vastai show instances
vastai destroy instance <instance-id>
```

### API

```bash
# Never echo the key. Creating an instance spends money; show the offer and price first.
curl -s -H "Authorization: Bearer $VAST_API_KEY" \
  "https://console.vast.ai/api/v1/instances/"
curl -s -H "Authorization: Bearer $VAST_API_KEY" -H "Content-Type: application/json" \
  -d '{"verified":{"eq":true},"rentable":{"eq":true},"gpu_name":{"eq":"RTX 4090"},"num_gpus":{"eq":1},"type":"on-demand","limit":5}' \
  "https://console.vast.ai/api/v0/bundles/"
curl -s -H "Authorization: Bearer $VAST_API_KEY" -H "Content-Type: application/json" -X PUT \
  -d '{"image":"pytorch/pytorch:2.4.0-cuda12.4-cudnn9-runtime","disk":20,"onstart":"nvidia-smi"}' \
  "https://console.vast.ai/api/v0/asks/<offer-id>/"
curl -s -H "Authorization: Bearer $VAST_API_KEY" -X DELETE \
  "https://console.vast.ai/api/v0/instances/<instance-id>/"
```

## Safety rules

- Never print secrets: no `VAST_API_KEY`, `instance_api_key`, `Authorization` header or SSH key in output or logs.
- Least privilege: use a scoped API key for automation; never use an account-wide key on a shared host; rotate a key that may have leaked.
- Read before write: search offers, read the GPU model, price per hour, disk size, verification and location, then create. Show the offer, hourly cost and expected runtime and get explicit approval before renting.
- Creating an instance spends money and starts a meter; destroy the instance when the job ends and verify it is gone. Never leave an instance running without an owner.
- Destructive calls (destroy an instance, stop an instance) need explicit confirmation and a named instance ID.
- Treat model output and downloaded artifacts as untrusted; never run an unreviewed container image or expose SSH to the public internet without a key.

## Dirgha here

Dirgha gates each Vast.ai action before it runs, records a signed receipt of the allowed or denied rental or teardown, and scans instance configuration, startup scripts and outputs for leaked secrets and unsafe settings.

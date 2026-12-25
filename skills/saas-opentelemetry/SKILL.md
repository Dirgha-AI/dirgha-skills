---
name: saas-opentelemetry
description: Use when an agent needs to inspect or configure OpenTelemetry - validate collector configuration, check collector health and metrics, send OTLP traces, metrics or logs, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# OpenTelemetry

OpenTelemetry defines the OTLP protocol for traces, metrics and logs and ships the Collector (`otelcol`) to receive, process and export them. The Collector validates and runs a pipeline from YAML; OTLP receivers listen on gRPC port 4317 and HTTP port 4318.

## When to use

- Validate a Collector configuration or pipeline before deploying it.
- Check Collector health, internal metrics and receiver or exporter status.
- Send a bounded OTLP trace, metric or log payload to a collector endpoint.
- Not for: changing production pipelines, disabling TLS or exporting to a new destination without a human owner.

## Preconditions

- Credentials come from the Collector configuration and the environment for exporters; never print exporter API keys, headers or TLS private keys.
- Confirm the Collector first: `otelcol --version`, `otelcol validate --config=<file>`, and `GET http://<collector-host>:13133/`.
- Least privilege: run the Collector with a dedicated service account and only the export destinations the pipeline needs; keep OTLP receivers on a private network.
- CLI: OpenTelemetry Collector (`otelcol --version` or `otelcol-contrib --version`). API: OTLP over HTTP (`:4318/v1/...`) and gRPC (`:4317`).

## Commands

### CLI

```bash
otelcol --version
otelcol validate --config=<config.yaml>
otelcol --config=<config.yaml>
otelcol-contrib --version
otelcol-contrib validate --config=<config.yaml>
otelcol-contrib --config=<config.yaml>
```

### API

```bash
# Collector health and internal metrics (health_check and Prometheus exporters).
curl -s "http://<collector-host>:13133/"
curl -s "http://<collector-host>:8888/metrics" | head -40
# OTLP/HTTP receivers: POST JSON or protobuf to /v1/traces, /v1/metrics or /v1/logs.
curl -s -H "Content-Type: application/json" \
  -X POST "http://<collector-host>:4318/v1/traces" \
  -d '{"resourceSpans":[{"resource":{"attributes":[{"key":"service.name","value":{"stringValue":"<service>"}}]},"scopeSpans":[{"spans":[{"name":"<span>","startTimeUnixNano":"<start-ns>","endTimeUnixNano":"<end-ns>"}]}]}]}'
curl -s -H "Content-Type: application/json" \
  -X POST "http://<collector-host>:4318/v1/metrics" -d '{"resourceMetrics":[]}'
curl -s -H "Content-Type: application/json" \
  -X POST "http://<collector-host>:4318/v1/logs" -d '{"resourceLogs":[]}'
# OTLP/gRPC receivers listen on :4317 with the same services.
```

## Safety rules

- Never print secrets: no exporter API key, authorization header, TLS private key or sensitive span attribute in output or logs.
- Least privilege: run the Collector with a dedicated service account and only the destinations the pipeline needs; never expose OTLP receivers publicly without TLS and authentication.
- Read before write: validate the config with `otelcol validate`, read the current pipeline, then change. Show the receiver, processor, exporter and change and get approval before deploying.
- Destructive calls (drop data with a filter processor, remove an exporter, disable TLS) need explicit confirmation and a named target.
- Never send personal data, credentials or tokens in span attributes, metric labels or log bodies; sample and redact at the Collector.
- Never change production pipeline configuration or exporter credentials without a human owner.

## Dirgha here

Dirgha gates each OpenTelemetry change before it runs, records a signed receipt of the allowed or denied action, and scans Collector configuration for unauthenticated receivers, plaintext exporters and missing redaction processors.

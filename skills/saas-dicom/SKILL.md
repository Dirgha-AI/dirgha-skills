---
name: saas-dicom
description: Use when an agent needs to inspect or operate DICOM - confirm the AE title and PACS endpoint, query and retrieve studies with DCMTK or DICOMweb, read tags without PHI, store a reviewed instance, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# DICOM

DICOM is the standard for medical imaging and the protocol PACS, VNA and modalities use. DIMSE services (C-ECHO, C-FIND, C-MOVE, C-STORE) run over TCP with AE titles; DICOMweb exposes QIDO-RS, WADO-RS and STOW-RS over HTTP. The `dcmtk` tools (`echoscu`, `findscu`, `movescu`, `storescu`, `dcmdump`, `dcm2json`), `pydicom` and the Orthanc REST API cover the common client paths.

## When to use

- Confirm the AE title, PACS host, port, TLS and calling/called AE before any call.
- Query studies, series and instances with C-FIND or QIDO-RS, and read metadata without PHI.
- Retrieve a bounded study or instance with C-MOVE, WADO-RS or Orthanc.
- Store a reviewed instance to a test PACS with C-STORE or STOW-RS after approval.
- Not for: moving or deleting studies on a production PACS, changing patient demographics, or exporting PHI without a human owner.

## Preconditions

- Credentials come from the PACS AE configuration, TLS certificates or Orthanc user in the environment; DIMSE has no built-in auth. Never print AE passwords, certificates, private keys, patient names, MRNs or pixel data.
- Confirm the PACS endpoint and AE first: `echoscu -aet <calling-ae> -aec <called-ae> <host> <port>` and `curl -s http://<orthanc>:8042/system`.
- Least privilege: use a read-only AE or Orthanc user for inspection; use a test PACS for stores; never use an administrator or modality AE for routine reads.
- CLI: DCMTK (`echoscu`, `findscu`, `movescu`, `storescu`, `dcmdump`, `dcm2json`) or `curl`. API: DIMSE over TCP, DICOMweb (QIDO-RS, WADO-RS, STOW-RS) and the Orthanc REST API (`http://<orthanc>:8042/...`).

## Commands

### CLI

```bash
echoscu -aet <calling-ae> -aec <called-ae> <host> <port>
findscu -P -aet <calling-ae> -aec <called-ae> <host> <port> <query.dcm>
dcmdump +P 0008,0060 +P 0008,1030 +P 0020,000D <instance.dcm>
dcm2json <instance.dcm> | jq '."00080060"'
storescu -aet <calling-ae> -aec <called-ae> <host> <port> <instance.dcm>
curl -s -u <orthanc-user>:<orthanc-password> "http://<orthanc>:8042/studies?limit=10"
curl -s -u <orthanc-user>:<orthanc-password> "http://<orthanc>:8042/studies/<study-id>"
```

### API

```bash
# DICOMweb QIDO-RS: bounded study search; never print patient identifiers.
curl -s -H "Accept: application/dicom+json" \
  "https://<pacs>/dicomweb/studies?PatientID=<patient-id>&limit=10"
curl -s -H "Accept: application/dicom+json" \
  "https://<pacs>/dicomweb/studies/<study-uid>/series"
# WADO-RS: retrieve one instance; write to a controlled path.
curl -s -H "Accept: multipart/related; type=\"application/dicom\"" \
  -o <instance.dcm> \
  "https://<pacs>/dicomweb/studies/<study-uid>/series/<series-uid>/instances/<instance-uid>"
# Orthanc: find a study without dumping PHI.
curl -s -u <orthanc-user>:<orthanc-password> -X POST "http://<orthanc>:8042/tools/find" \
  -H "Content-Type: application/json" \
  -d '{"Level":"Study","Query":{"StudyInstanceUID":"<study-uid>"},"Limit":10}'
# STOW-RS: store a reviewed instance to a test PACS after approval.
curl -s -X POST -H "Content-Type: multipart/related; type=\"application/dicom\"" \
  --data-binary @<stow-body.bin> "https://<pacs>/dicomweb/studies"
```

## Safety rules

- Never print secrets or PHI: no AE passwords, certificates, private keys, patient name, MRN, date of birth or pixel data in output or logs.
- Least privilege: use a read-only AE or Orthanc user for inspection; use a test PACS for stores; never use an administrator or modality AE for routine reads.
- Read before write: query the study and read its metadata, then retrieve or store. Show the PACS, AE, study UID, action and destination and get approval before any store, move or delete.
- Destructive calls (delete a study or instance, move a study, modify demographics, store to a production PACS) need explicit confirmation, a named target and a human owner.
- Bound every query, retrieve and store with a study UID, a limit and a timeout; never export a full imaging archive or PHI into a conversation or an unapproved file.
- Treat all DICOM objects as protected health information; log only UIDs and status codes, de-identify before sharing and never send PHI to a third-party model or service without approval.

## Dirgha here

Dirgha gates each DICOM call before it runs, records a signed receipt of the allowed or denied action, and scans PACS endpoints and queries for unapproved moves, stores, deletes and PHI leaving the boundary.

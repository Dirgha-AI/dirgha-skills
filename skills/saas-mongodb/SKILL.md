---
name: saas-mongodb
description: Use when an agent needs to inspect or change MongoDB - confirm the cluster and database user, read collections and documents, run bounded queries with mongosh, call the Atlas API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# MongoDB

MongoDB stores documents in collections and exposes them through the wire protocol and `mongosh`; MongoDB Atlas adds a management plane for clusters, database users and alerts behind the Atlas Administration API. Data operations go through `mongosh` or a driver; cluster administration goes through the Atlas API and `atlas` CLI.

## When to use

- Confirm the cluster, database and database user before reading or writing.
- List databases and collections, read documents with a projection and a limit, inspect indexes.
- Insert, update or delete a reviewed document, or create an index after review.
- Not for: dropping databases or collections, deleting clusters, changing database users or network access without a human owner.

## Preconditions

- Credentials come from a connection string in `MONGODB_URI` for data access, or Atlas API keys for the management plane. Never print the connection string, password, Atlas API key or private key.
- Confirm the cluster and user first: `mongosh "$MONGODB_URI" --eval 'db.runCommand({ ping: 1 })'` and `db.runCommand({ connectionStatus: 1 })`.
- Least privilege: use a database user with only the database and role the task needs; read-only for investigation; never use an `atlasAdmin` user for routine work.
- CLI: `mongosh --version` for data, `atlas --version` for Atlas. API: Atlas Administration API (`https://cloud.mongodb.com/api/atlas/v2/...`).

## Commands

### CLI

```bash
mongosh --version
mongosh "$MONGODB_URI" --eval 'db.runCommand({ ping: 1 })'
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("admin").runCommand({ listDatabases: 1 })'
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("<db>").getCollectionNames()'
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("<db>").users.find({}, {email: 1}).limit(5)'
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("<db>").users.findOne({_id: ObjectId("<document-id>")})'
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("<db>").users.getIndexes()'
atlas --version
atlas clusters list
atlas clusters describe <cluster> --projectId <project-id>
atlas dbusers list --projectId <project-id>
atlas alerts list --projectId <project-id>
# Writes: read the document first, then update or delete the exact _id.
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("<db>").users.updateOne({_id: ObjectId("<document-id>")}, {$set: {status: "active"}})'
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("<db>").users.deleteOne({_id: ObjectId("<document-id>")})'
```

### API

```bash
# Atlas Administration API uses Digest auth with an API key pair; never echo either key.
curl -s --digest -u "$ATLAS_PUBLIC_KEY:$ATLAS_PRIVATE_KEY" \
  "https://cloud.mongodb.com/api/atlas/v2/groups"
curl -s --digest -u "$ATLAS_PUBLIC_KEY:$ATLAS_PRIVATE_KEY" \
  "https://cloud.mongodb.com/api/atlas/v2/groups/<group-id>/clusters"
curl -s --digest -u "$ATLAS_PUBLIC_KEY:$ATLAS_PRIVATE_KEY" \
  "https://cloud.mongodb.com/api/atlas/v2/groups/<group-id>/clusters/<cluster-name>"
curl -s --digest -u "$ATLAS_PUBLIC_KEY:$ATLAS_PRIVATE_KEY" \
  "https://cloud.mongodb.com/api/atlas/v2/groups/<group-id>/databaseUsers"
curl -s --digest -u "$ATLAS_PUBLIC_KEY:$ATLAS_PRIVATE_KEY" \
  "https://cloud.mongodb.com/api/atlas/v2/groups/<group-id>/alerts"
# Data reads and writes use mongosh or a driver over the wire protocol, not the Atlas API.
```

## Safety rules

- Never print secrets: no connection string with credentials, database password, Atlas API key or private key in output or logs.
- Least privilege: use a database user with only the database and role the task needs; read-only for investigation; never use an `atlasAdmin` user for routine work.
- Read before write: find the document or index, then update, delete or create. Show the database, collection, filter and change and get approval before writing.
- Destructive calls (drop a database or collection, `deleteMany`, delete a cluster, remove a database user) need explicit confirmation and a named target.
- Never run `deleteMany({})` or `drop()` without a named target; bound every query with `limit()` and a projection.
- Mask or exclude personal data; never copy production data into a conversation or a development cluster.

## Dirgha here

Dirgha gates each MongoDB call before it runs, records a signed receipt of the allowed or denied action, and scans cluster configuration for public network access, over-broad database users and missing audit or backup settings.

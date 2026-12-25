---
name: saas-jenkins
description: Use when an agent needs to inspect or operate Jenkins - confirm the controller and user, read jobs, builds and console logs, trigger or stop a build, call the Jenkins REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Jenkins

Jenkins is a build automation controller: jobs, builds, queues and console logs are exposed through the Jenkins REST API, and the Jenkins CLI wraps the same operations. An agent reads build state first; triggering, stopping or deleting a job is a write.

## When to use

- Confirm the controller URL and the user behind the API token.
- Read jobs, builds, queue items, parameters and console logs.
- Trigger a parameterized build, stop a running build or disable a job after review.
- Not for: deleting jobs, changing global security, credentials or script approval without a human owner.

## Preconditions

- Credentials come from a Jenkins user and API token in the environment (`JENKINS_URL`, `JENKINS_USER`, `JENKINS_API_TOKEN`). Never print the API token, password or session cookie.
- Confirm the controller and identity first: `java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" who-am-i`.
- Least privilege: use a dedicated user with only the job permissions the task needs; prefer read-only for investigation.
- CLI: Jenkins CLI (`jenkins-cli.jar` from the controller). API: Jenkins REST API (`$JENKINS_URL/.../api/json`).

## Commands

### CLI

```bash
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" version
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" who-am-i
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" list-jobs
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" get-job "<job>"
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" build "<job>" -s -v
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" console "<job>" <build>
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" disable-job "<job>"
java -jar jenkins-cli.jar -s "$JENKINS_URL" -auth "$JENKINS_USER:$JENKINS_API_TOKEN" enable-job "<job>"
```

### API

```bash
# Use the user and API token with curl; never echo the token.
curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" "$JENKINS_URL/api/json?tree=jobs[name,color]"
curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" "$JENKINS_URL/job/<job>/api/json"
curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" "$JENKINS_URL/job/<job>/<build>/api/json"
curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" "$JENKINS_URL/job/<job>/<build>/consoleText"
curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" "$JENKINS_URL/queue/api/json"
# Writes: fetch a crumb first, then POST to the exact job or build.
CRUMB=$(curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" "$JENKINS_URL/crumbIssuer/api/json" | jq -r '.crumb')
curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" -H "Jenkins-Crumb: $CRUMB" \
  -X POST "$JENKINS_URL/job/<job>/build"
curl -s -u "$JENKINS_USER:$JENKINS_API_TOKEN" -H "Jenkins-Crumb: $CRUMB" \
  -X POST "$JENKINS_URL/job/<job>/<build>/stop"
```

## Safety rules

- Never print secrets: no API token, password, crumb cookie or credential value in output or logs.
- Least privilege: use a dedicated user with only the job permissions the task needs; prefer read-only for investigation; never use an admin account for routine work.
- Read before write: read the job, build and parameters, then trigger, stop or disable. Show the job, branch, parameters and reason and get approval before writing.
- Destructive calls (delete a job, stop a build, disable a job, wipe the workspace) need explicit confirmation and a named target.
- Never change global security, credentials, agent configuration or script approval without a human owner.
- Treat console logs and build artifacts as sensitive; redact secrets before quoting them.

## Dirgha here

Dirgha gates each Jenkins call before it runs, records a signed receipt of the allowed or denied action, and scans job configuration for unsafe script approvals, over-broad credentials and unpinned plugins.

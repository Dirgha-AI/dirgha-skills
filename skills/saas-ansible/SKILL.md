---
name: saas-ansible
description: Use when an agent needs to inspect or change hosts with Ansible - confirm the inventory and limit, run check-mode playbooks, read facts and job output, call the Automation Controller API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Ansible

Ansible configures hosts over SSH or WinRM from an inventory and playbooks; Ansible Automation Platform (AWX or Automation Controller) runs the same playbooks as jobs behind a REST API. An agent confirms the inventory, target hosts and limit before running anything.

## When to use

- Confirm the inventory, target hosts and connection before any command.
- Read inventory, facts, playbook syntax and task lists.
- Run a playbook in check mode with `--diff` and a `--limit` for review.
- Read job templates, jobs and job output from Automation Controller.
- Not for: running a playbook against all hosts, changing credentials or vault keys, or editing inventory without a human owner.

## Preconditions

- Credentials come from SSH keys or the controller's OAuth token in the environment; never print passwords, vault passwords, private keys or `ansible-vault view` output.
- Confirm the inventory and target first: `ansible-inventory -i <inventory> --graph` and `ansible <group> -i <inventory> --list-hosts`.
- Least privilege: use a dedicated automation user with sudo only for the tasks needed; prefer check mode for investigation; never use a root SSH key for routine work.
- CLI: `ansible`, `ansible-playbook`, `ansible-inventory`, `ansible-galaxy`, `ansible-lint` (`ansible --version`). API: Automation Controller REST API (`https://<controller>/api/v2/...`) with `Authorization: Bearer $AAP_TOKEN`.

## Commands

### CLI

```bash
ansible --version
ansible-inventory -i <inventory> --graph
ansible-inventory -i <inventory> --list
ansible all -i <inventory> -m ping
ansible <group> -i <inventory> -m setup -a 'filter=ansible_distribution*'
ansible-playbook -i <inventory> <playbook.yml> --syntax-check
ansible-playbook -i <inventory> <playbook.yml> --list-tasks
ansible-playbook -i <inventory> <playbook.yml> --check --diff --limit <host>
ansible-galaxy collection list
ansible-lint <playbook.yml>
# Writes: run check mode first; show the diff and get approval.
ansible-playbook -i <inventory> <playbook.yml> --limit <host>
```

### API

```bash
# Automation Controller: OAuth2 token; never echo it.
curl -s -H "Authorization: Bearer $AAP_TOKEN" "https://<controller>/api/v2/me"
curl -s -H "Authorization: Bearer $AAP_TOKEN" "https://<controller>/api/v2/inventories?page_size=20"
curl -s -H "Authorization: Bearer $AAP_TOKEN" "https://<controller>/api/v2/hosts?page_size=20"
curl -s -H "Authorization: Bearer $AAP_TOKEN" "https://<controller>/api/v2/job_templates?page_size=20"
curl -s -H "Authorization: Bearer $AAP_TOKEN" "https://<controller>/api/v2/jobs?page_size=20"
curl -s -H "Authorization: Bearer $AAP_TOKEN" "https://<controller>/api/v2/jobs/<job-id>/stdout?format=txt"
# Launch a job template: read the template and limit first; show the request and get approval.
curl -s -X POST -H "Authorization: Bearer $AAP_TOKEN" -H "Content-Type: application/json" \
  "https://<controller>/api/v2/job_templates/<template-id>/launch/" \
  -d '{"limit":"<host>","extra_vars":{"<var>":"<value>"}}'
curl -s -X POST -H "Authorization: Bearer $AAP_TOKEN" \
  "https://<controller>/api/v2/jobs/<job-id>/cancel/"
```

## Safety rules

- Never print secrets: no password, vault password, private key, `ansible-vault view` output or job output containing a secret.
- Least privilege: use a dedicated automation user with sudo only for the tasks needed; prefer check mode for investigation; never use a root SSH key for routine work.
- Read before write: syntax-check, list tasks, run `--check --diff` with `--limit`, then show the diff and get approval before a real run.
- Destructive calls (delete hosts, inventories, credentials or job templates, cancel a job, run against all hosts) need explicit confirmation and a named target.
- Never disable host-key checking or `become` safeguards; never store vault passwords in playbooks or inventory.
- Bound every run with `--limit`; never run a playbook against `all` in production without a human owner.

## Dirgha here

Dirgha gates each Ansible run and controller call before it executes, records a signed receipt of the allowed or denied action, and scans playbooks, inventory and job output for exposed secrets, unsafe tasks and unbounded host targets.

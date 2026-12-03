# Service secrets in the vault, access in the password manager

**Every secret a service uses lives in its deployment repository's encrypted vault (an Ansible vault), in git: database passwords, encryption and app keys, admin passwords, OIDC client secrets, API tokens a service holds, whole secret files such as `rclone.conf`. The password manager, 1Password, holds only what lets a person or Ansible in, and values Ansible sets fresh on every run: the vault's password, deployment SSH keys, root passwords, shared credentials Ansible writes to both ends, logins for people. Losing any one machine, the one that deploys included, loses no secret and no access.** Decided 2026-11-02; changed 2026-12-03: service secrets only in the vault, no copy in 1Password.

```mermaid
flowchart LR
  PM[("1Password<br/>one vault per scope")]
  PM -- "vault password, SSH key<br/>(op.sh)" --> C["the machine<br/>that deploys"]
  G[("git: encrypted vault,<br/>.env.example")] --> C
  C -- "renders .env" --> S["servers"]
```

A machine that deploys needs a clone and access to 1Password, nothing else. The clone holds every service secret, encrypted; 1Password holds the password that opens it and the keys that reach the servers.

## Why

The servers of the business could only be maintained from one development machine: the Ansible vault's password and the deployment SSH key existed in a file there and nowhere else. Losing that machine would have locked every server out of its own configuration. The homelab had found the same in October 2026 and moved its secrets to 1Password first; the business followed on 2026-11-02.

On 2026-11-23 a session looked in the first vaults it could read, took a stale login with a matching name and got refused. The right login was in another scope's vault. It then removed a proxy rule on the wrong diagnosis before anyone found the real cause.

On 2026-12-03, after 1Password was consolidated (one vault per scope, one service account on the one machine that reads it, stale logins archived), the copy of every vault value in 1Password was dropped:

- **Git keeps every old value.** A backup restored years later needs the keys and passwords it was made with; the vault's history has them, and the backup carries that day's rendered `.env` files too. A copy in 1Password only holds today's value.
- **A second copy drifts.** Two places that hold the same value disagree sooner or later, and nobody knows which one is right.
- **The copy costs.** Writing every value on every run spends the 1Password request budget and makes a deploy need a token that can write.
- **It adds nothing for access.** The vault in git plus its password in 1Password already lets any machine with 1Password open it.

## How

- **A service's secret goes into the vault before it is used:** a generated database password, an app or encryption key, an OIDC client secret, a provider's API token the service holds, a whole secret file. Never only in a file on one machine, a terminal's scrollback or a chat; never in 1Password instead.
- **1Password holds what gets someone in:** the vault's password, deployment SSH keys, root passwords, recovery codes and unseal keys a tool prints once, a service account's token, logins for people, and credentials Ansible sets fresh on every run and writes to both ends. Ansible may read these live, through the repository's one wrapper script (`op.sh`); `ansible.cfg` names the script, not a file.
- **Ansible never reads a service secret live from 1Password.** A playbook that needs one reads it from the vault.
- **One vault per scope** (the homelab, the business); a different owner (another legal entity) gets one of its own. Logins of retired vaults that might still be needed go into one archive vault, out of the way of a search.
- **One service account per machine that deploys,** reading the vaults that machine's work needs; 1Password can't change a service account's vaults later, so a change is a new account. Any other machine signs in through the 1Password app.
- **No 1Password token on any server or guest.** A server gets its secrets rendered into its `.env` by the deploy.
- **A server's `.env`** is rendered from the vault on every run. A value the server writes itself goes back into the vault.
- **A backup repository's key is changed on the repository first.** For restic: `restic key add` (or `restic key passwd`) on the repository, check that the new key opens it, and only then change the value in the vault. Changing only the value locks you out of every snapshot kept from before.
- **An API token an app returns over MCP** at the person's request reaches the chat once, by their choice; it goes at once where it belongs (the vault if a service holds it, 1Password if a person uses it), and is revoked if the chat may be shared.
- **Reading from 1Password:** `op item get --format json` (never `op read` for a value that must stay byte-exact; it appends a newline), `--cache=false`, values through a 0600 file, never on a command line or in output.
- **Finding a credential:** before using one, search by name in every vault the machine can reach, with one command that prints only vault, name, type and date (`op-find <word>`). When more than one item could fit, ask which.
- **A login that should work and fails:** suspect the credential first. Stop retrying, search again, and change no proxy rule, setting or account because of it.
- **Names:** `<product> <user or purpose>`, such as `Grafana admin` or `Mail API key deploy`, in 1Password and as vault variables alike. A bare product name is only for a product with one credential.
- **The check:** from a machine with no local secrets, a clone plus 1Password can run the deployment's dry run.
- **A secret file is never `source`d to read it,** and its content never reaches the output. Many hold the bare value, and the shell prints it in its error. Read it inside the program that uses it, or compare hashes. `wc -c` says whether there is something in it.

## Rules out

- A secret, password file or key that exists only on one machine.
- A token, password or key pasted into a chat, an issue or a command line.
- Secrets committed unencrypted; a vault whose password is not in 1Password.
- A service's secret kept in 1Password, or read live from 1Password by a playbook.
- A copy of the vault's values in 1Password (a mirror).
- A 1Password token on a server or a guest.
- Changing a backup repository's key in the vault before the repository has the new key.
- Using the first credential whose name fits, without searching every reachable vault.
- Changing infrastructure because a login failed, before a wrong credential is ruled out.
- `source`, `.` or `cat` on a secret file.

## Reference

The business's deployment repository (ADR 0002: the vault password and the deployment key in 1Password, read through `scripts/op.sh` and `scripts/vault-pass.sh`; its `roles/vault_mirror`, the copy into 1Password, is still to be removed) and the homelab's (ADR-0104, ADR-0110, ADR-0112, ADR-0309, ADR-0312: one vault, one service account). Both repositories are private.

# Terraform Advanced practice

This is an independent practice environment, not an official exam or a replica
of its grading. The [exam orientation](https://developer.hashicorp.com/terraform/tutorials/pro-cert/adv-orientation)
describes independent, multi-task labs in a Linux environment, graded against
configuration, state, and real infrastructure. It also describes multiple-choice
questions. The [learning path](https://developer.hashicorp.com/terraform/tutorials/pro-cert/adv-study)
and [content list](https://developer.hashicorp.com/terraform/tutorials/pro-cert/adv-review)
are the authoritative scope; their HCP Terraform objective is multiple-choice
only. This project has no multiple-choice engine.

## Quick start

Requires Python 3, Git, and Terraform 1.4 or newer. The local labs use the built-in
`terraform_data` provider, so they do not require AWS credentials or provider
downloads.

```sh
python3 practice/lab list
python3 practice/lab start refactor
cd .practice/workspaces/refactor
cat TASKS.md
# Edit the configuration; use terraform plan and terraform apply.
cd ../../..
python3 practice/lab check refactor
```

The other local labs are `csv-rules` and `remote-state`. Start each by name and
read its `TASKS.md`. For `remote-state`, work inside the `app` subdirectory.
Start prepares and applies any prerequisite state; it does not solve the lab.
Checks validate, plan, and inspect applied state and outputs. A failed or
unapplied plan is not a pass. Checks are limited to the specified observable
requirements, not a guarantee of exam readiness.

Each lab has its own persistent directory under `.practice/workspaces/`.
Starting an existing lab is refused, rather than overwriting work. To retry,
first save anything you need, then manually remove that specific workspace and
start it again. The `.practice/` directory is ignored by Git; it can contain
state and credentials, so protect it and do not share it. The original source
challenges and your notes are not modified.

### Optional container

From the repository root, with Docker (or replace `docker` with `podman`):

```sh
docker build -t terraform-practice -f practice/Dockerfile practice
docker run --rm -it --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$PWD:/workspace" -w /workspace terraform-practice
python3 practice/lab list
python3 practice/lab start csv-rules
cd .practice/workspaces/csv-rules
cat TASKS.md
```

The image includes Terraform, Python, Bash, and Vim. It needs network access to
build; AWS exercises also need provider downloads and AWS API access. The bind
mount makes the **entire repository**, including notes, available to the
container, and changes persist on the host. On SELinux systems the mount may
need an appropriate label (for example `:Z`); follow your local security policy.
The image is a convenience shell, not a security boundary or an AWS simulator.
No AWS credentials are intentionally mounted or passed by this command.

## Original AWS challenges

The eight course challenges are preserved as supplied. To work on one without
editing the original:

```sh
python3 practice/lab start challenge-8
cd .practice/workspaces/challenge-8
cat Readme.md
```

Follow its base-resource setup, tasks, and cleanup instructions. Some start with
intentionally broken configuration; challenge 1's `tfvars.json` is not
automatically loaded by Terraform. Historical examples, provider versions,
AMIs and region assumptions may need adjustment. Exercises involving IAM
credentials and roles do not work faithfully in the local labs. These AWS
challenges have **manual assessment only**; `check` does not grade them.
Copies contain the current contents of Git-tracked challenge files only, excluding
`.aws` directories; untracked solutions, state, and credentials are not copied.

**Use a dedicated, expendable AWS account**, never a production account.
The challenges may create billable resources, IAM users, access keys, roles,
and permissive policies. Check the identity, account, region, permissions,
quotas, and costs before **every** apply. Set budget alerts. Terraform state,
generated credential files, and outputs can contain secrets. Never commit or
share them. A container does not prevent real cloud changes.

The container command above deliberately does not mount `~/.aws` or forward
credential environment variables. To use AWS, authenticate explicitly in your
chosen execution environment with short-lived, least-privilege credentials
for the dedicated account; do not put credentials in the image or repository.
On the host, existing AWS environment variables and profiles may be picked up
automatically, so verify them before running any AWS challenge. Some older
tasks explicitly require creating access keys or credential files; understand
and revoke those keys when done.

Destroy resources from **each Terraform root** used by the challenge, in the
appropriate dependency order, including any base folder and remote state
resources. Resources removed from state, deleted state files, failed applies,
and resources left after partial imports will not necessarily be destroyed by
Terraform. Check the AWS console for leftovers, revoke generated credentials,
and inspect billing. Do not delete the workspace or state until cleanup is
verified. Some challenges intentionally remove state or resources from state;
keep a secure inventory and backup before doing so.

## Study map

| Objective | Practice here | Further study |
| --- | --- | --- |
| Lifecycle, state, import, drift | `refactor`; AWS challenges 1, 2, 5 | [Import lab](https://developer.hashicorp.com/terraform/tutorials/pro-cert/adv-import-block-AWS), [resource lifecycle](https://developer.hashicorp.com/terraform/tutorials/state/resource-lifecycle) |
| Expressions, types, validation, data sources | `csv-rules`; AWS challenges 4, 5, 7, 8 | [Expressions](https://developer.hashicorp.com/terraform/language/expressions), [tests](https://developer.hashicorp.com/terraform/language/tests) |
| Collaborative workflows and remote state | `remote-state`; AWS challenge 5 | [Automation](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform), [remote state](https://developer.hashicorp.com/terraform/language/state/remote-state-data) |
| Modules and refactoring | `refactor`; AWS challenges 2, 3, 5 | [Module refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) |
| Providers, aliases, credentials | AWS challenges 3, 6 | [Providers in modules](https://developer.hashicorp.com/terraform/language/modules/develop/providers) |
| HCP Terraform (multiple-choice only) | Self-study | [HCP Terraform](https://developer.hashicorp.com/terraform/cloud-docs), [policy enforcement](https://developer.hashicorp.com/terraform/cloud-docs/policy-enforcement) |

Your `TFnotes.md` sections on the professional exam, modules, multiple
providers, state, and expressions informed these labs. Check older notes
against current documentation; for example, the state-removal command is
`terraform state rm`, and changing state or disabling locking is not a safe
default. The official exam allows Terraform and limited provider documentation,
but not exam-preparation tutorials or general search. For exam-style practice,
use only those permitted references, work the labs in any order, and avoid
looking at the checker or notes until afterward.

## Verify the lab runner

From the repository root, run `python3 -m unittest discover -s practice/tests`.
Tests use temporary directories and real local Terraform state; they do not
touch AWS or your practice workspaces.

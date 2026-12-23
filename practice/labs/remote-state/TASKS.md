# Share data between configurations

The `network` configuration has already been applied with a local state file.
Work in `app`; do not copy the network values into your configuration.

1. Add `data.terraform_remote_state.network` using the `local` backend and path
   `../network/terraform.tfstate`.
2. Output the network's `subnet_cidrs` map from the app root.
3. Create `terraform_data.app` with its `input` set to the app subnet CIDR
   obtained from the remote state.
4. Plan and apply in `app`, then run the check from the repository root.

This demonstrates sharing state across separate roots. The backend is local
for safety; it does not simulate remote service authentication, locking, or
access controls. A consumer of remote state can access the whole state snapshot,
not only its outputs.

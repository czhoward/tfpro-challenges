# Refactor without replacement

The two `terraform_data.service` instances are already applied. Treat their IDs
as infrastructure that must not be replaced.

1. Move the resource into a child module at `./modules/services`. Call it
   `services`; keep the resource name `service` and its `for_each` keys.
2. Move the existing state addresses into that module using `moved` blocks or
   the state CLI. Do not destroy or recreate either instance.
3. Keep the root output `service_ids` as a map of service names to IDs. Use a
   child-module output to expose the IDs.
4. Plan, apply, and check. A subsequent plan must have no changes.

`terraform_data` is a built-in stand-in, not an AWS service. The check compares
both final addresses and IDs with the initial state.

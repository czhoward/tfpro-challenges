# Dynamic ingress rules

Use the provided `sg.csv`, copied from challenge 8. Build the equivalent of
ingress rules with Terraform expressions and the built-in `terraform_data`
resource; no AWS account is needed.

1. Read and decode the CSV. Include inbound (`in`) rows only. Key each rule by
   its original zero-based CSV row index as a string, not by the non-unique
   `name` column.
2. Map `app` to `10.0.1.0/24`, `database` to `10.0.2.0/24`, and both
   `monitoring` and `anti-virus` to `10.0.3.0/24`.
3. Interpret a single port as both endpoints and a range such as `8081-8085`
   as separate numeric endpoints. Each rule must have exactly the attributes
   `cidr_block`, `from_port`, and `to_port`.
4. Use one `terraform_data.rule` resource block with `for_each`. Set each
   instance's `input` to the corresponding rule object. Expose the map as
   the root output `filtered_data`.
5. Plan, apply, and run the check. A subsequent plan must have no changes.

These are simulated rule objects, not actual network rules.

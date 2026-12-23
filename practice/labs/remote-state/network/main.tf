terraform {
  required_version = ">= 1.4.0"
}

resource "terraform_data" "subnet" {
  for_each = {
    app      = "10.0.1.0/24"
    database = "10.0.2.0/24"
  }

  input = each.value
}

output "subnet_cidrs" {
  value = { for name, subnet in terraform_data.subnet : name => subnet.output }
}

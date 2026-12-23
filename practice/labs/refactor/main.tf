terraform {
  required_version = ">= 1.4.0"
}

resource "terraform_data" "service" {
  for_each = {
    api    = "frontend"
    worker = "jobs"
  }

  input = each.value
}

output "service_ids" {
  value = { for name, service in terraform_data.service : name => service.id }
}

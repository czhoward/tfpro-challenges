import contextlib
import importlib.machinery
import importlib.util
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
loader = importlib.machinery.SourceFileLoader("lab", str(ROOT / "practice" / "lab"))
spec = importlib.util.spec_from_loader(loader.name, loader)
lab = importlib.util.module_from_spec(spec)
loader.exec_module(lab)


@unittest.skipUnless(shutil.which("terraform"), "Terraform is required")
class LabIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.original_root, self.original_workspaces = lab.ROOT, lab.WORKSPACES
        self.addCleanup(self.restore_paths)
        lab.ROOT = Path(self.temp.name)
        lab.WORKSPACES = lab.ROOT / ".practice" / "workspaces"
        shutil.copytree(ROOT / "practice" / "labs", lab.ROOT / "practice" / "labs")
        (lab.ROOT / "challenge-8").mkdir()
        shutil.copyfile(ROOT / "challenge-8" / "sg.csv", lab.ROOT / "challenge-8" / "sg.csv")

    def restore_paths(self):
        lab.ROOT, lab.WORKSPACES = self.original_root, self.original_workspaces

    def run_check(self, name):
        with contextlib.redirect_stdout(io.StringIO()):
            return lab.check(name)

    def apply(self, directory):
        lab.terraform(directory, "apply", "-auto-approve", "-input=false", "-no-color", capture=True)

    def test_refactor_checks_original_ids_and_no_overwrite(self):
        lab.start("refactor")
        root = lab.WORKSPACES / "refactor"
        self.assertEqual(self.run_check("refactor"), 1)
        with self.assertRaises(RuntimeError):
            lab.start("refactor")
        module = root / "modules" / "services"
        module.mkdir(parents=True)
        (module / "main.tf").write_text("""
resource "terraform_data" "service" {
  for_each = { api = "frontend", worker = "jobs" }
  input = each.value
}
output "ids" {
  value = { for name, service in terraform_data.service : name => service.id }
}
""")
        (root / "main.tf").write_text("""
module "services" {
  source = "./modules/services"
}
moved {
  from = terraform_data.service
  to = module.services.terraform_data.service
}
output "service_ids" {
  value = module.services.ids
}
""")
        lab.initialize(root)
        self.apply(root)
        self.assertEqual(self.run_check("refactor"), 0)
        module_file = module / "main.tf"
        original = module_file.read_text()
        module_file.write_text(original.replace("frontend", "changed"))
        self.apply(root)
        self.assertEqual(self.run_check("refactor"), 1)
        module_file.write_text(original)
        self.apply(root)
        ids_path = root / ".initial-ids.json"
        ids = json.loads(ids_path.read_text())
        ids['terraform_data.service["api"]'] = "different"
        ids_path.write_text(json.dumps(ids))
        self.assertEqual(self.run_check("refactor"), 1)

    def test_csv_rules_checks_outputs_resources_and_drift(self):
        lab.start("csv-rules")
        root = lab.WORKSPACES / "csv-rules"
        self.assertEqual(self.run_check("csv-rules"), 1)
        (root / "main.tf").write_text("""
locals {
  rows = csvdecode(file("${path.module}/sg.csv"))
  cidrs = { app = "10.0.1.0/24", database = "10.0.2.0/24",
            monitoring = "10.0.3.0/24", anti-virus = "10.0.3.0/24" }
  rules = {
    for index, row in local.rows : tostring(index) => {
      cidr_block = local.cidrs[row.cidr_block]
      from_port = tonumber(split("-", row.port)[0])
      to_port = tonumber(element(split("-", row.port), length(split("-", row.port)) - 1))
    } if row.direction == "in"
  }
}
resource "terraform_data" "rule" {
  for_each = local.rules
  input = each.value
}
output "filtered_data" { value = local.rules }
""")
        self.apply(root)
        self.assertEqual(self.run_check("csv-rules"), 0)
        (root / "main.tf").write_text((root / "main.tf").read_text().replace("10.0.3.0/24", "10.0.4.0/24"))
        self.apply(root)
        self.assertEqual(self.run_check("csv-rules"), 1)

    def test_remote_state_requires_data_source(self):
        lab.start("remote-state")
        root = lab.WORKSPACES / "remote-state" / "app"
        self.assertEqual(self.run_check("remote-state"), 1)
        (root / "main.tf").write_text("""
data "terraform_remote_state" "network" {
  backend = "local"
  config = { path = "../network/terraform.tfstate" }
}
resource "terraform_data" "app" {
  input = data.terraform_remote_state.network.outputs.subnet_cidrs.app
}
output "subnet_cidrs" {
  value = data.terraform_remote_state.network.outputs.subnet_cidrs
}
""")
        self.apply(root)
        self.assertEqual(self.run_check("remote-state"), 0)

    def test_aws_copy_excludes_state_and_credentials(self):
        source = lab.ROOT / "challenge-2"
        shutil.copytree(ROOT / "challenge-2", source)
        subprocess.run(["git", "init", "-q", str(lab.ROOT)], check=True)
        subprocess.run(["git", "-C", str(lab.ROOT), "add", "challenge-2"], check=True)
        (source / ".aws").mkdir()
        (source / ".aws" / "credentials").write_text("private")
        (source / "terraform.tfstate").write_text("private")
        (source / ".terraform").mkdir()
        (source / ".terraform" / "cache").write_text("private")
        lab.start("challenge-2")
        target = lab.WORKSPACES / "challenge-2"
        self.assertTrue((target / "terraform.tfvars.json").is_file())
        self.assertFalse((target / ".aws").exists())
        self.assertFalse((target / "terraform.tfstate").exists())
        self.assertFalse((target / ".terraform").exists())
        with self.assertRaises(RuntimeError):
            lab.check("challenge-2")


if __name__ == "__main__":
    unittest.main()

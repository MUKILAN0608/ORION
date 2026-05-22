# ORION cloud-native infrastructure skeleton
# Extend with your cloud provider (GCP/AWS/Azure)

terraform {
  required_version = ">= 1.3"
}

variable "project_name" {
  type    = string
  default = "orion"
}

variable "region" {
  type    = string
  default = "us-central1"
}

output "orion_stack" {
  value = {
    project     = var.project_name
    region      = var.region
    components  = ["backend", "frontend", "kafka", "redis", "neo4j-aura"]
    expansion   = true
    description = "ORION self-optimizing scientific intelligence ecosystem"
  }
}

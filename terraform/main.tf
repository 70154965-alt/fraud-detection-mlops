terraform {
  required_version = ">= 1.5.0"
}

variable "app_name" {
  type    = string
  default = "fraud-detection-api"
}

variable "image_tag" {
  type    = string
  default = "fraud-detection-api:1.0"
}

variable "replicas" {
  type    = number
  default = 3
}

variable "node_port" {
  type    = number
  default = 30081
}

output "deployment_plan" {
  value = {
    name      = "${var.app_name}-svc"
    port      = 8000
    node_port = var.node_port
    replicas  = var.replicas
    image     = var.image_tag
  }
}

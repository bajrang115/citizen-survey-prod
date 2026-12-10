variable "aws_region" {
  type    = string
  default = "ap-southeast-2"
}

variable "environment" {
  type        = string
  description = "stage, dev, or prod"
}

variable "cluster_version" {
  type    = string
  default = "1.36"
}

variable "vpc_cidr" {
  type    = string
  default = "10.40.0.0/16"
}

variable "node_instance_types" {
  type    = list(string)
  default = ["t3.medium"]
}

variable "node_min_size" {
  type    = number
  default = 2
}

variable "node_max_size" {
  type    = number
  default = 4
}

variable "db_instance_class" {
  type    = string
  default = "db.t3.micro"
}

variable "db_multi_az" {
  type    = bool
  default = false
}

variable "db_name" {
  type    = string
  default = "surveydb"
}

variable "db_username" {
  type    = string
  default = "surveyadmin"
}

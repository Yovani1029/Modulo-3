variable "aws_region" {
  description = "Región de AWS"
  type        = string
  default     = "us-east-1"
}

variable "dynamodb_table_name" {
  description = "Nombre de la tabla DynamoDB compartida (creada por Módulo 1)"
  type        = string
  default     = "parcial3"
}

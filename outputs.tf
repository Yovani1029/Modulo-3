output "api_endpoint" {
  description = "Endpoint del API Gateway del Módulo 3 (estadísticas)"
  value       = aws_apigatewayv2_api.api.api_endpoint
}

output "stats_url_example" {
  description = "Ejemplo de uso sin filtro"
  value       = "${aws_apigatewayv2_api.api.api_endpoint}/stats/{shortCode}"
}

output "stats_url_with_date_filter" {
  description = "Ejemplo de uso con filtro de fecha"
  value       = "${aws_apigatewayv2_api.api.api_endpoint}/stats/{shortCode}?date=YYYY-MM-DD"
}

output "lambda_function_name" {
  description = "Nombre de la Lambda de estadísticas"
  value       = aws_lambda_function.estadisticas.function_name
}

output "lambda_function_arn" {
  description = "ARN de la Lambda de estadísticas"
  value       = aws_lambda_function.estadisticas.arn
}

output "dynamodb_table_used" {
  description = "Tabla DynamoDB referenciada (solo lectura)"
  value       = var.dynamodb_table_name
}
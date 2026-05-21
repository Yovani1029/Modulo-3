# Módulo 3 — Servicio de Estadísticas

Sistema acortador de URLs — Parcial 3

## Descripción

Recibe un `shortCode`, consulta DynamoDB en modo **solo lectura** y retorna estadísticas: total de visitas, fechas de visita y URL original. Soporta filtro opcional por fecha.

## Arquitectura

```
GET /stats/{shortCode}?date=YYYY-MM-DD (opcional)
     │
     ▼
API Gateway (HTTP API)
     │
     ▼
Lambda (Python 3.12)
     │
     └─► DynamoDB: GetItem (solo lectura)
```

## Endpoints

### Sin filtro — todas las estadísticas
```
GET /stats/{shortCode}
```
**Response:**
```json
{
  "shortCode": "4DulAl",
  "originalUrl": "https://google.com",
  "createdAt": "2026-05-20T20:51:23.115388",
  "totalVisits": 5,
  "visitDates": [
    "2026-05-20T20:51:51.123456+00:00",
    "2026-05-20T21:00:00.000000+00:00"
  ]
}
```

### Con filtro por fecha
```
GET /stats/{shortCode}?date=2026-05-20
```
**Response:**
```json
{
  "shortCode": "4DulAl",
  "originalUrl": "https://google.com",
  "createdAt": "2026-05-20T20:51:23.115388",
  "totalVisits": 5,
  "filteredByDate": "2026-05-20",
  "visitsOnDate": 3,
  "visitDates": [
    "2026-05-20T20:51:51.123456+00:00",
    "2026-05-20T21:00:00.000000+00:00",
    "2026-05-20T22:15:00.000000+00:00"
  ]
}
```

### Códigos de respuesta

| Caso | HTTP |
|------|------|
| Éxito | 200 |
| No encontrado | 404 |
| Fecha inválida | 400 |
| Error interno | 500 |

## Variables de entorno (Lambda)

| Variable | Valor |
|----------|-------|
| `DYNAMODB_TABLE_NAME` | `parcial3` |

## Permisos IAM

Este módulo tiene permisos de **solo lectura**:
- `dynamodb:GetItem` — consultar estadísticas

**NO** puede modificar, crear ni eliminar datos.

## Despliegue

```bash
# 1. Copiar .terraform del M1 o M2 (si hay problema de red)
# 2. Inicializar
terraform init

# 3. Revisar
terraform plan

# 4. Desplegar
terraform apply
```

## Prueba

```powershell
# Sin filtro
Invoke-WebRequest -Uri "https://<api-m3>.execute-api.us-east-1.amazonaws.com/stats/4DulAl" -UseBasicParsing

# Con filtro por fecha
Invoke-WebRequest -Uri "https://<api-m3>.execute-api.us-east-1.amazonaws.com/stats/4DulAl?date=2026-05-20" -UseBasicParsing
```

## Coordinación con el grupo

| Dato | Valor |
|------|-------|
| Tabla DynamoDB | `parcial3` |
| Región | `us-east-1` |
| Endpoint M1 | `https://0rwxznbvqe.execute-api.us-east-1.amazonaws.com/shorten` |
| Endpoint M2 | `https://z3h834s8a1.execute-api.us-east-1.amazonaws.com/{shortCode}` |
| Endpoint M3 | Generado al hacer `terraform apply` |

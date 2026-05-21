import json
import os
import boto3
from datetime import datetime, timezone
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
TABLE_NAME = os.environ.get('DYNAMODB_TABLE_NAME', 'parcial3')
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    print("Event received:", json.dumps(event))

    path_params = event.get('pathParameters') or {}
    short_code = path_params.get('shortCode')

    # Fallback para HTTP API v2 (rawPath)
    if not short_code:
        raw_path = event.get('rawPath', '')
        parts = raw_path.strip('/').split('/')
        if len(parts) >= 2 and parts[0] == 'stats':
            short_code = parts[1] or None

    # Sin shortCode → retornar todas las URLs
    if not short_code:
        try:
            response = table.scan()
            items = response.get('Items', [])
            return build_response(200, {
                'total': len(items),
                'urls': [{
                    'shortCode': item.get('shortCode'),
                    'originalUrl': item.get('originalUrl'),
                    'visits': int(item.get('visits', 0)),
                    'createdAt': item.get('createdAt')
                } for item in items]
            })
        except Exception as e:
            return build_response(500, {'error': f'Error interno: {str(e)}'})

    query_params = event.get('queryStringParameters') or {}
    date_filter = query_params.get('date')

    try:
        response = table.get_item(Key={'shortCode': short_code})
        item = response.get('Item')

        if not item:
            return build_response(404, {'error': f'No se encontró el código: {short_code}'})

        visit_dates = item.get('visitDates', [])
        total_visits = int(item.get('visits', 0))

        if date_filter:
            try:
                datetime.strptime(date_filter, '%Y-%m-%d')
                filtered_dates = [d for d in visit_dates if d.startswith(date_filter)]
                visits_on_date = len(filtered_dates)

                return build_response(200, {
                    'shortCode': short_code,
                    'originalUrl': item.get('originalUrl'),
                    'createdAt': item.get('createdAt'),
                    'visits': total_visits,
                    'totalVisits': total_visits,
                    'filteredByDate': date_filter,
                    'visitsOnDate': visits_on_date,
                    'visitDates': filtered_dates
                })

            except ValueError:
                return build_response(400, {
                    'error': 'Formato de fecha inválido. Use YYYY-MM-DD (ej: 2026-05-20)'
                })

        return build_response(200, {
            'shortCode': short_code,
            'originalUrl': item.get('originalUrl'),
            'createdAt': item.get('createdAt'),
            'visits': total_visits,
            'totalVisits': total_visits,
            'visitDates': visit_dates
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        return build_response(500, {'error': f'Error interno del servidor: {str(e)}'})


def build_response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'GET,OPTIONS'
        },
        'body': json.dumps(body)
    }
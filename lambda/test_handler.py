import os
os.environ['AWS_ACCESS_KEY_ID'] = 'testing'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'testing'
os.environ['AWS_SECURITY_TOKEN'] = 'testing'
os.environ['AWS_SESSION_TOKEN'] = 'testing'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'
os.environ['DYNAMODB_TABLE_NAME'] = 'parcial3-test'

import json
import boto3
from moto import mock_aws
from handler import lambda_handler


def create_table(dynamodb):
    dynamodb.create_table(
        TableName='parcial3-test',
        KeySchema=[{'AttributeName': 'shortCode', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'shortCode', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    return dynamodb.Table('parcial3-test')


@mock_aws
def test_stats_exitoso():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = create_table(dynamodb)
    table.put_item(Item={
        'shortCode': 'abc123',
        'originalUrl': 'https://google.com',
        'createdAt': '2026-05-20T00:00:00',
        'visits': 5,
        'visitDates': ['2026-05-20T10:00:00', '2026-05-20T11:00:00']
    })
    event = {'pathParameters': {'shortCode': 'abc123'}, 'queryStringParameters': {}}
    response = lambda_handler(event, {})
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert body['totalVisits'] == 5
    assert body['shortCode'] == 'abc123'


@mock_aws
def test_stats_no_encontrado():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    create_table(dynamodb)
    event = {'pathParameters': {'shortCode': 'noexiste'}, 'queryStringParameters': {}}
    response = lambda_handler(event, {})
    assert response['statusCode'] == 404


@mock_aws
def test_sin_short_code():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    create_table(dynamodb)
    event = {'pathParameters': {}, 'queryStringParameters': {}}
    response = lambda_handler(event, {})
    assert response['statusCode'] == 200


@mock_aws
def test_filtro_por_fecha():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = create_table(dynamodb)
    table.put_item(Item={
        'shortCode': 'abc123',
        'originalUrl': 'https://google.com',
        'createdAt': '2026-05-20T00:00:00',
        'visits': 3,
        'visitDates': ['2026-05-20T10:00:00', '2026-05-19T10:00:00']
    })
    event = {
        'pathParameters': {'shortCode': 'abc123'},
        'queryStringParameters': {'date': '2026-05-20'}
    }
    response = lambda_handler(event, {})
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert body['visitsOnDate'] == 1


@mock_aws
def test_cors_headers():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    create_table(dynamodb)
    event = {'pathParameters': {'shortCode': 'noexiste'}, 'queryStringParameters': {}}
    response = lambda_handler(event, {})
    assert response['headers']['Access-Control-Allow-Origin'] == '*'
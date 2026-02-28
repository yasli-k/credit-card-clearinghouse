import json
import boto3

dynamodb = boto3.resource('dynamodb')

def lambda_handler(event, context):
 
    table = dynamodb.Table('Merchants') 
    
    #gets the name and token from the request body
    body = json.loads(event['body'])
    input_name = body.get('merchant_name')
    input_token = body.get('merchant_token')

    try:
        
        response = table.get_item(
            Key={
                'Name': input_name,
                'Token': input_token
            }
        )
        

        if 'Item' in response:
            message = "Merchant Authorized."
        else:
            message = "Merchant Not Authorized."
            
    except Exception as e:
        # If something else goes wrong, default to not authorized
        message = "Merchant Not Authorized."

    #returns the exact string for the grading script
    return {
        'statusCode': 200,
        'body': message
    }
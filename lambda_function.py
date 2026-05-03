import json
import boto3
import urllib3
import uuid

dynamodb = boto3.resource('dynamodb')
http = urllib3.PoolManager(timeout=15.0)

def lambda_handler(event, context):
    merchants_table = dynamodb.Table('Merchants')
    log_table = dynamodb.Table('Transaction') 
    
    try:
        body = json.loads(event['body'])
        print(f"RAW INCOMING DATA: {body}")
        

        raw_cc = str(body.get('cc_number', body.get('cc_num', body.get('card_num', '0000'))))
        cc_num = raw_cc.replace(" ", "").replace("-", "")
        
        
        if cc_num == '0000' or len(cc_num) < 4:
            return {
                'statusCode': 400, 
                'body': 'Invalid: bad or missing card info'
            }
            
        last_4 = cc_num[-4:] 
        
        
        customer_name = body.get('card_holder', body.get('customer_name', 'Unknown'))
        
        merchant = body.get('merchant_name')
        token = body.get('merchant_token')
        target_bank = body.get('bank')
        amount = body.get('amount')
        
        try:
            float_amount = float(amount)
        except:
            float_amount = 0.0
            
        timestamp = body.get('timestamp')

        response = merchants_table.get_item(Key={'Name': merchant, 'Token': token})
        if 'Item' not in response:
            return {'statusCode': 200, 'body': 'Merchant Not Authorized.'}

        url = ""
        payload = {}
        headers = {'Content-Type': 'application/json'}
        
        if target_bank == "Jeffs Bank":
            url = "https://9q350g4063.execute-api.us-west-2.amazonaws.com/default/handleTransaction"
            payload = {
                "cch_name": "kanimba_cch",
                "cch_token": "3wmwh50L",
                "card_holder": customer_name, 
                "card_num": cc_num,
                "exp_date": body.get('exp_date'),
                "cvv": body.get('cvv'),
                "card_zip": body.get('card_zip'),
                "txn_type": body.get('card_type'),
                "merchant": merchant,
                "amount": amount,
                "timestamp": timestamp
            }
            
        elif target_bank == "Tophers Bank":
            url = "https://lp4uqktsqg.execute-api.us-west-2.amazonaws.com/default/doRequest"
            # Topher requires withdrawal to be a boolean True/False
            payload = {
                "cch_name": "ykanimba_cch",
                "cch_token": "N4dH2eWq",
                "card_number": cc_num,
                "cvv": body.get('cvv'),
                "exp_date": body.get('exp_date'),
                "amount": float_amount,
                "transaction_type": body.get('card_type'),
                "merchant_name": merchant,
                "withdrawal": True 
            }
            
        elif target_bank == "Wild West Bank":
            url = "https://l25ft7pzu5wpwm3xtskoiks6rm0javto.lambda-url.us-west-2.on.aws/"
            payload = {
                "cch_name": "kanimba_cch",
                "cch_token": "b9V3mS7R",
                "account_holder_name": customer_name, 
                "account_number": cc_num,
                "transaction_type": "withdrawal",
                "card_type": body.get('card_type'),
                "amount": amount
            }
            
        elif target_bank == "Calibear Bank":
            url = "https://api.calibear.credit/transaction/"
            # CaliBear needs the API key in the header, not the body
            headers['x-api-key'] = "credential_token_9t7e8g8jdp0lvsnujza7tz0"
            payload = {
                "clearinghouse_id": "kanimbag_y_cch",
                "card_number": cc_num,
                "amount": float_amount,
                "transaction_type": "withdrawal",
                "merchant_name": merchant
            }
            
        elif target_bank == "Josephs Bank":
            url = "https://yt1i4wstmb.execute-api.us-west-2.amazonaws.com/default/transact"
            payload = {
                "cch_name": "ykanimba",
                "cch_token": "l8rSaDMN79AaV1MwlTbWBL8qSVUZ4Ghw",
                "account_num": "ACCT000000", 
                "card_num": cc_num,
                "exp_date": body.get('exp_date'),
                "cvv": body.get('cvv'),
                "amount": amount,
                "type": body.get('card_type'),
                "merchant": merchant
            }
            
        elif target_bank == "Corbins Bank":
            url = "https://xbu6ixwga4.execute-api.us-west-2.amazonaws.com/default/handleTransaction"
            # Corbin requires username/password in headers
            headers['username'] = "ykanimba"
            headers['password'] = "yTl4_lx;AB?+q>cP" 
            payload = {
                "account_num": cc_num,
                "cvv": body.get('cvv'),
                "exp_date": body.get('exp_date'),
                "amount": amount,
                "transaction_type": "withdrawal",
                "card_type": body.get('card_type')
            }
        else:
            return {'statusCode': 200, 'body': 'Declined - Unsupported Bank'}

        data = json.dumps(payload).encode('utf-8')
        final_status = "Error"

        try:
            res = http.request('POST', url, body=data, headers=headers, retries=False)
            
            try:
                reply = json.loads(res.data.decode('utf-8'))
                
                # Check for Topher's specific 'outcome' structure
                if target_bank == "Tophers Bank" and "outcome" in reply:
                     final_status = f"{reply.get('outcome')} - {reply.get('message', '')}"
                else:
                     final_status = reply.get('message', 'Declined')
            except:
                # Fallback if their JSON is broken
                final_status = "Declined - Bank Server Error"

        except urllib3.exceptions.TimeoutError:
            final_status = 'Declined - Bank Timeout'
            
        except Exception as e:
            final_status = 'Declined - Network Error'

        # 4. LOG THE TRANSACTION
        log_entry = {
            'TransactionId': str(uuid.uuid4()), 
            'Merchant': merchant,
            'Bank': target_bank,
            'Last4': last_4,
            'Amount': str(amount),
            'DateTime': timestamp,
            'Status': final_status
        }
        log_table.put_item(Item=log_entry)

        return {'statusCode': 200, 'body': final_status}

    except Exception as e:
        return {'statusCode': 200, 'body': f'Error: {str(e)}'}
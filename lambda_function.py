import json
import boto3
import urllib3
import uuid

dynamodb = boto3.resource('dynamodb')
http = urllib3.PoolManager(timeout=5.0)

def lambda_handler(event, context):
    merchants_table = dynamodb.Table('Merchants')
    log_table = dynamodb.Table('Transaction')

    try:
        body = json.loads(event['body'])
        print(f"RAW INCOMING DATA: {body}")

        # Accept cc_number, cc_num, or card_num
        raw_cc = str(body.get('cc_number', body.get('cc_num', body.get('card_num', ''))))
        cc_num = raw_cc.replace(" ", "").replace("-", "")

        if not cc_num or len(cc_num) < 4:
            return {'statusCode': 200, 'body': 'Declined - Invalid Bank or Card Information.'}

        last_4 = cc_num[-4:]
        customer_name = body.get('card_holder', body.get('customer_name', 'Unknown'))
        merchant = body.get('merchant_name')
        token = body.get('merchant_token')
        target_bank = body.get('bank', '')
        amount = body.get('amount')
        timestamp = body.get('timestamp')

        try:
            float_amount = float(amount)
        except:
            float_amount = 0.0

        # Check merchant credentials
        response = merchants_table.get_item(Key={'Name': merchant, 'Token': token})
        if 'Item' not in response:
            log_txn(log_table, merchant, target_bank, last_4, amount, timestamp, 'Declined - Invalid Merchant Credentials.')
            return {'statusCode': 200, 'body': 'Declined - Invalid Merchant Credentials.'}

        # Normalize bank name — catches "Corbin", "Corbins Bank", "CaliBear", "Calibear Bank", etc.
        bank_key = target_bank.lower().replace(' ', '').replace("'", '')

        url = ""
        payload = {}
        headers = {'Content-Type': 'application/json'}

        if 'jeff' in bank_key:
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

        elif 'topher' in bank_key:
            url = "https://lp4uqktsqg.execute-api.us-west-2.amazonaws.com/default/doRequest"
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

        elif 'wildwest' in bank_key or 'wild' in bank_key:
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

        elif 'calibear' in bank_key or 'cali' in bank_key:
            url = "https://api.calibear.credit/transaction/"
            headers['x-api-key'] = "credential_token_9t7e8g8jdp0lvsnujza7tz0"
            payload = {
                "clearinghouse_id": "kanimbag_y_cch",
                "card_number": cc_num,
                "amount": float_amount,
                "transaction_type": "withdrawal",
                "merchant_name": merchant
            }

        elif 'joseph' in bank_key:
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

        elif 'corbin' in bank_key:
            url = "https://xbu6ixwga4.execute-api.us-west-2.amazonaws.com/default/handleTransaction"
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
            # Unknown bank — JankBank etc.
            log_txn(log_table, merchant, target_bank, last_4, amount, timestamp, 'Error - Bank Not Supported.')
            return {'statusCode': 200, 'body': 'Error - Bank Not Supported.'}

        # Call the bank
        final_status = 'Error - Bank Not Available.'
        try:
            data = json.dumps(payload).encode('utf-8')
            res = http.request('POST', url, body=data, headers=headers, retries=False)
            status_code = res.status

            # Map HTTP status to the 6 required strings ONLY
            if status_code in (200, 201):
                final_status = 'Approved.'
            elif status_code in (401, 403):
                final_status = 'Declined - Invalid Merchant Credentials.'
            elif status_code == 400:
                final_status = 'Declined - Invalid Bank or Card Information.'
            elif status_code == 402:
                final_status = 'Declined - Insufficient Funds.'
            else:
                final_status = 'Error - Bank Not Available.'

        except Exception:
            final_status = 'Error - Bank Not Available.'

        log_txn(log_table, merchant, target_bank, last_4, amount, timestamp, final_status)
        return {'statusCode': 200, 'body': final_status}

    except Exception as e:
        print(f"FATAL ERROR: {str(e)}")
        return {'statusCode': 200, 'body': 'Declined - Invalid Bank or Card Information.'}


def log_txn(log_table, merchant, bank, last4, amount, timestamp, status):
    log_table.put_item(Item={
        'TransactionId': str(uuid.uuid4()),
        'Merchant': str(merchant),
        'Bank': str(bank),
        'Last4': str(last4),
        'Amount': str(amount),
        'DateTime': str(timestamp),
        'Status': status
    })
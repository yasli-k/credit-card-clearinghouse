import requests
import random
import datetime

url = "https://5ynt2pkdth.execute-api.us-west-2.amazonaws.com/default/processCard"

# read the csv file
accounts = []
with open("bank_test_accounts_all_strings.csv", "r") as f:
    lines = f.readlines()[1:] # skip the header row
    for line in lines:
        parts = line.strip().split(',')
        # Strip out any annoying quotation marks from the CSV just in case
        parts = [p.replace('"', '') for p in parts]
        accounts.append(parts)

log_file = open("simulator_log.txt", "w")

for i in range(500):
    # pick a random account
    acct = random.choice(accounts)
    
    # 1. DYNAMICALLY ASSIGN BANK AND CARD TYPE
    customer_name = acct[0]
    target_bank = "Jeffs Bank"
    c_type = "debit" # Default
    
    if "Topher" in customer_name:
        target_bank = "Tophers Bank"
        c_type = "debit"
    elif "Joseph" in customer_name:
        target_bank = "Josephs Bank"
        c_type = "credit"
    elif "Corbin" in customer_name:
        target_bank = "Corbins Bank"
        c_type = "credit"
    elif "CaliBear" in customer_name:
        target_bank = "Calibear Bank"
        c_type = "debit"

    # default payload (a good transaction)
    payload = {
        "bank": target_bank, # NO MORE HARDCODING!
        "merchant_name": "Contact Climbing",
        "merchant_token": "BqzXGsPJ",
        "merchant_bank": "Wild West Bank",
        "merchant_bank_acct": "4545454545454545",
        "customer_name": customer_name,
        "cc_num": acct[1].strip(),
        "card_type": c_type,
        "cvv": acct[3].strip(),
        "amount": str(round(random.uniform(2, 25), 2)),
        "card_zip": acct[4].strip(),
        "exp_date": acct[2].strip(),
        "timestamp": datetime.datetime.now().strftime("%m:%d:%Y %H:%M:%S")
    }

    # randomly mess up the data to test errors
    chance = random.randint(1, 10)
    
    if chance == 1:
        payload["merchant_token"] = "badtoken123"
    elif chance == 2:
        payload["amount"] = "99999.00"
    elif chance == 3:
        payload["cvv"] = "000"
    elif chance == 4:
        payload["exp_date"] = "11/99"
    elif chance == 5:
        payload["customer_name"] = "Wrong Name"
    elif chance == 6:
        if "cc_num" in payload:
            del payload["cc_num"] # missing field

    # send the request
    try:
        res = requests.post(url, json=payload)
        ans = res.text.replace('\n', '').replace('"', '')
    except:
        ans = "Error connecting"

    # format log
    cc = payload.get('cc_num', 'MISSING')
    log_str = f"----------------- Merchant Request: {payload.get('merchant_name')}, {payload.get('merchant_token')}, {payload.get('customer_name')},{payload.get('bank')},{cc},{payload.get('card_type')},{payload.get('card_zip')},${payload.get('amount')}, {payload.get('timestamp')}   Response: {ans} -----------------\n"
    
    print(f"Request {i+1} sent -> {ans}")
    log_file.write(log_str)

log_file.close()
print("done. check simulator_log.txt")
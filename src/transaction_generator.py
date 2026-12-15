import json
import random 
from datetime import datetime, timedelta #timedelta is to add or subtract time intervals +12min -6sec
from pathlib import Path

from src.security import hash_identifier, mask_card_number

def build_transaction(tx_id: str,
                      account_id: str,
                      card_number:str,
                      amount_ngn:float,
                      timestamp:datetime,
                      location: str,
                      ip_addres: str,
                      merchant_id: str,
                      channel: str = "TRANSFER")->dict:
    #sanitized transaction record ready for evaluation
    return{
        "tx_id":tx_id,
        "account_hash":hash_identifier(account_id),
        "masked_card": mask_card_number(card_number),
        "amount_ngn":round(amount_ngn,2),
        "timestamp":timestamp.isoformat(),
        "location":location,
        "ip_address": ip_addres,
        "merchant_id":merchant_id,
        "channel": channel,
    }
def generate_dataset(output_path:str="data/sample_transactions.json")-> list[dict]:
    random.seed(50)
    base_time = datetime(2026,12,14,9,0,0)
    transactions: list[dict] =[]
    normal_locations = ["Lagos, NG","Ota, NG","Abuja, NG","Ibadan, NG"]
    normal_merchants = ["POS_01","POS_02","POS_03","FOOD_01"]
    safe_ips = ["192.168.0.1","192.168.0.9","102.16.0.12","16.210.33.19"]
    
    for i in range(1,26):
        acc_num = f"ACC_{1000 + (i % 5) + 1}"
        card_num = f"5399 8300 4010 {1100 +(i % 5)+1}"
        tx_time = base_time + timedelta(hours= i * 1.4,minutes=random.randint(1,25))
        amount = random.uniform(2500.0, 50000.0)

        transactions.append(build_transaction(tx_id = f"TXN_{1000 + i}",
            account_id = acc_num,
            card_number = card_num,
            amount_ngn = amount,
            timestamp = tx_time,
            location = random.choice(normal_locations),
            ip_addres = random.choice(safe_ips),
            merchant_id = random.choice(normal_merchants),
            channel = random.choice(["TRANSFER","CARD","USSD"])))
        

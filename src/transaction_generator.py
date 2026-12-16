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
        
        #CASE A: VELOCITY BURST (to build 3 rapid transancions in 3 minutes)
        burst_start = base_time +timedelta(hours=6,minutes=10)

        for b in range (3):
            transactions.append(
                build_transaction(
                    tx_id = f"TXN_VEL_{b+1}",
                    account_id="ACC_1002",
                    card_number="5399 8300 4010 1102",
                    amount_ngn=30000 +(b*5000),
                    timestamp= burst_start + timedelta(seconds=b*55),
                    location="Lagos, NG",
                    ip_addres="192.168.0.9",
                    merchant_id="POS_01",
                    channel="CARD",
                )
            )
        # CASE B: GEOGRAPHICAL LOCATION SWITCH AND HIGH VALUE SPIKE IN TRANSACTION AMOUNT
        travel_base = base_time+timedelta(hours= 10)
        transactions.append(build_transaction(
            tx_id="TXN_GEO_1",
            account_id="ACC_1003",
            card_number="5399 8300 4010 1103",
            amount_ngn=28000,
            timestamp=travel_base,
            location="LAGOS, NG",
            ip_addres="102.16.0.12",
            merchant_id="POS_03",
            channel="CARD",
        ))
        transactions.append(build_transaction(
            tx_id="TXN_GEO_2",
            account_id="ACC_1003",
            card_number="5399 8300 4010 1103",
            amount_ngn=88000,
            timestamp=travel_base + timedelta(minutes = 12),
            location="LONDON, NG",
            ip_addres="185.220.104.2",
            merchant_id="POS_INTL_99",
            channel="CARD",
        )
    )
    #CASE C: ODD HOUR HIGH VALUE TRANSACTION +BLACKLISTED MERCHANT/IP
    odd_hour_time = datetime(2026, 12, 15, 2, 15, 0)
    transactions.append(
        build_transaction(
            tx_id="TXN_WATCHLIST_1",
            account_id="ACC_1005",
            card_number="5399 8300 4010 1105",
            amount_ngn=640000.0,
            timestamp=odd_hour_time,
            location="Abuja, NG",
            ip_address="45.133.1.99",
            merchant_id="MERCH_BLACKLIST_07",
            channel="TRANSFER",
        )
    )
    transactions.sort(key=lambda item: item["timestamp"])

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(transactions, indent=2), encoding="utf-8")
    return transactions
if __name__ == "__main__":
    records = generate_dataset()
    print(f"Generated {len(records)} transactions -> data/sample_transactions.json")
        

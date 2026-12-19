from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta


BLACKLISTED_MERCHANTS = {"MERCH_BLACKLIST_07", "MERCH_DRAIN_99"}
BLACKLISTED_IPS = {"45.133.1.99", "192.0.2.250"}

@dataclass
class fraudAssessment:
    tx_id: str
    account_hash: str
    risk_score: int
    decision: str
    triggered_rules:list[str]
    reason: list[str]

class FraudRuleEngine:
    #rule-based scoring engine for chrnonologically ordered transactions
    def __init__(
        self,
        velocity_window_minutes: int = 5,
        velocity_threshold: int = 3,
        hard_amount_limit_ngn: float = 500_000.0,
        spike_multiplier: float = 3.0,
        impossible_travel_minutes: int = 60,
        odd_hour_amount_ngn: float = 250_000.0,
    ) -> None:
        self.velocity_window = timedelta(minutes=velocity_window_minutes)
        self.velocity_threshold = velocity_threshold
        self.hard_amount_limit_ngn = hard_amount_limit_ngn
        self.spike_multiplier = spike_multiplier
        self.impossible_travel_window= timedelta(minutes=impossible_travel_minutes)
        self.odd_hour_amount_ngn = odd_hour_amount_ngn

        #tracks prior transactions per account_hash in chronological order
        self._account_history: dict[str, list[dict]] = defaultdict(list)
        
        def evaluate(self, tx:dict)-> fraudAssessment:
            account_hash = tx["account_hash"]
            amount = float(tx["amount_ngn"])
            tx_time = datetime.fromisoformat(tx["timestamp"])
            location = tx["location"]
            ip_address = tx["ip_address"]
            merchant_id = tx["merchant_id"]

            prior_txs = self._account_history[account_hash]
            score = 0
            triggered_rules:list[str] = []
            reasons: list[str] = []

            #watchlist check(merchant or IP)
            if merchant_id in BLACKLISTED_MERCHANTS or ip_address in BLACKLISTED_IPS:
                score += 80
                triggered_rules.append("WATCHLIST_CHECK")
                reasons.append(f"Transaction involves blacklisted merchant or IP: {merchant_id}, {ip_address}")

            #velocity check(include current tx in rolling window)
            window_start = tx_time - self.velocity_window
            recent_count = 1+ sum(1 for prev in prior_txs if datetime.fromisoformat(prev["timestamp"]) >= window_start)
            if recent_count > self.velocity_threshold:
                score +=50
                triggered_rules.append("VELOCITY_BURST")
                reasons.append(
                    f"{recent_count} transactions within {int(self.velocity_window.total_seconds()/60)} minutes window"
                    )
            
                        #high value spike  
            
                            
            
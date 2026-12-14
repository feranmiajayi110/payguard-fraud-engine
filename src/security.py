import hashlib 
import re
#in-built cryptography for SHA-256 hashes

def mask_card_number(card_number:str)-> str:
    #masking the card number to show only last 4 digits
    digits_only = card_number.replace("-","").replace(" ","") #cleaning card number
    
    if len(digits_only)< 4:
        return "****"               #if card number is less than 4, escape
    last_four = digits_only[-4:]
    return f"****-****-****-{last_four}"        #masked the card to show last 4 digits only

def hash_identifier(value:str, salt: str = "payguard_salt")->str:  
    #salt is used to mix with the value so even if an unothorized person has the cryptographic chart of all common hashes wouldnt be able to guess what it is     
    
    if not value:
        raise ValueError("identifier value cannot be empty.")
    salted_input = f"{salt}:{value.strip()}".encode("utf-8")    #.encode is used to turn the key into a binary that the hashing requires

    return hashlib.sha256(salted_input).hexdigest




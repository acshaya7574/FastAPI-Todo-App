from pwdlib import PasswordHash

ph=PasswordHash.recommended()

def hash_pwd(pwd:str)->str:
    return ph.hash(pwd)

def verify_pwd(pwd:str,stored_hash:str)->str:
    return ph.verify(pwd,stored_hash)



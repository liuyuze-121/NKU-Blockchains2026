from sys import exit
from bitcoin.core import Hash160
from bitcoin.core.script import *
from bitcoin.wallet import CBitcoinSecret
from utils import *
from config import my_private_key, my_public_key, my_address, faucet_address
from ex1 import send_from_P2PKH_transaction


cust1_private_key = CBitcoinSecret(
    'cPjFeQtijArVZFsvnYUrRCVgpq6SDjktt48UPyESa3BSN8i913nr')
cust1_public_key = cust1_private_key.pub
cust2_private_key = CBitcoinSecret(
    'cTH14LNVVW5JqFYu1pWewoLJsrbwnGsC92KEEZfQvHhguK4QFRy1')
cust2_public_key = cust2_private_key.pub
cust3_private_key = CBitcoinSecret(
    'cQnBKoQgyDWD9kZW8VHxKZdidxjvX42vBrccvR4sM5zrwSnWJo1i')
cust3_public_key = cust3_private_key.pub


######################################################################
# TODO: Complete the scriptPubKey implementation for Exercise 2

# You can assume the role of the bank for the purposes of this problem
# and use my_public_key and my_private_key in lieu of bank_public_key and
# bank_private_key.

ex2a_redeem_script = [
    my_public_key,
    OP_CHECKSIGVERIFY,
    OP_1,
    cust1_public_key,
    cust2_public_key,
    cust3_public_key,
    OP_3,
    OP_CHECKMULTISIG
]

ex2a_txout_scriptPubKey = [
    OP_HASH160,
    Hash160(CScript(ex2a_redeem_script)),
    OP_EQUAL
]
######################################################################

if __name__ == '__main__':
    ######################################################################
    # TODO: set these parameters correctly
    amount_to_send = 0.0000098 
    txid_to_spend = (
        '4d2f936ea607ce54a9a66081226a0440b63ce4b861859f6749ad14ab0ad6402a')
    utxo_index = 2
    ######################################################################

    response = send_from_P2PKH_transaction(
        amount_to_send, txid_to_spend, utxo_index,
        ex2a_txout_scriptPubKey)
    print(response.status_code, response.reason)
    print(response.text)

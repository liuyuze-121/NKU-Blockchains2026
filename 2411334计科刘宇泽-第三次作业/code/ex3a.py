from sys import exit
from bitcoin.core import Hash160
from bitcoin.core.script import *

from utils import *
from config import my_private_key, my_public_key, my_address, faucet_address
from ex1 import send_from_P2PKH_transaction


######################################################################
ex3a_redeem_script = CScript([
    OP_2DUP,
    OP_ADD,
    241,
    OP_EQUALVERIFY,
    OP_SUB,
    1335,
    OP_EQUAL,
])

ex3a_txout_scriptPubKey = CScript([
    OP_HASH160,
    Hash160(ex3a_redeem_script),
    OP_EQUAL,
])
######################################################################

if __name__ == '__main__':
    ######################################################################
    # TODO: set these parameters correctly
    amount_to_send = 0.0000098 
    txid_to_spend = (
        '4d2f936ea607ce54a9a66081226a0440b63ce4b861859f6749ad14ab0ad6402a')
    utxo_index = 3
    ######################################################################

    response = send_from_P2PKH_transaction(
        amount_to_send, txid_to_spend, utxo_index,
        ex3a_txout_scriptPubKey)
    print(response.status_code, response.reason)
    print(response.text)

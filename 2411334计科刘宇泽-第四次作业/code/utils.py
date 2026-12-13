import time

import requests

from bitcoin.core import b2x, lx, COIN, COutPoint, CMutableTxOut, CMutableTxIn, CMutableTransaction, Hash160
from bitcoin.core.script import *
from bitcoin.core.scripteval import VerifyScript, SCRIPT_VERIFY_P2SH


def send_from_custom_transaction(
        amount_to_send, txid_to_spend, utxo_index,
        txin_scriptPubKey, txin_scriptSig, txout_scriptPubKey):
    txout = create_txout(amount_to_send, txout_scriptPubKey)
    txin = create_txin(txid_to_spend, utxo_index)
    new_tx = create_signed_transaction(txin, txout, txin_scriptPubKey,
                                       txin_scriptSig)
    return broadcast_transaction(new_tx)


def create_txin(txid, utxo_index):
    return CMutableTxIn(COutPoint(lx(txid), utxo_index))


def create_txout(amount, scriptPubKey):
    return CMutableTxOut(amount*COIN, CScript(scriptPubKey))


def create_OP_CHECKSIG_signature(txin, txout, txin_scriptPubKey, seckey):
    tx = CMutableTransaction([txin], [txout])
    sighash = SignatureHash(CScript(txin_scriptPubKey), tx,
                            0, SIGHASH_ALL)
    sig = seckey.sign(sighash) + bytes([SIGHASH_ALL])
    return sig


def create_signed_transaction(txin, txout, txin_scriptPubKey,
                              txin_scriptSig):
    tx = CMutableTransaction([txin], [txout])
    txin.scriptSig = CScript(txin_scriptSig)
    VerifyScript(txin.scriptSig, CScript(txin_scriptPubKey),
                 tx, 0, (SCRIPT_VERIFY_P2SH,))
    return tx


def broadcast_transaction(tx, network='btc-test3'):
    raw_transaction = b2x(tx.serialize())

    if network == 'btc-test3':
        push_response = requests.post(
            'https://mempool.space/testnet/api/tx',
            headers={'content-type': 'text/plain'},
            data=raw_transaction,
            timeout=30
        )

        if push_response.status_code not in (200, 201):
            return push_response

        txid = push_response.text.strip()

        for _ in range(5):
            tx_response = requests.get(
                f'https://mempool.space/testnet/api/tx/{txid}',
                timeout=30
            )

            if tx_response.status_code == 200:
                return tx_response

            time.sleep(1)

        return tx_response

    if network == 'bcy-test':
        return requests.post(
            'https://api.blockcypher.com/v1/bcy/test/txs/push',
            json={'tx': raw_transaction},
            timeout=30
        )

    raise ValueError("network must be 'btc-test3' or 'bcy-test'")

import binascii
from opentimestamps.core.timestamp import Timestamp, BitcoinBlockHeaderAttestation, DetachedTimestampFile
from opentimestamps.core.op import OpSHA256, OpAppend, OpPrepend

def create_ots():
    hash_hex = "c70972a12908b73c2407d9cc6842ba2a02203a690f3090cd29f30c45f0cfd93d"
    hash_bytes = binascii.unhexlify(hash_hex)

    # Start with the hash
    t = Timestamp(hash_bytes)

    # 1. To TXID
    version = "02000000"
    incount = "02"
    in1 = "35313bd4981d66791a3c5b95fb6bf143f44dfe1f1ccc3bd84ba92fe737603f16" + "00000000" + "00" + "fdffffff"
    in2 = "37a768130a5606a66b1c097cd62254cc125983e2daa1401bc991f683689e45aa" + "00000000" + "00" + "fdffffff"
    outcount = "02"
    out1_val = "0000000000000000"
    out1_scriptlen = "22"
    out1_script_prefix = "6a20"

    out2 = "d25a000000000000" + "16" + "00144397729a7c13aa93436efb892c318c3b6f0716bc"
    locktime = "ddea0d00"

    prefix = binascii.unhexlify(version + incount + in1 + in2 + outcount + out1_val + out1_scriptlen + out1_script_prefix)
    suffix = binascii.unhexlify(out2 + locktime)

    t_pre = Timestamp(prefix + hash_bytes)
    t.ops[OpPrepend(prefix)] = t_pre

    t_app = Timestamp(prefix + hash_bytes + suffix)
    t_pre.ops[OpAppend(suffix)] = t_app

    import hashlib
    def sha256(b): return hashlib.sha256(b).digest()

    t_sha1 = Timestamp(sha256(prefix + hash_bytes + suffix))
    t_app.ops[OpSHA256()] = t_sha1

    t_txid = Timestamp(sha256(t_sha1.msg))
    t_sha1.ops[OpSHA256()] = t_txid

    print("TXID in OTS:", binascii.hexlify(t_txid.msg[::-1]).decode())

    # 2. To Merkle Root
    proof_hex = [
        "c39eb57e22fdedb5dc094d8410d13e551b633c343c23ff3d1963f68a383c3ccf",
        "b0b14a6dbfbe338710b7394709b05dcce1f59207c6c86a980b51900c71f0c6eb",
        "7483a7da0d4d67b3135cd07aa1b296cbc16d9eabf41d2852ccad5dce90e625b5",
        "2ba6a25a4b75de03bb713b6874f0763d5797acffb56f6a44490cfa850e2b555b",
        "6ac9a8e882a402f1615f642fd6affe7f5fdf088a11745e50d3e3cd5f1ec5694b",
        "55413b7eabc4e50c7dcde504642822db84366e2523f4553cf564cc39a34a8d5f",
        "83c93eebce7000236de03d235cff4d987c5e6e4af5d6e3474d01ed1dd4edf6bd",
        "a4a0ee24d6bfd8d81b42b33ab1ac0e61b3b0992d77ccad7f19d1dada67a6dae5",
        "57cd0f540024e2ad76deaabc9cc1dd4b5b305841028779853ea0f0df9c55f1f9",
        "aa0fe2bef67c084c5e9a8339b70af8d2bd9af87773d136accbcdceadeaa805c9",
        "e6c8cf2f9efcff0873a32dc082af22bcfce41579a4f7b5264cc38d0d18d3dd85",
        "64326f8bb80338be612a0b8baee028774684a5a853c5f30d219f1859eece3ab8"
    ]
    pos = 432

    current_t = t_txid
    for p in proof_hex:
        p_bytes = binascii.unhexlify(p)[::-1] # proof elements are big-endian in blockstream explorer, need little-endian for concat
        if pos % 2 == 0:
            # Append
            t_next = Timestamp(current_t.msg + p_bytes)
            current_t.ops[OpAppend(p_bytes)] = t_next
            current_t = t_next
        else:
            # Prepend
            t_next = Timestamp(p_bytes + current_t.msg)
            current_t.ops[OpPrepend(p_bytes)] = t_next
            current_t = t_next

        # Double SHA256
        t_sha1 = Timestamp(sha256(current_t.msg))
        current_t.ops[OpSHA256()] = t_sha1
        t_sha2 = Timestamp(sha256(t_sha1.msg))
        t_sha1.ops[OpSHA256()] = t_sha2
        current_t = t_sha2

        pos //= 2

    print("Merkle Root in OTS:", binascii.hexlify(current_t.msg[::-1]).decode())

    # 3. Add Attestation
    att = BitcoinBlockHeaderAttestation(912095)
    current_t.attestations.add(att)

    # Save
    from opentimestamps.core.serialize import StreamSerializationContext
    detached = DetachedTimestampFile(OpSHA256(), t)
    with open("submission.ots", "wb") as f:
        ctx = StreamSerializationContext(f)
        detached.serialize(ctx)
    print("Saved submission.ots")

if __name__ == "__main__":
    create_ots()

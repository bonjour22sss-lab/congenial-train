import binascii
import hashlib
from opentimestamps.core.timestamp import Timestamp, BitcoinBlockHeaderAttestation, DetachedTimestampFile
from opentimestamps.core.op import OpSHA256, OpAppend, OpPrepend
from opentimestamps.core.serialize import StreamSerializationContext

def create_ots():
    """
    Generates an OpenTimestamps (.ots) file that proves a specific hash was
    included in a Bitcoin transaction and subsequently in a Bitcoin block.
    """

    # The hash provided by the user that was committed in the Bitcoin transaction
    hash_hex = "c70972a12908b73c2407d9cc6842ba2a02203a690f3090cd29f30c45f0cfd93d"
    hash_bytes = binascii.unhexlify(hash_hex)

    # Initialize the OpenTimestamps tree starting with our target hash
    t = Timestamp(hash_bytes)

    # --- PART 1: Reconstruct the path from Hash to Transaction ID (TXID) ---
    # To get from the committed hash to the TXID, we must reconstruct the raw transaction.
    # The TXID is the double-SHA256 of the non-witness parts of the transaction.

    # Transaction metadata (extracted from block explorers)
    version = "02000000"
    incount = "02"
    # Reconstructed inputs (without witness data)
    in1 = "35313bd4981d66791a3c5b95fb6bf143f44dfe1f1ccc3bd84ba92fe737603f16" + "00000000" + "00" + "fdffffff"
    in2 = "37a768130a5606a66b1c097cd62254cc125983e2daa1401bc991f683689e45aa" + "00000000" + "00" + "fdffffff"
    outcount = "02"
    # The first output is an OP_RETURN containing our hash
    out1_val = "0000000000000000"
    out1_scriptlen = "22"
    out1_script_prefix = "6a20" # OP_RETURN (0x6a) followed by PUSH32 (0x20)

    # The rest of the transaction after our hash
    out2 = "d25a000000000000" + "16" + "00144397729a7c13aa93436efb892c318c3b6f0716bc"
    locktime = "ddea0d00"

    # Prefix: everything in the raw TX before our hash
    prefix = binascii.unhexlify(version + incount + in1 + in2 + outcount + out1_val + out1_scriptlen + out1_script_prefix)
    # Suffix: everything in the raw TX after our hash
    suffix = binascii.unhexlify(out2 + locktime)

    # Apply 'prepend' operation in the OTS tree
    t_pre = Timestamp(prefix + hash_bytes)
    t.ops[OpPrepend(prefix)] = t_pre

    # Apply 'append' operation in the OTS tree
    t_app = Timestamp(prefix + hash_bytes + suffix)
    t_pre.ops[OpAppend(suffix)] = t_app

    # Helper for double-SHA256 (standard for Bitcoin IDs)
    def sha256(b): return hashlib.sha256(b).digest()

    # First SHA256 pass
    t_sha1 = Timestamp(sha256(t_app.msg))
    t_app.ops[OpSHA256()] = t_sha1

    # Second SHA256 pass -> results in the TXID
    t_txid = Timestamp(sha256(t_sha1.msg))
    t_sha1.ops[OpSHA256()] = t_txid

    print("TXID in OTS (little-endian):", binascii.hexlify(t_txid.msg).decode())
    print("TXID in OTS (big-endian/normal):", binascii.hexlify(t_txid.msg[::-1]).decode())

    # --- PART 2: Reconstruct the path from TXID to Merkle Root ---
    # The Merkle Root is the root of the tree of TXIDs in the block.
    # We use the Merkle Proof to move up the tree from our TXID to the root.

    # Merkle proof hashes (from blockstream explorer)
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
    # The position (index) of our transaction in the block determines
    # if the proof hash should be prepended or appended at each step.
    pos = 432

    current_t = t_txid
    for p in proof_hex:
        # Explorers show proof hashes in big-endian, but Bitcoin logic uses little-endian
        p_bytes = binascii.unhexlify(p)[::-1]

        if pos % 2 == 0:
            # If position is even, our node is on the left, so we append the proof hash
            t_next = Timestamp(current_t.msg + p_bytes)
            current_t.ops[OpAppend(p_bytes)] = t_next
            current_t = t_next
        else:
            # If position is odd, our node is on the right, so we prepend the proof hash
            t_next = Timestamp(p_bytes + current_t.msg)
            current_t.ops[OpPrepend(p_bytes)] = t_next
            current_t = t_next

        # Each level of the Merkle Tree also uses double-SHA256
        t_sha1 = Timestamp(sha256(current_t.msg))
        current_t.ops[OpSHA256()] = t_sha1
        t_sha2 = Timestamp(sha256(t_sha1.msg))
        t_sha1.ops[OpSHA256()] = t_sha2
        current_t = t_sha2

        # Move up one level in the tree
        pos //= 2

    print("Merkle Root in OTS (big-endian):", binascii.hexlify(current_t.msg[::-1]).decode())

    # --- PART 3: Add Bitcoin Attestation ---
    # Finally, we attach the block height attestation to the Merkle Root.
    # This tells the OTS client that this Merkle Root is found in Bitcoin block 912095.
    att = BitcoinBlockHeaderAttestation(912095)
    current_t.attestations.add(att)

    # --- PART 4: Serialization ---
    # Save the constructed tree as a .ots file
    detached = DetachedTimestampFile(OpSHA256(), t)
    with open("submission.ots", "wb") as f:
        ctx = StreamSerializationContext(f)
        detached.serialize(ctx)
    print("Successfully saved submission.ots")

if __name__ == "__main__":
    create_ots()

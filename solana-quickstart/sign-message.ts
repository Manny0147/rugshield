import {
  generateKeyPair,
  signBytes,
  verifySignature,
  getUtf8Encoder,
  getBase58Decoder,
} from "@solana/kit";

const keys = await generateKeyPair();
const message = getUtf8Encoder().encode("Hello, World!");
const signedBytes = await signBytes(keys.privateKey, message);

const signature = getBase58Decoder().decode(signedBytes);
console.log("Signature:", signature);

const verified = await verifySignature(keys.publicKey, signedBytes, message);
console.log("Verified:", verified);

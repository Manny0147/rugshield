import { existsSync } from "node:fs";
import {
  address,
  createClient,
  generateKeyPairSigner,
  writeKeyPairSigner,
  type Address,
} from "@solana/kit";
import { solanaDevnetRpc } from "@solana/kit-plugin-rpc";
import { signerFromFile } from "@solana/kit-plugin-signer";
import { findAssociatedTokenPda, tokenProgram } from "@solana-program/token";
import { token2022Program } from "@solana-program/token-2022";

if (!existsSync("wallet.json")) {
  await writeKeyPairSigner(await generateKeyPairSigner(true), "wallet.json");
}

export const client = await createClient()
  .use(signerFromFile("wallet.json"))
  .use(solanaDevnetRpc({ rpcUrl: process.env.RPC_URL }))
  .use(tokenProgram())
  .use(token2022Program());

export const USDC_MINT = address(
  "4zMMC9srt5Ri5X14GAgXhaHii3GnPAEERYPJgZJDncDU",
);

/** Returns the token balance for an address, or "0" if its token account is absent. */
export async function tokenBalance(owner: Address, mint: Address = USDC_MINT) {
  const { value: mintInfo } = await client.rpc.getAccountInfo(mint).send();
  if (!mintInfo) {
    throw new Error(`Mint account not found: ${mint}`);
  }

  const [account] = await findAssociatedTokenPda({
    owner,
    mint,
    tokenProgram: mintInfo.owner,
  });
  const { value: accountInfo } = await client.rpc.getAccountInfo(account).send();
  if (!accountInfo) {
    return "0";
  }

  const { value } = await client.rpc.getTokenAccountBalance(account).send();
  return value.uiAmountString;
}

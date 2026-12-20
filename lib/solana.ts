import { createClient } from "@solana/kit";
import { walletSigner } from "@solana/kit-plugin-wallet";

export function createSolanaClient() {
  return createClient().use(walletSigner({ chain: "solana:devnet" }));
}

export type SolanaClient = ReturnType<typeof createSolanaClient>;

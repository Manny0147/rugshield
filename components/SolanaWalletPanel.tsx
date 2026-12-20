"use client";

import {
  useConnect,
  useConnectedWallet,
  useDisconnect,
  useIsWalletReady,
  useWallets,
} from "@solana/kit-plugin-wallet/react";
import { ClientProvider } from "@solana/react";
import { useEffect, useRef, useState } from "react";
import { createSolanaClient, type SolanaClient } from "@/lib/solana";

function SolanaWalletControls({ client }: { client: SolanaClient }) {
  const isReady = useIsWalletReady(client);
  const connected = useConnectedWallet(client);
  const wallets = useWallets(client);
  const {
    dispatch: connect,
    isRunning: isConnecting,
    error: connectError,
  } = useConnect(client);
  const {
    dispatch: disconnect,
    isRunning: isDisconnecting,
    error: disconnectError,
  } = useDisconnect(client);
  const actionError = connectError ?? disconnectError;

  if (!isReady) {
    return (
      <button
        disabled
        className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-zinc-400"
      >
        Loading Solana wallets…
      </button>
    );
  }

  return (
    <div className="flex flex-col items-start gap-1">
      {connected ? (
        <div className="flex items-center gap-3">
          <div className="text-right text-xs">
            <div className="text-zinc-400">{connected.wallet.name}</div>
            <div className="font-mono text-zinc-200">
              {connected.account.address.slice(0, 6)}…
              {connected.account.address.slice(-4)}
            </div>
          </div>
          <button
            onClick={() => disconnect()}
            disabled={isDisconnecting}
            className="rounded-xl border border-white/10 px-3 py-2 text-xs text-zinc-400 hover:bg-white/5 disabled:opacity-50"
          >
            {isDisconnecting ? "Disconnecting…" : "Disconnect Solana"}
          </button>
        </div>
      ) : wallets.length > 0 ? (
        <div className="flex flex-wrap gap-2">
          {wallets.map((wallet) => (
            <button
              key={wallet.name}
              onClick={() => connect(wallet)}
              disabled={isConnecting}
              className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-zinc-200 hover:bg-white/10 disabled:opacity-50"
            >
              {isConnecting ? "Connecting…" : `Connect ${wallet.name}`}
            </button>
          ))}
        </div>
      ) : (
        <span className="text-xs text-zinc-500">No Solana wallet detected</span>
      )}
      {actionError !== undefined && actionError !== null && (
        <p role="alert" className="max-w-64 text-xs text-red-400">
          {actionError instanceof Error
            ? actionError.message
            : "Solana wallet operation failed"}
        </p>
      )}
    </div>
  );
}

export function SolanaWalletPanel() {
  const clientRef = useRef<SolanaClient | null>(null);
  const [client, setClient] = useState<SolanaClient | null>(null);

  useEffect(() => {
    clientRef.current ??= createSolanaClient();
    setClient(clientRef.current);
  }, []);

  if (!client) {
    return (
      <button
        disabled
        className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-zinc-400"
      >
        Loading Solana wallets…
      </button>
    );
  }

  return (
    <ClientProvider client={client}>
      <SolanaWalletControls client={client} />
    </ClientProvider>
  );
}

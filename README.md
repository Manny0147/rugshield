# RugShield

Token risk and honeypot scanner frontend.

Set NEXT_PUBLIC_API_URL to your backend URL for full scans.

The backend exposes `POST /solana/honeypot` for a read-only Solana token route
check. Send `{"mint_address":"<mint>","sol_amount":0.01}`; the optional amount
is denominated in SOL. It checks Jupiter buy and sell quotes without signing or
sending transactions. Quotes indicate route availability only and cannot prove
that token transfers will succeed or detect all sell restrictions. Set
`JUPITER_API_KEY` if your Jupiter API access requires a key.

The wallet panel lists detected Solana wallets and supports MetaMask, Coinbase
Wallet, and injected EVM browser wallets. Set
`NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID` to also enable WalletConnect wallets.


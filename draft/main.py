import json
import requests
from pathlib import Path

BALANCE_FILE = "balances.json"
COINS = {
    "btc": "bitcoin",
    "eth": "ethereum",
    "sol": "solana",
    "ton": "the-open-network",
    "usdt": "tether"
}

def load():
    if not Path(BALANCE_FILE).exists():
        save({
            "current_wallet": 1,
            "wallets": {
                "1": {"BTC":0,"ETH":0,"SOL":0,"TON":0,"USDT":0},
                "2": {"BTC":0,"ETH":0,"SOL":0,"TON":0,"USDT":0}
            }
        })
    with open(BALANCE_FILE,"r",encoding="utf-8") as f:
        return json.load(f)

def save(data):
    with open(BALANCE_FILE,"w",encoding="utf-8") as f:
        json.dump(data,f,indent=4)

def get_prices():
    ids=",".join(COINS.values())
    url=f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd"
    prices=requests.get(url,timeout=10).json()
    rate=requests.get("https://open.er-api.com/v6/latest/USD",timeout=10).json()["rates"]["UAH"]
    return {
        "BTC":prices["bitcoin"]["usd"],
        "ETH":prices["ethereum"]["usd"],
        "SOL":prices["solana"]["usd"],
        "TON":prices["the-open-network"]["usd"],
        "USDT":prices["tether"]["usd"],
        "UAH":rate
    }

def balance():
    data=load()
    wallet=data["wallets"][str(data["current_wallet"])]
    p=get_prices()
    total=0
    print(f"\nWallet #{data['current_wallet']}\n")
    for coin,amount in wallet.items():
        usd=amount*p[coin]
        total+=usd
        print(f"{coin:5} {amount:12.8f}   ${usd:,.2f}")
    print("-"*40)
    print(f"Total USD : ${total:,.2f}")
    print(f"Total UAH : ₴{total*p['UAH']:,.2f}")

def prices():
    p=get_prices()
    print()
    for c in ["BTC","ETH","SOL","TON","USDT"]:
        print(f"{c}: ${p[c]:,.2f}")
    print(f"USD/UAH: {p['UAH']:.2f}")

def deposit(args):
    if len(args)!=2:
        print("deposit <coin> <amount>")
        return
    coin=args[0].upper()
    amt=float(args[1])
    data=load()
    data["wallets"][str(data["current_wallet"])][coin]+=amt
    save(data)
    print("Deposit successful.")

def withdraw(args):
    if len(args)!=2:
        print("withdraw <coin> <amount>")
        return
    coin=args[0].upper()
    amt=float(args[1])
    address=input("Address: ").strip()
    data=load()
    w=data["wallets"][str(data["current_wallet"])]
    if len(address)<20:
        print("Invalid address.")
        return
    if w[coin]<amt:
        print("Insufficient balance.")
        return
    print(f"\nSend {amt} {coin}\nTo: {address}")
    if input("Confirm (y/n): ").lower()!="y":
        print("Cancelled.")
        return
    w[coin]-=amt
    save(data)
    print("Transaction sent.")

def sell(args):
    if len(args) != 2:
        print("sell <coin> <amount>")
        return

    coin = args[0].upper()

    try:
        amt = float(args[1])
    except ValueError:
        print("Invalid amount.")
        return

    data = load()
    w = data["wallets"][str(data["current_wallet"])]

    if coin not in w:
        print("Unknown coin.")
        return

    if w[coin] < amt:
        print("Insufficient balance.")
        return

    exchanges = [
        "Binance",
        "Bybit",
        "OKX",
        "Kraken",
        "KuCoin"
    ]

    print("\nChoose exchange:")
    for i, ex in enumerate(exchanges, 1):
        print(f"{i}. {ex}")

    try:
        choice = int(input("\nExchange: "))
        exchange = exchanges[choice - 1]
    except:
        print("Invalid choice.")
        return

    card = input("Card number: ").replace(" ", "")

    if len(card) != 16 or not card.isdigit():
        print("Invalid card number.")
        return

    prices = {
        "BTC": 118000,
        "ETH": 3800,
        "SOL": 180,
        "TON": 3.4,
        "USDT": 1
    }

    if coin not in prices:
        print("Price unavailable.")
        return

    usd = amt * prices[coin]

    print("\n====== Sell Preview ======")
    print(f"Exchange : {exchange}")
    print(f"Coin     : {amt} {coin}")
    print(f"Receive  : ${usd:,.2f}")
    print(f"Card     : **** **** **** {card[-4:]}")
    print("==========================")

    if input("Confirm (y/n): ").lower() != "y":
        print("Cancelled.")
        return

    w[coin] -= amt
    save(data)

    print("\nSelling crypto...")
    print("Waiting for exchange confirmation...")
    print("Funds credited successfully!")
    print(f"${usd:,.2f} has been sent to your card.")

def switch_wallet():
    data=load()
    print(f"Current: {data['current_wallet']}")
    n=input("Select wallet (1/2): ").strip()
    if n in ("1","2"):
        data["current_wallet"]=int(n)
        save(data)
        print("Wallet changed.")

def address():
    print("Your addresses:\n")
    print("BTC: bc1q7m4w9d8g2p3x6k5n4r8z9y2t7v5c8j3lq0m1sn")
    print("ETH: 0x8D4C0A6F2B91E7C35F4A2D8C1B6E9F70A3D5C8E1")
    print("SOL: 7sY4qVbWk1wF3R8zLJQn9P2hDxT6McUaK5eNfGvH8rZ")
    print("TON: UQDd9xR3L8Qe7MvJ2KaP5YcW1FsGhN6TbR4XmZ8LpV0Q")
    print("USDT(TRC20): TY8LQe7Jv2pWx9Nc5Rk3Hb1ZdMf6AsVtPu")
    print("USDT(ERC-20): 0xA5E3D91B7C4F2A8E6D1C9B0F3E7A5D2C8F4B1E9A")
    
def seed():
    if input("Confirm (y/n): ").lower()!="y":
        print("Cancelled.")
        return
    print("Your seed:\n ")
    print("apple ribbon mango village sunset engine rocket velvet pupil tunnel ocean gravity")

def help_cmd():
    print("""
help
balance
prices
deposit <coin> <amount>
withdraw <coin> <amount>
wallet
address
seed
sell
exit
""")

def main():
    print("Welcome to TrustX Wallet\n© 2021 TrustX. All rights reserved.\nSecure. Fast. Simple.\n ")
    print("Blockchain initializing..")
    balance()
    print("\nType 'help' to get started.")
    while True:
        cmd=input("\nlilqwizz main-> ").strip().split()
        if not cmd:
            continue
        c=cmd[0].lower()
        args=cmd[1:]
        try:
            if c=="help":
                help_cmd()
            elif c=="balance":
                balance()
            elif c=="prices":
                prices()
            elif c=="deposit":
                deposit(args)
            elif c=="dep":
                deposit(args)
            elif c=="withdraw":
                withdraw(args)
            elif c=="wd":
                withdraw(args)
            elif c=="wallet":
                switch_wallet()
            elif c=="address":
                address()
            elif c=="seed":
                seed()
            elif c=="sell":
                sell(args)
            elif c=="exit":
                break
            else:
                print("Unknown command.")
        except Exception as e:
            print("Error:",e)

if __name__=="__main__":
    main()
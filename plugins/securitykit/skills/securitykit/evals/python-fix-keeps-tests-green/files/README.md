# Wallet API (Flask)

A small payments wallet. Users sign up, log in, send money to each other, redeem promo codes, download monthly
statements and set an avatar from a URL. SQLite for storage.

    pip install -r requirements.txt
    python -m wallet.app          # http://127.0.0.1:5000
    pytest                        # tests

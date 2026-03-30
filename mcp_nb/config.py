# Norges Bank SDMX API config
BASE_URL = "https://data.norges-bank.no"
API_PREFIX = "/api"

# Default settings
DEFAULT_FORMAT = "sdmx-json"
DEFAULT_LOCALE = "en"
USER_AGENT = "NorgesBank-MCP/1.0 (gervilabs.com)"
REQUEST_TIMEOUT_SECONDS = 30
SERVER_PORT = 8007

# Currency aliases for convenience tool
CURRENCY_ALIASES = {
    "dollar": "USD",
    "us dollar": "USD",
    "usd": "USD",
    "euro": "EUR",
    "eur": "EUR",
    "pound": "GBP",
    "sterling": "GBP",
    "gbp": "GBP",
    "yen": "JPY",
    "jpy": "JPY",
    "swedish": "SEK",
    "sek": "SEK",
    "danish": "DKK",
    "dkk": "DKK",
    "swiss": "CHF",
    "franc": "CHF",
    "chf": "CHF",
    "canadian": "CAD",
    "cad": "CAD",
    "australian": "AUD",
    "aud": "AUD",
    "icelandic": "ISK",
    "isk": "ISK",
    "yuan": "CNY",
    "renminbi": "CNY",
    "cny": "CNY",
    "zloty": "PLN",
    "pln": "PLN",
    "rupee": "INR",
    "inr": "INR",
    "real": "BRL",
    "brl": "BRL",
    "won": "KRW",
    "krw": "KRW",
    "rand": "ZAR",
    "zar": "ZAR",
    "lira": "TRY",
    "try": "TRY",
    "nzd": "NZD",
    "kiwi": "NZD",
    "singapore": "SGD",
    "sgd": "SGD",
    "hong kong": "HKD",
    "hkd": "HKD",
    "peso": "MXN",
    "mxn": "MXN",
    "forint": "HUF",
    "huf": "HUF",
    "koruna": "CZK",
    "czk": "CZK",
    "twi": "TWI",
    "trade-weighted": "TWI",
    "i44": "I44",
    "import-weighted": "I44",
}

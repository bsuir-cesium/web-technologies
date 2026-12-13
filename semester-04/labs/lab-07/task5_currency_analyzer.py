import argparse
from dataclasses import dataclass

import requests


@dataclass
class RateResult:
    source: str
    rate: float


def query_exchangerate_host(frm: str, to: str) -> float:
    r = requests.get(
        "https://api.exchangerate.host/convert",
        params={"from": frm, "to": to, "amount": 1},
        timeout=20,
    )
    r.raise_for_status()
    return float(r.json()["result"])


def query_open_er_api(frm: str, to: str) -> float:
    r = requests.get(f"https://open.er-api.com/v6/latest/{frm}", timeout=20)
    r.raise_for_status()
    return float(r.json()["rates"][to])


def query_frankfurter(frm: str, to: str) -> float:
    r = requests.get(
        "https://api.frankfurter.app/latest", params={"from": frm, "to": to}, timeout=20
    )
    r.raise_for_status()
    return float(r.json()["rates"][to])


def query_floatrates(frm: str, to: str) -> float:
    r = requests.get(f"https://www.floatrates.com/daily/{frm.lower()}.json", timeout=20)
    r.raise_for_status()
    return float(r.json()[to.lower()]["rate"])


def query_ecb(frm: str, to: str) -> float:
    r = requests.get("https://api.frankfurter.app/latest", params={"from": "EUR"}, timeout=20)
    r.raise_for_status()
    rates = r.json()["rates"]
    frm_per_eur = 1.0 if frm == "EUR" else 1 / float(rates[frm])
    to_per_eur = 1.0 if to == "EUR" else 1 / float(rates[to])
    return frm_per_eur / to_per_eur


def query_nbrb(frm: str, to: str) -> float:
    r = requests.get("https://api.nbrb.by/exrates/rates?periodicity=0", timeout=20)
    r.raise_for_status()
    rows = r.json()
    byn_per_curr = {"BYN": 1.0}
    for row in rows:
        byn_per_curr[row["Cur_Abbreviation"]] = float(row["Cur_OfficialRate"]) / float(
            row["Cur_Scale"]
        )
    return byn_per_curr[frm] / byn_per_curr[to]


def query_nbu(frm: str, to: str) -> float:
    r = requests.get(
        "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json", timeout=20
    )
    r.raise_for_status()
    rows = r.json()
    uah_per_curr = {"UAH": 1.0}
    for row in rows:
        uah_per_curr[row["cc"]] = float(row["rate"])
    return uah_per_curr[frm] / uah_per_curr[to]


def query_cbr(frm: str, to: str) -> float:
    r = requests.get("https://www.cbr-xml-daily.ru/daily_json.js", timeout=20)
    r.raise_for_status()
    payload = r.json()
    rub_per_curr = {"RUB": 1.0}
    for _, data in payload["Valute"].items():
        rub_per_curr[data["CharCode"]] = float(data["Value"]) / float(data["Nominal"])
    return rub_per_curr[frm] / rub_per_curr[to]


def query_nbp(frm: str, to: str) -> float:
    r = requests.get("https://api.nbp.pl/api/exchangerates/tables/A?format=json", timeout=20)
    r.raise_for_status()
    rows = r.json()[0]["rates"]
    pln_per_curr = {"PLN": 1.0}
    for row in rows:
        pln_per_curr[row["code"]] = float(row["mid"])
    return pln_per_curr[frm] / pln_per_curr[to]


def query_privatbank(frm: str, to: str) -> float:
    r = requests.get(
        "https://api.privatbank.ua/p24api/pubinfo?exchange&coursid=11&json", timeout=20
    )
    r.raise_for_status()
    rows = r.json()
    rates_buy: dict[str, float] = {}
    for row in rows:
        ccy = row.get("ccy")
        base = row.get("base_ccy")
        if ccy and base == "UAH":
            rates_buy[ccy] = float(row["sale"])
    rates_buy["UAH"] = 1.0
    return rates_buy[frm] / rates_buy[to]


def find_best_rate(frm: str, to: str) -> None:
    from collections.abc import Callable

    frm = frm.upper()
    to = to.upper()
    sources: dict[str, Callable[[], float]] = {
        "exchangerate.host": lambda: query_exchangerate_host(frm, to),
        "open.er-api.com": lambda: query_open_er_api(frm, to),
        "frankfurter.app": lambda: query_frankfurter(frm, to),
        "floatrates.com": lambda: query_floatrates(frm, to),
        "ecb (via euro base)": lambda: query_ecb(frm, to),
        "nbrb.by": lambda: query_nbrb(frm, to),
        "bank.gov.ua": lambda: query_nbu(frm, to),
        "cbr-xml-daily.ru": lambda: query_cbr(frm, to),
        "api.nbp.pl": lambda: query_nbp(frm, to),
        "privatbank.ua": lambda: query_privatbank(frm, to),
    }

    successful: list[RateResult] = []
    for source, fn in sources.items():
        try:
            rate = fn()
            successful.append(RateResult(source=source, rate=rate))
            print(f"{source:22} -> {rate:.6f}")
        except Exception as exc:
            print(f"{source:22} -> failed ({exc})")

    if not successful:
        raise RuntimeError("No source returned rates")

    def get_rate(x: RateResult) -> float:
        return x.rate

    best = max(successful, key=get_rate)
    print("-" * 50)
    print(f"Pair: {frm}/{to}")
    print(f"Successful sources: {len(successful)}/{len(sources)}")
    print(f"Best rate: 1 {frm} = {best.rate:.6f} {to}")
    print(f"Best source: {best.source}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze at least 10 currency rate sources and find best exchange rate."
    )
    parser.add_argument("from_currency", help="Base currency (e.g. USD)")
    parser.add_argument("to_currency", help="Target currency (e.g. EUR)")
    args = parser.parse_args()
    find_best_rate(args.from_currency, args.to_currency)


if __name__ == "__main__":
    main()

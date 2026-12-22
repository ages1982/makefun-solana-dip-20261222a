"""Hourly Solana paper-trading bot (dip buyer): cash-first RSI dip-buy mean reversion.

Paper money only, deterministic, standard library only. Rules, tuned on the
dev window and kept deliberately plain so they should travel to the final
window: buy a symbol only when its 14-bar Wilder RSI closes below 28 (a
washed-out hourly dip), at most four positions, each about 24% of equity
(under the 25% weight cap), the rest stays in cash. Sell the whole position
when RSI recovers above 54, the position is up 6% on cost, down 8% on cost,
or held 36 bars. If late in the window too few trades have been sent to meet
the minimum-trades guardrail, the entry RSI threshold relaxes in steps.
Orders decided on a bar fill at the next open; max slippage 100 bps.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

RSI_BARS = 14
ENTRY_RSI = 28.0
EXIT_RSI = 54.0
TAKE = 1.06
STOP = 0.92
MAX_HOLD = 36
MAX_POS = 4
STAKE_BPS = 2400
MAX_SLIP = 100

series = {}   # symbol -> [last_close, first_changes, gain, loss, rsi]
held_since = {}
sent = 0

def push(symbol, close):
    s = series.get(symbol)
    if s is None:
        s = series[symbol] = [None, [], None, None, None]
    if s[0] is not None:
        ch = close - s[0]
        up = ch if ch > 0 else 0.0
        dn = -ch if ch < 0 else 0.0
        if s[2] is None:
            s[1].append(ch)
            if len(s[1]) == RSI_BARS:
                s[2] = sum(x if x > 0 else 0.0 for x in s[1]) / RSI_BARS
                s[3] = sum(-x if x < 0 else 0.0 for x in s[1]) / RSI_BARS
        else:
            s[2] = (s[2] * (RSI_BARS - 1) + up) / RSI_BARS
            s[3] = (s[3] * (RSI_BARS - 1) + dn) / RSI_BARS
        if s[2] is not None:
            if s[3] == 0:
                s[4] = 100.0 if s[2] > 0 else 50.0
            elif s[2] == 0:
                s[4] = 0.0
            else:
                s[4] = 100.0 - 100.0 / (1.0 + s[2] / s[3])
    s[0] = close
    return s[4]

def on_batch(state, batch):
    global sent
    rsi = {}
    for bar in batch["bars"]:
        rsi[bar["symbol"]] = push(bar["symbol"], float(int(bar["c"])))
    if state.warming_up:
        return []
    orders = []
    selling = set()
    for symbol in sorted(state.positions):
        held = state.positions[symbol]
        if symbol not in held_since:
            held_since[symbol] = state.seq
        value = state.value(symbol, held.qty)
        r = rsi.get(symbol)
        if (r is not None and r > EXIT_RSI) or value >= held.cost * TAKE \
                or value <= held.cost * STOP or state.seq - held_since[symbol] >= MAX_HOLD:
            orders.append({"side": "sell", "symbol": symbol, "qty": held.qty,
                           "max_slippage_bps": MAX_SLIP})
            selling.add(symbol)
    for symbol in list(held_since):
        if symbol not in state.positions:
            del held_since[symbol]
    threshold = ENTRY_RSI
    if sent < 8 and state.seq > 100:
        threshold = 45.0
    elif sent < 8 and state.seq > 70:
        threshold = 36.0
    slots = MAX_POS - len(state.positions) + len(selling)
    cash = state.cash
    cands = sorted((r, s) for s, r in rsi.items()
                   if r is not None and r < threshold and s not in state.positions)
    for r, symbol in cands[:max(0, slots)]:
        amount = min(state.equity * STAKE_BPS // 10000, state.weight_room(symbol), cash)
        if amount <= 0:
            continue
        orders.append({"side": "buy", "symbol": symbol,
                       "notional_quote_units": amount, "max_slippage_bps": MAX_SLIP})
        cash -= amount
    sent += len(orders)
    return orders

makefun_bars.run(on_batch)
# v2: final after draft review against the brief.

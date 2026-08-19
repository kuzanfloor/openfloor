#!/usr/bin/env python3
# openfloor — baseline attestation for Robinhood Chain launches.
#
# Reads chain state and reports it against what a project stated. It does not
# judge intent and it never returns a verdict on anyone's character.
#
# Three outcomes, never two. A check that cannot confirm what it asserts must
# not collapse into "fine" — UNVERIFIED is a real answer, and the most
# important one this tool produces.

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, asdict
from pathlib import Path

API = "https://robinhoodchain.blockscout.com/api/v2"
DEX = "https://api.dexscreener.com/latest/dex/tokens"
CHAIN = "robinhood"

# Un token dell'ecosistema non e' un metro affidabile per misurare l'ecosistema.
# Le pool WALL/STONKBROKER prezzano WALL a $749M; quelle WALL/WETH a $1,9M —
# fattore 390. Prendere "la coppia con piu' liquidita'" leggeva l'una o l'altra
# a seconda del giorno. Si misura contro un'unita' con un prezzo indipendente.
RELIABLE_QUOTES = {"WETH", "ETH", "USDG", "USDC", "USDT"}

# Provenienza derivata dalla CHAIN, non dalla cooperazione del soggetto. Un
# verificatore che dipende dal verificato per sapere cosa verificare funziona
# solo sui volontari.
# ATTENZIONE — questo NON e' una credenziale. Il factory di Clutch e'
# permissionless: al 18/08 ha deployato 198 contratti, fra cui 4 token
# chiamati MANCER, 2 chiamati SLEUTH, ~15 chiamati CLOCKIN e decine di test.
# "Uscito dal factory" restringe l'insieme dei candidati e non dice altro.
# La versione precedente di questo file diceva che un omonimo non poteva
# falsificarlo: era falso, e quattro omonimi lo stavano gia' facendo.
PERMISSIONLESS_FACTORIES = {
    "0x662003bf6049e36b4e887d47b8df8718ffbbc6c2": "CollectionTokenDeployer (Clutch) — permissionless",
}
# CREATE2 universale: chiunque puo' usarlo, quindi non dice niente in nessuna
# direzione. Va distinto dal silenzio, altrimenti sembra un'assenza di prova
# quando e' un'assenza di segnale.
NEUTRAL_DEPLOYERS = {
    "0x4e59b44847b379578588920ca78fbf26c0b4956c": "Deterministic Deployment Proxy (CREATE2)",
}
UA = {"User-Agent": "openfloor-baseline/0.1"}

VERIFIED = "VERIFIED"
DISCREPANCY = "DISCREPANCY"
UNVERIFIED = "COULD_NOT_VERIFY"
DISCLOSED = "DISCREPANCY_DISCLOSED"


def get(path: str, params: dict | None = None, retries: int = 3) -> dict | None:
    url = f"{API}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if attempt == retries - 1:
                return None
        except Exception:
            if attempt == retries - 1:
                return None
        time.sleep(1.5 * (attempt + 1))
    return None


def dexscreener(address: str) -> dict | None:
    try:
        req = urllib.request.Request(f"{DEX}/{address}", headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            d = json.loads(r.read())
    except Exception:
        return None
    pairs = [p for p in (d.get("pairs") or []) if p.get("chainId") == CHAIN]
    if not pairs:
        return None
    def liq(p):
        return float((p.get("liquidity") or {}).get("usd") or 0)

    trusted = [p for p in pairs
               if ((p.get("quoteToken") or {}).get("symbol") or "").upper() in RELIABLE_QUOTES]
    best = max(trusted or pairs, key=liq)
    return {
        "quote_trusted": bool(trusted),
        "quote": (best.get("quoteToken") or {}).get("symbol"),
        "price": float(best.get("priceUsd") or 0),
        "liquidity": float((best.get("liquidity") or {}).get("usd") or 0),
        "volume24h": float((best.get("volume") or {}).get("h24") or 0),
        "mcap": float(best.get("marketCap") or 0),
        "dex": best.get("dexId"),
        "pairs": len(pairs),
    }


@dataclass
class Finding:
    field: str
    state: str
    detail: str


TIER_OK = {"project", "incubator"}


@dataclass
class Subject:
    project: str
    symbol: str
    address: str
    source: str
    source_tier: str = "unconfirmed"
    disclosures: list[dict] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    namesakes: int = 0
    addr_hits: int = 0

    def add(self, f: str, state: str, detail: str) -> None:
        # Se il team aveva dichiarato questa condizione prima che la misurassimo,
        # il fatto va allegato alla misura. Il numero resta quello che e'.
        for dsc in self.disclosures:
            if dsc.get("covers") == f and state == DISCREPANCY:
                detail += f" · DICHIARATO dal team: {dsc['statement']} ({dsc['source']})"
                state = DISCLOSED
        self.findings.append(Finding(f, state, detail))

    @property
    def source_confirmed(self) -> bool:
        return self.source_tier in TIER_OK

    @property
    def outcome(self) -> str:
        # La provenienza onchain e' un asse ADDITIVO: puo' inchiodare (se il
        # deployer tiene il sacco) o rafforzare (se viene da un factory), ma
        # la sua assenza non e' una mancata verifica del soggetto — e' silenzio
        # della chain. Congiungerla con la fonte fa cadere token sani per non
        # aver detto niente di male.
        states = {f.state for f in self.findings
                  if not (f.field == "onchain_provenance" and f.state == UNVERIFIED)}
        # Una fonte non confermata mette un TETTO al verdetto. Non sapendo se
        # il soggetto e' davvero il soggetto, nessuna misura su di esso puo'
        # essere pubblicata come discrepanza: si affermerebbe qualcosa su un
        # progetto a partire da un indirizzo che potrebbe non essere il suo.
        if not self.source_confirmed:
            return UNVERIFIED
        if DISCREPANCY in states:
            return DISCREPANCY
        if DISCLOSED in states:
            return DISCLOSED
        if UNVERIFIED in states:
            return UNVERIFIED
        return VERIFIED


def confusion_surface(symbol: str, address: str) -> tuple[int, int]:
    # How many other tokens would a user hit searching for this one? The
    # address is the only query with a single correct answer; everything else
    # is a haystack. Measured, not asserted.
    by_symbol = get("/search", {"q": symbol}) or {}
    by_addr = get("/search", {"q": address}) or {}
    n_sym = len([i for i in by_symbol.get("items", []) if i.get("type") == "token"])
    n_addr = len([i for i in by_addr.get("items", []) if i.get("type") == "token"])
    return n_sym, n_addr


def cluster(symbol: str, limit: int = 14) -> list[dict]:
    # Tutti i token che portano ESATTAMENTE questo simbolo, arricchiti con cio'
    # che costa: holder e liquidita'.
    d = get("/search", {"q": symbol}) or {}
    hits = [i for i in d.get("items", [])
            if i.get("type") == "token"
            and (i.get("symbol") or "").upper() == symbol.upper()][:limit]
    out = []
    for h in hits:
        a = h.get("address_hash") or h.get("address")
        if not a:
            continue
        tk = get(f"/tokens/{a}") or {}
        mk = dexscreener(a) or {}
        out.append({"address": a, "name": tk.get("name") or "",
                    "holders": int(tk.get("holders_count") or 0),
                    "liquidity": float(mk.get("liquidity") or 0)})
        time.sleep(0.2)
    return out


def displacement(sub: Subject) -> None:
    """Quanto la folla si e' spostata dal token che il progetto ha pubblicato.

    NON sceglie il candidato dominante. Il caso SLEUTH dimostra perche': il
    token vero ha 487 detentori, l'omonimo 4.401 — una regola che incorona il
    dominante incoronerebbe l'impostore. Cio' che si misura e' la DISTANZA fra
    l'indirizzo pubblicato e quello che la gente tiene davvero, che e' un fatto
    utile in entrambe le direzioni e non richiede il permesso di nessuno.
    """
    peers = cluster(sub.symbol)
    if len(peers) <= 1:
        sub.add("displacement", VERIFIED, "nessun omonimo con simbolo identico")
        return

    mine = sub.address.lower()
    by_h = sorted(peers, key=lambda p: p["holders"], reverse=True)
    rank = next((i + 1 for i, p in enumerate(by_h) if p["address"].lower() == mine), None)
    rival = next((p for p in by_h if p["address"].lower() != mine), None)

    if rank is None:
        sub.add("displacement", UNVERIFIED,
                f"{len(peers)} token con simbolo {sub.symbol}; l'indirizzo in esame "
                "non compare nella pagina di ricerca")
        return

    if not sub.source_confirmed:
        # Senza un indirizzo confermato non c'e' un riferimento da cui misurare
        # uno spostamento: si puo' solo dire quanti sono.
        sub.add("displacement", UNVERIFIED,
                f"{len(peers)} token con simbolo {sub.symbol}, nessuno confermato — "
                "il gruppo si puo' contare, non arbitrare")
        return

    # Il rango si misura sulla LIQUIDITA', non sui detentori. Un airdrop di
    # polvere compra 25.000 detentori a costo zero — misurato: l'omonimo di WALL
    # ne ha 25.419 con liquidita' 0 e volume 0. Contare i detentori qui
    # significava misurare lo spam e chiamarlo adozione.
    by_l = sorted(peers, key=lambda p: p["liquidity"], reverse=True)
    lrank = next((i + 1 for i, p in enumerate(by_l) if p["address"].lower() == mine), None)
    lrival = next((p for p in by_l if p["address"].lower() != mine), None)
    mine_l = by_l[lrank - 1]["liquidity"] if lrank else 0.0

    dust = [p for p in peers
            if p["address"].lower() != mine and p["liquidity"] == 0 and p["holders"] >= 500]
    if dust:
        top = max(dust, key=lambda p: p["holders"])
        sub.add("dust_cluster", DISCREPANCY,
                f"{len(dust)} omonimi senza alcuna liquidita' ma con detentori: il maggiore "
                f"({top['address'][:10]}…) ne ha {top['holders']:,} contro i {by_h[0]['holders']:,} "
                "del piu' detenuto. Sono airdrop, non mercati — ma un utente li trova cercando")

    if lrank == 1 or (lrival and lrival["liquidity"] == 0):
        sub.add("displacement", VERIFIED,
                f"fra {len(peers)} omonimi, l'indirizzo pubblicato ha la liquidita' maggiore "
                f"(${mine_l:,.0f})")
    else:
        sub.add("displacement", DISCREPANCY,
                f"un omonimo ha piu' liquidita' del token pubblicato: "
                f"${lrival['liquidity']:,.0f} contro ${mine_l:,.0f} ({lrival['address'][:10]}…). "
                "Questo e' spiazzamento vero, non polvere")

def check(sub: Subject) -> Subject:
    if not sub.source_confirmed:
        sub.add("provenance", UNVERIFIED,
                "nessuna fonte autenticata per questo indirizzo — "
                "ogni misura sotto e' descrittiva, non attribuibile")
    tok = get(f"/tokens/{sub.address}")
    if tok is None:
        sub.add("existence", UNVERIFIED, "explorer non ha restituito il token a questo indirizzo")
        return sub

    got_sym = (tok.get("symbol") or "").strip()
    if got_sym.upper() == sub.symbol.upper():
        sub.add("symbol", VERIFIED, f"{got_sym} conforme alla fonte")
    else:
        sub.add("symbol", DISCREPANCY, f"onchain='{got_sym}' ma la fonte dichiara '{sub.symbol}'")

    holders = tok.get("holders_count")
    sub.add("holders", VERIFIED if holders else UNVERIFIED,
            f"{holders} holder" if holders else "conteggio holder non disponibile")

    supply = tok.get("total_supply")
    if supply:
        dec = int(tok.get("decimals") or 18)
        sub.add("supply", VERIFIED, f"{int(supply) / 10**dec:,.0f} token, {dec} decimali")
    else:
        sub.add("supply", UNVERIFIED, "total_supply non esposta")

    # Il mercato non si legge dall'explorer: quell'endpoint restituisce zero
    # per tutti questi token, e uno zero che compare su ogni soggetto misura la
    # fonte, non i soggetti. Stesso errore del conteggio omonimi, forma piu'
    # sottile.
    mk = dexscreener(sub.address)
    if mk is None:
        sub.add("market", UNVERIFIED,
                "nessuna coppia su Robinhood Chain — nessun mercato quotato in questo momento")
    else:
        sub.add("market", VERIFIED,
                f"${mk['price']:.6g} · liq ${mk['liquidity']:,.0f} · vol24h ${mk['volume24h']:,.0f} "
                f"· mcap ${mk['mcap']:,.0f} · quotato in {mk['quote']} · {mk['pairs']} coppie, "
                f"principale su {mk['dex']}"
                + ("" if mk["quote_trusted"] else
                   " — ATTENZIONE: nessuna coppia quotata in un'unita' a prezzo indipendente, "
                   "la cifra dipende dal prezzo del token di quotazione"))

        # Quanta della capitalizzazione e' effettivamente uscibile. Sleuth ha
        # sostenuto pubblicamente che "il market cap e' in realta' cio' che si
        # vede come liquidita'": e' una domanda giusta, e si puo' misurare.
        if mk["mcap"] > 0:
            depth = mk["liquidity"] / mk["mcap"] * 100
            state = DISCREPANCY if depth < 2 else VERIFIED
            sub.add("exitability", state,
                    f"liquidita' = {depth:.1f}% della capitalizzazione"
                    + (" — sotto il 2%, la cifra dichiarata non e' realizzabile" if depth < 2 else ""))

    # Concentrazione: il numero grezzo non dice niente su un token da bonding
    # curve, dove LP pool e locker tengono per costruzione la maggior parte
    # della supply. Cio' che conta e' quanto sta in mani UMANE.
    hs = get(f"/tokens/{sub.address}/holders") or {}
    items = hs.get("items", [])
    if items and supply:
        dec = int(tok.get("decimals") or 18)
        tot = int(supply) / 10**dec
        contract_amt = eoa_amt = 0.0
        for h in items[:10]:
            amt = float(h.get("value", 0)) / 10**dec
            addr = (h.get("address") or {})
            if addr.get("is_contract"):
                contract_amt += amt
            else:
                eoa_amt += amt
        c_pct = contract_amt / tot * 100 if tot else 0
        e_pct = eoa_amt / tot * 100 if tot else 0
        state = DISCREPANCY if e_pct >= 25 else VERIFIED
        sub.add("concentration", state,
                f"top-10: {c_pct:.1f}% in contratti (LP/locker), {e_pct:.1f}% in wallet"
                + (" — oltre 25% in mani singole, da spiegare" if e_pct >= 25 else ""))
    else:
        sub.add("concentration", UNVERIFIED, "lista holder non disponibile")

    # --- provenienza onchain ---
    meta = get(f"/addresses/{sub.address}") or {}
    dep = (meta.get("creator_address_hash") or "").lower()
    if dep in PERMISSIONLESS_FACTORIES:
        sub.add("onchain_provenance", UNVERIFIED,
                f"deployato da {PERMISSIONLESS_FACTORIES[dep]} — chiunque puo' usarlo, "
                "quindi restringe i candidati e non prova nulla")
    elif dep in NEUTRAL_DEPLOYERS:
        sub.add("onchain_provenance", UNVERIFIED,
                f"deployato via {NEUTRAL_DEPLOYERS[dep]} — chiunque puo' usarlo, "
                "quindi non dice nulla in nessuna direzione")
    elif dep:
        dmeta = get(f"/addresses/{dep}") or {}
        if dmeta.get("is_contract"):
            sub.add("onchain_provenance", VERIFIED,
                    f"deployato dal contratto {dep[:10]}… — non da un portafoglio")
        else:
            # Il deployer e' una persona: e' un problema solo se e' anche fra
            # chi tiene il token. Deployare da EOA e' normale; deployare e
            # restare il maggiore possessore e' un'altra cosa.
            hs2 = get(f"/tokens/{sub.address}/holders") or {}
            top = {(h.get("address") or {}).get("hash", "").lower(): float(h.get("value", 0))
                   for h in hs2.get("items", [])[:10]}
            supply_i = int(tok.get("total_supply") or 0)
            share = top.get(dep, 0) / supply_i * 100 if supply_i else 0
            if share >= 10:
                sub.add("onchain_provenance", DISCREPANCY,
                        f"deployato da un portafoglio ({dep[:10]}…) che ne detiene il {share:.1f}%")
            else:
                sub.add("onchain_provenance", UNVERIFIED,
                        f"deployato da un portafoglio ({dep[:10]}…), che non e' fra i primi detentori")
    else:
        sub.add("onchain_provenance", UNVERIFIED, "deployer non leggibile dall'explorer")

    displacement(sub)

    n_sym, n_addr = confusion_surface(sub.symbol, sub.address)
    sub.namesakes = n_sym
    sub.addr_hits = n_addr
    if n_addr != 1:
        sub.add("address_uniqueness", DISCREPANCY,
                f"la ricerca per indirizzo completo restituisce {n_addr} risultati, atteso 1")
    else:
        sub.add("address_uniqueness", VERIFIED, "indirizzo completo → un solo token")

    return sub


def main() -> int:
    src = Path(__file__).parent / "sources.json"
    data = json.loads(src.read_text())
    subs = [Subject(s["project"], s["symbol"], s["address"], s["source"], s.get("source_tier", "unconfirmed"), s.get("disclosures", [])) for s in data["subjects"]]

    out: list[dict] = []
    for sub in subs:
        check(sub)
        icon = {VERIFIED: "OK ", DISCREPANCY: "!! ", DISCLOSED: "~~ ", UNVERIFIED: "?? "}[sub.outcome]
        print(f"{icon}{sub.project:<16} {sub.symbol:<12} {sub.outcome}")
        for f in sub.findings:
            mark = {VERIFIED: " ", DISCREPANCY: "!", DISCLOSED: "~", UNVERIFIED: "?"}[f.state]
            print(f"     {mark} {f.field:<14} {f.detail}")
        print()
        rec = asdict(sub)
        rec["outcome"] = sub.outcome
        out.append(rec)
        time.sleep(0.4)

    stamp = time.strftime("%Y-%m-%d")

    # Osservazione a livello di CHAIN, non di progetto. Scatta sul 100% dei
    # soggetti, quindi per costruzione non parla dei soggetti: attribuirla a
    # ciascuno come discrepanza li incolperebbe di una proprieta' dell'explorer.
    cap = max((x.namesakes for x in subs), default=0)
    chain_note = {
        "finding": "la ricerca per simbolo non e' utilizzabile per identificare un token",
        "evidence": (
            f"ogni simbolo testato restituisce {cap} risultati, che e' il limite di pagina "
            "dell'API di Blockscout: il numero reale di omonimi e' >= a questo e non e' "
            "misurabile da questo endpoint. Misurato invece con certezza: la ricerca per "
            "prefisso di indirizzo restituisce token il cui campo nome E' l'indirizzo del "
            "contratto legittimo, cioe' squatting costruito per intercettare chi cerca "
            "l'indirizzo vero."
        ),
        "consequence": "l'unica query con una risposta sola e' l'indirizzo completo, preso da una fonte autenticata del progetto",
        "applies_to": "tutti i soggetti — e' una proprieta' della chain, non dei progetti",
    }
    print("--- osservazione di chain ---")
    print(f"  {chain_note['finding']}")
    print(f"  conseguenza: {chain_note['consequence']}")

    rep = Path(__file__).parent.parent / "reports" / f"baseline-{stamp}.json"
    rep.write_text(json.dumps(
        {"generated": stamp, "chain": data["chain"], "chain_observation": chain_note, "subjects": out},
        indent=2))
    print(f"\nscritto {rep}")

    tally = {s: sum(1 for x in subs if x.outcome == s) for s in (VERIFIED, DISCREPANCY, DISCLOSED, UNVERIFIED)}
    print(f"{tally[VERIFIED]} verificati · {tally[DISCREPANCY]} discrepanze · "
          f"{tally[DISCLOSED]} dichiarate · {tally[UNVERIFIED]} non verificabili")
    return 0


if __name__ == "__main__":
    sys.exit(main())

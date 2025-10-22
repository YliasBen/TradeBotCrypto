# TradeBotCrypto

Deze repository bevat een Python tradebot die inkoop- en verkooporders kan plaatsen op de MEXC spot exchange. De bot focust op Bitcoin (BTC/USDT) en gebruikt een inzet van 100 euro per aankoopronde, waarbij het bedrag op basis van de actuele EUR/USDT koers wordt omgerekend. Het handelsbesluit is gebaseerd op een eenvoudige moving-average strategie.

## Functies

- Ophalen van marktdata (prijzen en candlesticks) via de MEXC publieke API.
- Ondersteuning voor gesigneerde requests naar de private MEXC endpoints om balances op te vragen en orders te plaatsen.
- Moving Average crossover strategie met configureerbare vensterlengtes voor de snelle en langzame gemiddelden.
- Automatische conversie van een inzet in euro naar USDT aan de hand van het handelspaar `EURUSDT`.
- Command line interface om de bot éénmalig of continu uit te voeren.

## Structuur

```
TradeBotCrypto/
├── main.py                  # Startpunt van de applicatie
├── requirements.txt         # Python afhankelijkheden
└── tradebot/
    ├── __init__.py
    ├── config.py            # Inladen van configuratie uit environment variabelen
    ├── mexc_client.py       # REST client voor MEXC (publieke + private endpoints)
    ├── strategy.py          # Implementatie van de moving-average strategie
    └── trader.py            # Handelslogica (signaal evaluatie en order afhandeling)
```

## Installatie

1. Zorg voor Python 3.10 of hoger.
2. Installeer dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Configuratie

De bot leest configuratie uit environment variabelen met het prefix `MEXC_`. De belangrijkste variabelen zijn:

- `MEXC_API_KEY` **(verplicht)** – jouw MEXC API key met machtigingen voor spot trading.
- `MEXC_API_SECRET` **(verplicht)** – jouw MEXC API secret.
- `MEXC_SYMBOL` – Handelspaar (standaard `BTCUSDT`).
- `MEXC_INVESTMENT_EUR` – Inzet per aankoop in euro (standaard `100`).
- `MEXC_FAST_WINDOW` – Lengte snelle moving average (standaard `5`).
- `MEXC_SLOW_WINDOW` – Lengte langzame moving average (standaard `20`).
- `MEXC_KLINE_INTERVAL` – Candlestick interval (standaard `1m`).
- `MEXC_RECV_WINDOW` – Maximale time drift voor gesigneerde requests (standaard `5000`).
- `MEXC_BASE_URL` – API endpoint (standaard `https://api.mexc.com`).

Je kunt een alternatief prefix gebruiken via de CLI (`--env-prefix`).

## Gebruik

Start de bot na het zetten van de environment variabelen:

```bash
python main.py --verbose
```

De bot voert dan continu de volgende stappen uit:

1. Ophalen van recente candlesticks voor het ingestelde handelspaar.
2. Bepalen van een koop- of verkoopsignaal op basis van het MA-crossover signaal.
3. Bij een koopsignaal: EUR inzet omrekenen naar USDT en een market BUY order plaatsen.
4. Bij een verkoopsignaal: bestaande BTC positie via een market SELL order sluiten.

Gebruik `--once` om één evaluatiecyclus uit te voeren. Met `--interval` stel je de pauze (in seconden) tussen cycli in.

## Strategie

De bot gebruikt een **simple moving average (SMA) crossover** strategie. Hierbij worden twee voortschrijdende gemiddelden berekend over de sluitprijzen van recente candles:

- Het snelle gemiddelde (`fast_window`, standaard 5 candles) reageert snel op prijsbewegingen.
- Het langzame gemiddelde (`slow_window`, standaard 20 candles) filtert korte schommelingen uit en laat de bredere trend zien.

Wanneer het snelle gemiddelde **van onder naar boven** door het langzame gemiddelde kruist, interpreteert de bot dit als momentum naar boven en geeft het precies in die candle een `BUY` signaal. Het omgekeerde – het snelle gemiddelde dat **van boven naar beneden** kruist – resulteert in een `SELL` signaal. Blijven de gemiddelden aan dezelfde kant van elkaar, dan wordt er niets gedaan. Die kruisdrempel voorkomt dat de bot blind elke stijging koopt of elke daling verkoopt; eerst moet er een duidelijke trendomslag zijn. De implementatie vind je in `tradebot/strategy.py`.

Het winstpotentieel zit in het feit dat de bot in de markt zit zolang de korte trend sterker is dan de lange trend. Bij een doorbraak omhoog stapt de bot in, en zolang het snelle gemiddelde boven het langzame gemiddelde blijft loopt de trend doorgaans verder op. Pas wanneer het momentum afneemt en de korte trend terug onder de lange trend zakt, sluit de bot de positie. Hierdoor wordt het middendeel van een beweging meegenomen, terwijl zijwaartse of tegengestelde fases juist worden gemeden.

Deze strategie is bewust gekozen omdat ze:

1. **Robuust en eenvoudig** is – er zijn weinig parameters nodig en de logica is transparant en makkelijk te auditen.
2. **Veel gebruikt wordt in crypto** – traders herkennen het patroon, waardoor signalen relatief goed aansluiten bij gangbare marktgedragingen.
3. **Geschikt is voor beperkte data** – er is slechts een korte reeks candlesticks nodig om een signaal te berekenen, waardoor de bot snel kan reageren zonder zware data-infrastructuur.

Voor een inzet van 100 euro per trade wordt het eurobedrag telkens omgezet naar USDT voordat een kooporder geplaatst wordt. Op die manier wordt een vast risico per transactie gehanteerd terwijl de signalen bepalen *wanneer* er gekocht of verkocht wordt.

### Bot continu laten draaien

Je kunt de bot draaien zolang je laptop aanstaat en een stabiele internetverbinding heeft. Voor langdurig gebruik is het vaak handiger om een goedkope cloudinstantie (bijvoorbeeld een kleine VPS of een serverless container) te gebruiken zodat de bot ook actief blijft wanneer je computer uit staat. Installeer daar Python 3.10+, voeg je `requirements.txt` dependencies toe en start `python main.py` binnen een `tmux`/`screen` sessie of via een process manager zoals `systemd`, `pm2` of Docker. Zorg er in alle gevallen voor dat API-sleutels veilig als environment variabelen worden geconfigureerd en dat je regelmatig logbestanden controleert.

## Disclaimer & Veiligheid

- Trading met echte fondsen brengt risico's met zich mee. Test de bot uitgebreid (bijv. op de MEXC demo omgeving) voordat je hem in productie zet.
- Houd rekening met handelskosten en minimale ordergroottes op MEXC. De configuratie bevat `MEXC_MIN_NOTIONAL` (standaard 5 USDT) om ondergrenzen te vermijden.
- Bewaar API sleutels veilig en geef uitsluitend de benodigde permissies.
- De meegeleverde strategie is enkel ter demonstratie en geen garantie voor winst.

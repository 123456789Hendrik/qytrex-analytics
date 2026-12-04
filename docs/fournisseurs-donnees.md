# Étude des fournisseurs de données (préparation du LOT 2)

Vérifié le 2026-12-04 sur les pages officielles. Les prix et licences changent : à revérifier
avant tout engagement payant.

## Ce qui compte vraiment pour Qytrex

1. **Une seule source pour les 9 instruments** (Forex, XAUUSD, BTC) : le cahier des charges
   interdit de mélanger des sources dans un backtest sans normalisation (§10.1).
2. **Le droit d'afficher les données à des utilisateurs** : gratuit en interne, payant dès que
   des abonnés VIP voient les données ou des signaux dérivés.
3. **Un historique profond** en H1/H4/D1/W1/MN pour le backtesting.

## Comparatif

| Fournisseur | Couverture | Coût | Usage autorisé | Verdict |
|---|---|---|---|---|
| **Twelve Data** | Forex, métaux, crypto, une seule API | Basic 0 $ (8 req/min, 800/jour) ; Grow 29–79 $/mois ; Venture (business) 499 $/mois | Plans individuels : usage personnel/interne uniquement. Affichage à des clients → plan business (Venture : « external display ») | **Recommandé** pour le développement, puis pour la commercialisation |
| **Massive (ex-Polygon.io)** | Forex + crypto, 10+ ans d'historique | Currencies Starter 49 $/mois (usage individuel) ; Currencies Business 999 $/mois | Plan individuel = licence personnelle ; affichage dans une app → plan Business | Alternative sérieuse, plus chère en commercial. XAUUSD à vérifier |
| **OANDA v20** | Forex, métaux, historique depuis 2005 | Gratuit avec compte (démo possible) | Licence limitée à votre propre trading, usage interne, aucun tiers | Écarté pour une plateforme commerciale |
| **Dukascopy** | Forex, métaux, ticks bid/ask gratuits | Gratuit | Conditions de réutilisation commerciale floues | Utile seulement pour la recherche interne |
| **Binance (crypto)** | BTC/ETH, historique gratuit | Gratuit | Usage commercial et diffusion payante de signaux interdits sans licence entreprise | Écarté pour un usage commercial |

## Recommandation

**Phase 1, développement (LOT 2 à LOT 8, usage interne) : Twelve Data.**
- Commencer avec le plan **Basic gratuit** pour construire et tester l'adaptateur.
- Passer au plan **Grow (29 $/mois)** dès que la limite de 800 requêtes/jour gêne le
  rattrapage de l'historique ou l'actualisation automatique.
- Avantage décisif : une seule API pour EURUSD… NZDUSD, XAUUSD et BTC.

**Phase 2, ouverture aux abonnés VIP : plan business Twelve Data (Venture, 499 $/mois)**
ou Massive Currencies Business (999 $/mois). À décider quand les revenus attendus sont connus.

## Points à vérifier au début du LOT 2 (avec une clé gratuite)

- Disponibilité réelle de XAUUSD et BTC/USD sur le plan gratuit.
- Profondeur d'historique par timeframe (notamment H1 et H4).
- Type de prix renvoyé (bid, mid ou last) pour le Forex et l'or.
- Heure de clôture des bougies D1/W1, en particulier pour BTC (24/7).

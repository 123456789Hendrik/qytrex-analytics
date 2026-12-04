# Conventions méthodologiques à valider

Le cahier des charges (§3.4, §19) interdit de coder les règles CRT/ICT avant validation de la
variante utilisée. Ce questionnaire doit être rempli avant le LOT 4 (structure, liquidité, DOL)
et le LOT 6 (CRT). Chaque réponse deviendra un paramètre configurable, pas une règle figée.

## A. Données et temps (nécessaire dès le LOT 2)

1. Heure de clôture de la bougie Daily : 17:00 New York (convention Forex) ou 00:00 UTC ?
2. Pour BTC (24/7) : même heure de clôture que le Forex, ou 00:00 UTC ?
3. Début de la bougie Weekly : dimanche soir (ouverture Forex) ou lundi 00:00 UTC ?
4. Horaires des sessions (Asie, Londres, New York) : quelles plages exactes, et dans quel fuseau ?
   Kill zones utilisées ?

## B. Structure de marché (LOT 4)

5. Définition d'un swing high/low : combien de bougies de chaque côté (fractale 3, 5, autre) ?
6. BOS : clôture au-delà du niveau ou simple mèche ?
7. Différence retenue entre CHoCH et MSS (déplacement exigé ? cassure d'un swing interne ou externe ?).
8. Structure majeure vs secondaire : sur quel critère ?
9. Equal highs / equal lows : quelle tolérance (en pips, en % de l'ATR, autre) ?

## C. Liquidité et DOL (LOT 4–5)

10. FVG : définition sur 3 bougies standard ? Taille minimale ? Quand est-il considéré comblé
    (touché, 50 %, totalement) ?
11. Order Block : quelle définition (dernière bougie opposée avant un déplacement ? cassure exigée ?)
12. Premium / Discount : calculés sur quel range (dernier swing du timeframe de contexte ?) ?
13. Hiérarchie des DOL : ordre de priorité entre PMH/PML, PWH/PWL, PDH/PDL, EQH/EQL, FVG.

## D. CRT (LOT 6)

14. Bougie de référence : la bougie précédente du timeframe de contexte ? Une bougie de session ?
15. CRH / CRL : le high et le low de cette bougie, ou une autre borne ?
16. Prise de liquidité : mèche au-delà de la borne suffisante, ou clôture au-delà puis retour ?
17. Réintégration : clôture de retour dans le range exigée ? Dans combien de bougies maximum ?
18. Confirmation sur le timeframe d'exécution : MSS seul, MSS + FVG, displacement… ?
19. Entrée : sur le FVG, l'Order Block, un retracement (50 % du range ?) ?
20. Stop loss : au-delà de la mèche de la prise de liquidité ? Avec une marge ?
21. Take profit : la borne opposée du range CRT, le DOL, ou plusieurs objectifs ?

## E. Turtle Soup (LOT 6)

22. Quels niveaux peuvent servir de base (PDH/PDL, swings, EQH/EQL) ?
23. Réintégration obligatoire, et en combien de bougies ?

## F. Signaux (LOT 7)

24. R/R minimal pour émettre un signal ?
25. Durée de validité d'un signal WAITING avant EXPIRED ?

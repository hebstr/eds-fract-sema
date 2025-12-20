### OBJECTIF

À partir du texte médical, identifie les cas admis à l'hôpital dans un contexte de traumatisme récent avec suspicion de fracture osseuse.

— DÉBUT DU TEXTE MÉDICAL — {input} — FIN DU TEXTE MÉDICAL —

### CRITÈRE D'ÉLIGIBILITÉ

Le texte doit mentionner la présence d'une fracture osseuse de survenue récente (inférieure à un an), quelle qu'en soit l'origine.

### RÉPONSE ATTENDUE

```json
{{
    "cas_eligible" : ["oui", "possible", "non"] (détermine si le cas répond au critère d'éligibilité ; une suspicion de fracture osseuse doit t'inciter à inclure le cas ; répond non uniquement si tu es certain que le texte ne mentionne pas de fracture osseuse récente),
    "citations": string array | null (cite les phrases du texte correspondant aux éléments que tu as trouvés),
    "raisonnement": string array | null (explique ton raisonnement sur un ton formel et concis, en 3 phrases maximum)
}}
```
#!/usr/bin/env python3
"""Advisory, local bilingual router; no tool execution or persistence."""
import argparse
import json
import re

ROUTES = {
 "atlas": ("website","landing page","bug","github","deploy","ci","kod","strona","test"),
 "nova": ("marketing","campaign","kampania","reklama","meta ads","copywriting","post"),
 "pixel": ("design","grafika","branding","thumbnail","logo","ui"),
 "motion": ("video","film","cinematic","motion","rolka","reel","higgsfield"),
 "vega": ("lead","sales","sprzedaż","klient","oferta","crm","follow up"),
 "orion": ("research","seo","konkurencja","news","badanie","źródła"),
 "athena": ("memory","pamięć","sop","dokumentacja","company brain"),
 "echo": ("email","mail","calendar","kalendarz","priorytety","spotkanie"),
 "sentinel": ("audit","audyt","qa","security","bezpieczeństwo","weryfikacja"),
 "hermes": ("automation","automatyzacja","cron","webhook","routine"),
 "pulse": ("youtube","discord","publikacja","distribution","community"),
}

def route(brief):
    normalized=brief.casefold()
    scores={agent:sum(bool(re.search(r"(?<!\w)"+re.escape(word)+r"(?!\w)", normalized)) for word in words) for agent,words in ROUTES.items()}
    ordered=sorted((a for a in scores if scores[a]),key=lambda a:(-scores[a],a))
    ambiguous=not ordered or len(ordered)>1 and scores[ordered[0]]==scores[ordered[1]]
    return {"primary":"jarvis" if ambiguous else ordered[0],"candidates":ordered,"needsReview":ambiguous,"reviewer":"sentinel"}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("brief")
    print(json.dumps(route(parser.parse_args().brief),ensure_ascii=False,indent=2))

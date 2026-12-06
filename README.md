# Eksamenstimer

Åpne `index.html` i Safari. Sett iPaden i liggende format, trykk **Fullskjerm**, og velg **Start eksamen**. MET3-oppsettet gir 10 minutter til presentasjon og 20 minutter til spørsmålsrunden. Overskriften får en dempet farge i siste minutt av hver del. Minutter og sekunder vises de siste to minuttene.

## Tilpass til en annen eksamen

Åpne **Innstillinger** og angi navnet som skal stå på skjermen, en eventuell undertittel og samlet eksamenstid. Gi delene navn i den rekkefølgen de skal gjennomføres. Du kan legge til eller fjerne deler. Sett antall minutter for hver del før den siste. Den siste får resten av tiden. Behold én del for en eksamen med én sammenhengende nedtelling.

Under **Visning og lyd** kan du velge når sekundene vises (0 gir hele minutter frem til eksamensslutt), slå fargemarkeringen av eller på og velge lydsignal ved eksamensslutt. Trykk **Lagre innstillinger**. Oppsettet lagres i nettleseren på denne enheten. **Bruk MET3-oppsettet** fyller inn standardverdiene i skjemaet.

## Under eksamen

Timeren går automatisk videre når en del er ferdig. Du kan også gå til neste del tidligere. Da får den neste delen den ubrukte tiden, og eksamen slutter som planlagt. **Pause** stopper begge klokkene. **Fortsett** forskyver sluttiden med lengden på pausen.

I **Innstillinger** kan du justere tiden for pågående eksamen separat. Endringer i standardoppsettet gjelder fra neste eksamen. Når tiden er ute, vises overtid frem til du velger **Neste eksamen**.

Nedtellingen tåler at siden lastes inn på nytt når nettleseren tillater lokal lagring. Bruk HTTPS for å la Safari holde skjermen våken. Hvis Safari ikke holder skjermen våken, vises en påminnelse om Autolås i innstillingene.

## Test i iPad-simulator

Start en iPad-simulator og kjør `safaridriver -p 4444` på Mac. Kjør deretter `python3 tests/safari_flow.py` fra prosjektmappen. Testen åpner timeren på en midlertidig lokal adresse og sjekker blant annet MET3, en tredelt eksamen og en eksamen med én del.

# Änderungsprotokoll

## 2026-12-07

Erste Fassung für Photoshop 2027.

### TOON ARTIST 2027

Die Aktion von 2020, neu aus Photoshop 2027 exportiert. Gruppe „Toon Artist - Photoshop Action“, Aktion „TOON ARTIST“, 997 Schritte, alle aktiv. Ablauf und Parameter sind die der Originalaktion, einschließlich Ölfarbe, Filtern, Mustern und der Schlussmeldung „Render Completed.“

### TOON ARTIST 2027 2

Gruppe „Toon Artist - Hape“, Aktion „TOON ARTIST 2“.

- Besteht das Dokument nur aus dem gesperrten Hintergrund, legt der erste Schritt eine deckend weiße Ebene in Bildgröße an. Das entspricht einer Fokus-Ebene über dem ganzen Foto. Gibt es schon eine normale Ebene, bleibt sie unverändert.
- Die Hilfsaktion heißt „Fokus ganze Fläche“ und liegt in derselben Datei: Ebene erstellen, weiß füllen.
- Die Maske der Linien-Ebene entsteht über Bildberechnungen aus der Helligkeit der Ebene. Eine komplett schwarze Ebene wird damit ausgeblendet, statt den Ablauf mit „Der Befehl erstellen ist momentan nicht verfügbar“ anzuhalten.
- Die übrigen Schritte stimmen mit „TOON ARTIST“ überein. Auch hier endet der Ablauf mit „Render Completed.“
- Zum Schluss werden alle Gruppen geschlossen. Die oberste Ebene „Replace with your text“ und die beiden Ordner darunter, „Post FX“ und „FG FX“, werden ausgeblendet.

Der Export aus Photoshop enthielt nur „TOON ARTIST 2“. Die Hilfsaktion ist danach wieder in die Datei geschrieben worden, ohne die bestehenden Schritte dieser Aktion zu verändern.

# Toon Artist

Zwei Photoshop-Aktionsdateien und die Muster, die sie brauchen. Dokumentation auf Deutsch: `README.md` und `CHANGELOG.md`.

## Dateien

- `TOON ARTIST 2027.atn` ist der Originalablauf. Gruppe „Toon Artist - Photoshop Action“, eine Aktion „TOON ARTIST“, 997 Schritte. Diesen Ablauf nicht um die automatische Fokus-Fläche erweitern. Wer mit einer selbst gemalten Fokus-Ebene arbeitet, benutzt diese Aktion.
- `TOON ARTIST 2027 2.atn` ist die Hape-Fassung. Gruppe „Toon Artist - Hape“. Sie enthält zwei Aktionen: „TOON ARTIST 2“ (1004 Schritte) und „Fokus ganze Fläche“ (2 Schritte).
- `Toon Artist - Patterns.pat` ist eine Binärdatei. Nicht umschreiben.
- `tools/atn_parse.py` liest `.atn` Version 16. `tools/check_actions.py` prüft die veröffentlichte Form. `tools/restore_focus_helper.py` setzt die Hilfsaktion wieder ein, wenn ein Export sie entfernt hat.

Nach jeder Änderung an einer `.atn`:

```bash
python3 tools/check_actions.py
```

Die Prüfung öffnet Photoshop nicht. Ein bestandener Lauf sagt, dass die Dateistruktur stimmt. Er sagt nicht, dass der Ablauf in Photoshop gespielt wurde.

## Aufbau der Hape-Aktion

Schritt 0 von „TOON ARTIST 2“ ist `conditional`. Bedingung `Cndt` / `Lyrs`: das Dokument hat eine echte Ebene. Sonst wird „Fokus ganze Fläche“ aus der Gruppe „Toon Artist - Hape“ abgespielt. Es gibt keinen Dann-Zweig. Die Hilfsaktion erzeugt eine Ebene und füllt sie weiß (`FlCn` / `Wht `). Deckende Pixel dieser Ebene sind der Fokus für das ganze Bild.

Die Schritte 1–511 und 516–998 entsprechen den Originalschritten 0–510 und 513–995. Dazwischen, an der Linien-Ebene, ersetzen vier Schritte das alte Paar „Auswahl aus RGB laden“ plus „Maske aus Auswahl einblenden“ (`UsrM` / `RvlS`):

1. Auswahl aufheben
2. Maske alles einblenden (`UsrM` / `RvlA`)
3. Maskenkanal auswählen
4. Bildberechnungen, Normal, 100 %, Transparenz nicht erhalten (`PrsT` falsch)

Das übernimmt die Helligkeit der Ebene in die Maske. Eine schwarze Ebene ergibt eine schwarze Maske. `RvlS` an dieser Stelle nicht zurücksetzen: ohne ausgewählte Pixel hält Photoshop den Ablauf an.

Vor „Render Completed.“ kommen vier eigene Schritte: `collapseAllGroupsEvent`, dann Ausblenden von „Replace with your text“, „Post FX“ und „FG FX“. Das sind die oberste Ebene und die beiden Ordner direkt darunter. Diese vier Schritte nicht ins Original übernehmen.

Im Original bleibt Schritt 512 das `RvlS`. Dort nichts angleichen.

## Format

Aktionsdateien sind Big-Endian, Version 16. Der Gruppenname ist UTF-16BE mit Längenzähler einschließlich der abschließenden Null. Beschriftungen der Schritte sind MacRoman. Ereignisnamen sind ASCII-String-IDs oder 4-Byte-Codes. Ein Descriptor in der Datei hat kein 4-Byte-Versionspräfix. `ActionDescriptor.toStream()` aus Photoshop beginnt mit `00 00 00 10`; diese vier Bytes gehören nicht in die Datei.

Photoshop 2027 hängt nach den Aktionen einen Block „Aktion-Sidecar“ an. Er zählt nicht als Aktion. `trailing` größer als 0 bedeutet, dass der Parser mitten in der Datei aufgehört hat.

Bildschritte nicht aus dem JSON des Parsers neu bauen. Der Parser merkt sich nicht, ob ein Bezeichner ein 4-Byte-Code oder eine Zeichenkette war. Schritte, die gleich bleiben sollen, als Bytes aus der bestehenden Datei übernehmen.

## Export aus Photoshop

„Aktionen speichern“ auf einer einzelnen Aktion schreibt nur diese Aktion. Dabei fällt „Fokus ganze Fläche“ weg, der Verweis im ersten Schritt bleibt. Danach `python3 tools/restore_focus_helper.py` ausführen und prüfen. Die bestehenden Schritte nicht neu erzeugen.

Eine in Photoshop bereits geladene Gruppe liest die geänderte Datei nicht nach. Die Gruppe löschen und die `.atn` neu laden.

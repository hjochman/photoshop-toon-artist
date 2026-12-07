# Toon Artist 2027

Photoshop-Aktionen, die ein Foto in ein Comic umwandeln. Grundlage ist die Aktion „Toon Artist“ von Nuwan Panditha (Adobe Create, 2020). Diese Fassung ist aus Photoshop 2027 exportiert.

## Dateien

| Datei | Inhalt |
| --- | --- |
| `TOON ARTIST 2027.atn` | Ursprünglicher Ablauf. Gruppe „Toon Artist - Photoshop Action“, Aktion „TOON ARTIST“, 997 Schritte. |
| `TOON ARTIST 2027 2.atn` | Derselbe Ablauf, plus eine volle Fokus-Fläche, wenn das Dokument nur aus dem gesperrten Hintergrund besteht. Gruppe „Toon Artist - Hape“. |
| `Toon Artist - Patterns.pat` | Muster, die der Ablauf verwendet. |
| `Toon Artist - Guide.pdf` | Ursprüngliche Anleitung des Autors. |

## Voraussetzungen

Photoshop 2027. Das Dokument muss RGB mit 8 Bit/Kanal sein.

Die Aktion ruft **Filter > Stilisierungsfilter > Ölfarbe** mehrfach auf. Dieser Filter ist nicht in jeder Installation und nicht in jedem Dokument vorhanden. Er erscheint nur, wenn eine unterstützte Grafikkarte aktiv ist und unter **Voreinstellungen > Leistung** der Grafikprozessor eingeschaltet ist. Ohne das fehlt der Menüpunkt oder er ist ausgegraut. In CMYK, Graustufen oder bei 16 bzw. 32 Bit/Kanal läuft er ebenfalls nicht. Fehlt Ölfarbe, bleiben die entsprechenden Schritte stehen.

## Installieren

1. In Photoshop **Fenster > Aktionen** öffnen.
2. Im Menü des Aktionen-Bedienfelds **Aktionen laden** wählen und beide `.atn`-Dateien laden.
3. **Muster laden** und `Toon Artist - Patterns.pat` auswählen.

## Abspielen

**Foto mit gemalter Fokus-Ebene.** Zwei Ebenen: unten das Foto, darüber eine normale Ebene. Auf dem Motiv deckend malen, der Hintergrund der Ebene bleibt leer. Die Farbe der Fläche ist egal, gezählt werden die deckenden Pixel. Dann „TOON ARTIST“ oder „TOON ARTIST 2“ starten. Eine vorhandene Ebene bleibt die Fokus-Ebene.

**Nur das Foto.** Das Dokument enthält nur den gesperrten Hintergrund. „TOON ARTIST 2“ starten. Die Aktion legt dann selbst eine weiße Ebene über das ganze Bild an und behandelt sie als Fokus.

Am Ende kommt **Render Completed.** Das ist die Erfolgsmeldung, kein Fehler. Die Gruppen sind dann geschlossen. Ausgeblendet sind die Textebene „Replace with your text“ und die beiden Ordner direkt darunter, „Post FX“ und „FG FX“. Einblenden, wenn der Platzhaltertext oder diese Effekte sichtbar sein sollen. In der Ebenen-Palette liegen darunter unter anderem Toon Color, Toon Lines, Toon Details, Border FX, BG Patterns und die Ebene „focus“.

In der Gruppe „Toon Artist - Hape“ liegt zusätzlich **Fokus ganze Fläche**. Allein abgespielt erzeugt sie nur die weiße Ebene. „TOON ARTIST 2“ ruft sie selbst auf, wenn keine echte Ebene vorhanden ist.

## Prüfen ohne Photoshop

```bash
python3 tools/check_actions.py
```

Das liest beide Aktionsdateien und prüft Schrittzahl, die Fokus-Bedingung, die Hilfsaktion und dass der übrige Ablauf mit dem Original übereinstimmt.

Speichert man in Photoshop nur die einzelne Aktion „TOON ARTIST 2“, fehlt danach „Fokus ganze Fläche“. Dann:

```bash
python3 tools/restore_focus_helper.py
python3 tools/check_actions.py
```

Die geladene Gruppe in Photoshop aktualisiert sich dabei nicht. Die Gruppe „Toon Artist - Hape“ löschen und `TOON ARTIST 2027 2.atn` neu laden.

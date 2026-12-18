# ck-adlc-policy

Polityka organizacji dla [ck-adlc](https://github.com/dbqm45/ck-adlc): jeden plik [`org.json`](org.json),
który projekty wskazują kluczem `extends` (ADR-0006, opis:
[org-settings.md](https://github.com/dbqm45/ck-adlc/blob/main/docs/org-settings.md)). To repo symuluje docelowe
`<org>/ck-adlc-policy`.

## Co jest w polityce

| Sekcja | Klucz | Wartość | Skutek dla projektów |
| --- | --- | --- | --- |
| `defaults` | `language` | `pl` | zalecenie, projekt może zmienić |
| `defaults` | `models.tiers.claude` | haiku / sonnet / opus | zalecenie |
| `enforced` | `models.allowed` | `claude-*`, `gpt-*`, `gemini-*` | projekt i osoba mogą tylko zawęzić |
| `enforced` | `modules.sources` | `git:github.com/dbqm45/ck-adlc-modules/*` | moduły tylko ze wspólnego repo modułów |
| `enforced` | `modules.catalog` | `github:dbqm45/ck-adlc-modules` | `ck module available` i `/ck:module` pokazują moduły ze wspólnego repo; projekt może dopisać własny katalog |
| `enforced` | `safety.guards` | `bash: ask`, `paths: deny-outside-repo` | minimum; można tylko zaostrzyć |

`modules.sources` w `enforced` wyłącza też moduły z lokalnej ścieżki (`path:…`), także `--me`. Nad modułem pracuje
się w `ck-adlc-modules` (`ck module check`); jeśli zespoły mają testować moduły w projektach przed wydaniem,
dopisz do listy `path:*`.

## Użycie w projekcie

W `adlc.config.json` projektu:

```json
{"extends": "github:dbqm45/ck-adlc-policy/org.json@v1"}
```

Potem `ck install` (albo `ck update`): ck pobiera politykę, przypina commit i sumę w `adlc.lock.json` i od tej pory
działa bez sieci. Odłączenie albo zamiana na inną politykę wymaga `--detach-org` i idzie do review.

## Wersje

- `v1`, `v1.1`, …: tagi wydań. Projekty wskazują tag; `ck update` pokaże różnice, gdy projekt przejdzie na nowy.
- Zmiana, która zawęża granice (np. usuwa źródło modułów), to nowa wersja główna (`v2`): projekty przechodzą na nią
  świadomie.
- Każda zmiana przez PR z review zespołu platformy (`.github/CODEOWNERS`); CI sprawdza, że `ck` wczytuje politykę
  bez błędów.

## Wymuszenie w repo projektów

- CI projektu: `ck info --verify-org` (przypięcie zgodne z tym repo).
- Workflow organizacji (poza repo projektu): `ck info --require-org github:dbqm45/ck-adlc-policy/org.json`.

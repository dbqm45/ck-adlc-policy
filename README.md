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

Wydania są automatyczne. Po merge do `main` workflow `release` sprawdza, czy commity od ostatniego wydania
zmieniły `org.json`, i jeśli tak:

1. liczy wersję (`scripts/release.py next`): `feat` → `v1.1.0`, inny typ → `v1.0.1`, `!` po typie albo
   `BREAKING CHANGE` → `v2.0.0`;
2. tworzy tag `vX.Y.Z` i GitHub Release z listą zmian;
3. przesuwa ruchomy tag głównej wersji (`v1`) na to wydanie, jak w GitHub Actions.

Projekty wskazują `@v1`: `ck update` pobiera najnowsze `v1.x.y` i pokazuje różnice do review, a `ck info
--verify-org` w CI zgłasza nowszą wersję jako ostrzeżenie. Zmiana, która zawęża granice (np. usuwa źródło
modułów), musi mieć `!` w typie commita: powstaje `v2`, na które projekty przechodzą świadomie. Kto chce
zamrozić wersję, wskazuje pełny tag (`@v1.2.0`).

Każda zmiana przez PR z review zespołu platformy (`.github/CODEOWNERS`); CI sprawdza, że `ck` wczytuje politykę
bez błędów (`scripts/check_policy.py`) i pokazuje, jaka wersja powstanie po merge.

## Wymuszenie w repo projektów

- CI projektu: `ck info --verify-org` (przypięcie zgodne z tym repo).
- Workflow organizacji (poza repo projektu): `ck info --require-org github:dbqm45/ck-adlc-policy/org.json`.

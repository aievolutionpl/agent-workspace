<p align="center"><img src="assets/readme/hero.webp" alt="Agent Workspace · OpenBot · Hermes Agent · AI Evolution Polska" width="100%"></p>

# Agent Workspace

**Jeden folder wystarczy, żeby kolejny agent mógł podjąć pracę.** Agent Workspace to projekt open source AI Evolution Polska. Brief, tablica zadań, decyzje, pliki wynikowe i dowody weryfikacji pozostają w katalogu projektu także po zamknięciu rozmowy.

[English](README.md) · [Instalacja](INSTALL.md) · [Zespół firmowy w OpenBocie](extensions/openbot-company/README.pl.md) · [Portfolio i podgląd lokalny](portfolio/README.md)

## Wybierz sposób pracy

| Środowisko | Co otrzymujesz | Od czego zacząć |
| --- | --- | --- |
| **OpenBot** | Stały zespół firmowy z koordynatorem, profilami specjalistów, instrukcjami i wspólnym obiegiem zadań. | [Skonfiguruj zespół](extensions/openbot-company/README.pl.md) |
| **Hermes Agent** | Pamięć projektu i 36 skilli dostępnych z folderu roboczego Hermesa. | [Zainstaluj workspace](INSTALL.md), otwórz folder w Hermesie, przejrzyj skille i wykonaj tam `hermes skills trust`. |
| **Codex, Claude Code, Cursor i Gemini CLI** | Dostęp do tych samych decyzji, plików i przekazań przez mechanizmy każdego klienta. | [Podłącz klienta](starter/BOOTSTRAP.md) |

## Zbuduj zespół firmy w OpenBocie

<img src="assets/brand/openbot.png" alt="OpenBot" width="56">

**Company Starter for OpenBot** to społecznościowy dodatek do OpenBota. Repozytorium dostarcza go jako lokalny skill i skrypt konfiguracji. W działającej instalacji OpenBota otwórz bezpośrednią rozmowę z głównym agentem i poproś go o wykonanie [skilla startowego](extensions/openbot-company/SKILL.md) oraz [procedury konfiguracji](extensions/openbot-company/BOOTSTRAP.md).

1. **Przygotowanie wspólnego folderu.** Skrypt zapisuje opisy ról, skille, tablicę zadań i rejestr zespołu. Przy ponownym uruchomieniu zachowuje istniejące pliki.
2. **Utworzenie agentów.** Główny agent sprawdza dostępnych dostawców i narzędzia natywne. JARVIS koordynuje 11 specjalistów m.in. od badań, marketingu, grafiki, sprzedaży, inżynierii, operacji i kontroli jakości. Konfiguracja zapisuje identyfikatory profili i sprawdza przekazanie przykładowego zadania.
3. **Dopasowanie do firmy.** Nowej roli przypisujesz cel, dane wejściowe, oczekiwany wynik i dozwolone narzędzia. Firma szkoleniowa może dodać projektanta kursów i powierzyć odbiór materiałów agentowi SENTINEL. Podczas konfiguracji można też przypisać role istniejącym profilom.

Przy premierze produktu ORION może zebrać źródła, NOVA napisać komunikaty, a PIXEL opracować kreacje. SENTINEL porównuje materiały z briefem, zanim JARVIS przedstawi je właścicielowi. Dostępność modeli, połączenia z kontami i uprawnienia do publikacji zależą od konfiguracji hosta.

## Przejmij pracę w Hermes Agent

<img src="assets/brand/hermes.png" alt="Hermes Agent od Nous Research" width="56">

Uruchom Hermesa wewnątrz utworzonego workspace’u. Odczyta `AGENTS.md` i znajdzie skille w `.agents/skills/`. Lokalny router podpowie procedurę dla bieżącego zadania. W następnej sesji agent może przeczytać decyzję, otworzyć wynik i powtórzyć sprawdzenie. Przekazanie między narzędziami działa wtedy, gdy oba mają dostęp do tego samego folderu i zapisano w nim stan zadania.

<p align="center"><img src="assets/readme/architecture-pl.svg" alt="Wspólny folder projektu i punkty wejścia dla agentów" width="100%"></p>

## Szybki start

Wymagany jest Python 3.10 lub nowszy.

```bash
git clone https://github.com/aievolutionpl/agent-workspace.git
cd agent-workspace
python workspace.py install
```

Domyślny katalog to `~/AgentWorkspace`. Możesz podać własną ścieżkę albo dodać `--dry-run`, żeby zobaczyć podgląd. Ponowne uruchomienie aktualizuje pliki startera i zachowuje lokalne zmiany. Osobna [konfiguracja OpenBota](extensions/openbot-company/README.pl.md) wymaga uruchomionego hosta i zalogowanego dostawcy modeli.

Podczas konfiguracji graficznej agent może ustawić dołączony film **Black Dots** za całym oknem OpenBota lub w Hermes Desktop z aktywnym dodatkiem Wallpaper. Dla klientów obsługujących obrazy dostępny jest kadr z filmu. [Ustawienia tła](starter/appearance/README.md)

## Prześledź zadanie od briefu do odbioru

<p align="center"><img src="assets/readme/work-loop-pl.svg" alt="Przebieg zadania od briefu do zweryfikowanego przekazania" width="100%"></p>

| Czego szukasz? | Gdzie to znajdziesz? |
| --- | --- |
| Co robimy dalej? | [Bieżący kontekst](starter/ACTIVE_CONTEXT.md) i [tablica zadań](starter/TASKS.md) |
| Dlaczego wybraliśmy to rozwiązanie? | [Decyzje](starter/memory/DECISIONS.md) i zatwierdzone fakty projektu |
| Co może zweryfikować następny agent? | Wynik w `output/<task-id>/` i sprawdzenie w `evidence/<task-id>/` |

[Przykładowy brief ogrodu społecznego](starter/examples/community-garden/brief.md) pozwala przećwiczyć przekazanie pracy między sesjami. [Baza wiedzy firmy](starter/.agents/skills/workspace-company-brain/SKILL.md) przechowuje zatwierdzone twierdzenia i źródła osobno dla każdego klienta.

<p align="center"><img src="assets/readme/memory-pl.svg" alt="Miejsce zapisu decyzji i dowodów weryfikacji" width="100%"></p>

## 36 skilli

<p align="center"><img src="assets/readme/skills-pl.svg" alt="Procedury pogrupowane według obszaru pracy" width="100%"></p>

W utworzonym workspace uruchom `python tools/route.py "Przygotuj brief kampanii" --json`. Router działa lokalnie. [Mapa skilli](starter/SKILL_MAP.md) opisuje rezultaty każdej procedury.

| Tworzenie | Wzrost | Prowadzenie projektu | Agenci i nauka |
| --- | --- | --- | --- |
| `workspace-design` | `workspace-company-brain` | `workspace-intake` | `workspace-codex-cli` |
| `workspace-build` | `workspace-marketing` | `workspace-plan` | `workspace-agent-cli` |
| `workspace-docs` | `workspace-reels` | `workspace-research` | `workspace-continuity` |
| `workspace-step-beyond` | `workspace-meta-ads` | `workspace-verify` | `workspace-coordinate` |
| `workspace-knowledge` | `workspace-seo` | `workspace-git-review` | `workspace-memory` |
| `workspace-restructure` | `workspace-grill` | `workspace-handoff` | `workspace-report` |
| `workspace-ci-triage` | `workspace-campaign-measurement` | `workspace-automation-plan` | `workspace-dreaming` |
|  |  | `workspace-backlog-triage` | `workspace-skill-scout` |
| `workspace-humanizer` | `workspace-ad-creative` | `workspace-improve` | `workspace-router` |
| `workspace-visual-qa` | `workspace-social-content` |  |  |

## Weryfikacja i aktualizacja

```bash
python workspace.py check-skills
python -m unittest discover -s tests -v
python -m unittest discover -s extensions/openbot-company/tests -v
```

Sprawdź zainstalowany folder poleceniem `python workspace.py doctor <folder>`. Podgląd aktualizacji daje `python workspace.py upgrade <folder> --dry-run`. Nowe wersje plików edytowanych lokalnie trafiają do `.workspace/incoming/` do porównania.

[Współtworzenie](CONTRIBUTING.md) · [Bezpieczeństwo](SECURITY.md) · [Historia zmian](CHANGELOG.md) · [Licencja MIT](LICENSE) · [Źródła znaków](assets/brand/README.md)

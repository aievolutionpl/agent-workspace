<p align="center"><img src="assets/hero-pl.svg" alt="Company Starter for OpenBot: 12 profili i 12 skilli" width="100%"></p>

<h1 align="center">Company Starter for OpenBot</h1>

<p align="center"><b>Zbuduj zespół AI, a nie kolejnego samotnego chatbota.</b><br>Wyspecjalizowani agenci, wspólna pamięć, powtarzalne procedury i wyniki z dowodami.</p>

<p align="center"><a href="README.md">English</a> · <a href="#szybki-start">Szybki start</a> · <a href="#poznaj-zespół">Zespół</a> · <a href="#pamięć-i-przekazywanie-zadań">Pamięć</a> · <a href="#integracje">Integracje</a> · <a href="#status-i-ograniczenia">Status</a></p>

> Niezależny starter AI Evolution Polska dla [OpenBota](https://github.com/nightly-labs/openbot). Nie jest oficjalnym pluginem ani pozycją w marketplace.

## Co to jest?

OpenBot udostępnia środowisko agentów, ich sesje, wiadomości, kolejki i dostęp z aplikacji. Starter dostarcza strukturę firmy, gotowe role, instrukcje tworzenia zespołu i wspólne pliki. Nie instaluje drugiego runtime'u i nie zastępuje [Agent Workspace](../../README.pl.md).

| Agent Workspace (rdzeń) | Company Starter (opcja) |
| --- | --- |
| 36 uniwersalnych skilli | 12 dodatkowych skilli specjalistycznych |
| Wspólny folder dla różnych asystentów | JARVIS i 11 specjalistów w OpenBocie, jeśli natywne narzędzia są dostępne |
| Pamięć projektów, dowody, router | Rejestr zespołu, protokół zadań i scenariusze automatyzacji |
| Instalacja przez workspace.py | Osobny bootstrap, bez automatycznej migracji |

![Mapa architektury](assets/team-pl.svg)

## Szybki start

**Wymagania:** działający OpenBot na dostępnym hoście, zalogowany dostawca AI, główny agent z odpowiednimi narzędziami natywnymi, Git i Python 3.10+ dla generatora plików. Najpierw przeczytaj [zasady bezpieczeństwa](SECURITY.md).

### Opcja A: jedno polecenie do głównego agenta

```text
Sklonuj https://github.com/aievolutionpl/agent-workspace
i otwórz extensions/openbot-company/ z gałęzi main.

Przeczytaj SKILL.md i BOOTSTRAP.md.
Zbuduj mój firmowy workspace. Sprawdź dostępnych dostawców AI
i istniejących agentów. Zachowaj obecne pliki i profile.
Utwórz brakujących agentów natywnymi narzędziami OpenBota,
przypisz sprawdzone skille, zapisz identyfikatory i przetestuj
przekazanie fikcyjnego zadania. Pokaż status i blokady.
Ustaw tło Black Dots na tym urządzeniu, jeśli klient je obsługuje.
Następnie zapytaj o dodatkowych agentów.
Bez mojej zgody nie podłączaj nowych kont, nie publikuj,
nie wydawaj pieniędzy i nie aktywuj harmonogramów.
```

Repo musi być dostępne lokalnie na hoście OpenBota. Gdy narzędzia natywne nie są dostępne, agent ma zgłosić blokadę i podać instrukcje ręcznej konfiguracji z [BOOTSTRAP.md](BOOTSTRAP.md).

### Opcja B: przygotuj pliki samodzielnie

```bash
git clone https://github.com/aievolutionpl/agent-workspace.git
cd agent-workspace/extensions/openbot-company
python3 bootstrap.py --root "$HOME/OpenBot/Shared/company" --dry-run
python3 bootstrap.py --root "$HOME/OpenBot/Shared/company"
python3 route.py "SEO research"
```

Ścieżka jest przykładem dla systemów Unix. Na Windows dostosuj interpreter, powłokę i rzeczywistą ścieżkę Shared. Podgląd nie zapisuje plików; generator tworzy brakujące i zachowuje istniejące. Nie tworzy sam profili w aplikacji, nie paruje telefonu i nie uruchamia harmonogramów. Do konfiguracji natywnej wróć do opcji A.

![Proces inicjalizacji](assets/onboarding-pl.svg)

## Poznaj zespół

| Agent | Rola | Zadania | Preferowany dostawca | Skill |
| --- | --- | --- | --- | --- |
| [JARVIS](agents/jarvis.md) | Zarządzanie | Plan, delegowanie, raport | Claude | [task-router](skills/task-router/SKILL.md) |
| [ATLAS](agents/atlas.md) | Development | Kod, strony, testy | Codex | [engineering](skills/engineering/SKILL.md) |
| [NOVA](agents/nova.md) | Marketing | Kampanie, reklamy, copy | Claude | [marketing](skills/marketing/SKILL.md) |
| [PIXEL](agents/pixel.md) | Kreacja | Grafiki, branding | Gemini | [creative](skills/creative/SKILL.md) |
| [VEGA](agents/vega.md) | Sprzedaż i klienci | Leady, CRM, oferty | Claude | [sales](skills/sales/SKILL.md) |
| [ORION](agents/orion.md) | Research i SEO | Źródła, audyty, rynek | Gemini | [research-seo](skills/research-seo/SKILL.md) |
| [ATHENA](agents/athena.md) | Pamięć i wiedza | Fakty, SOP, decyzje | Gemini | [memory](skills/memory/SKILL.md) |
| [ECHO](agents/echo.md) | Operacje | Poczta, kalendarz | Gemini | [operations](skills/operations/SKILL.md) |
| [SENTINEL](agents/sentinel.md) | QA i bezpieczeństwo | Niezależna weryfikacja | Codex | [quality](skills/quality/SKILL.md) |
| [HERMES](agents/hermes.md) | Automatyzacje | Workflow, monitoring | Hermes Agent | [automation](skills/automation/SKILL.md) |
| [MOTION](agents/motion.md) | Wideo | Ujęcia, prompty, QA | Gemini | [cinematic](skills/cinematic/SKILL.md) |
| [PULSE](agents/pulse.md) | Dystrybucja | YouTube, Discord, social | Claude | [distribution](skills/distribution/SKILL.md) |

Preferencje modeli nie oznaczają automatycznego dostępu do subskrypcji. Po sprawdzeniu domyślnego zespołu możesz dodać np. finanse, analitykę, szkolenia albo obsługę klienta. Zobacz [procedurę rozbudowy](OPTIONAL_AGENT.md).

## Jak współpracują agenci?

Przykład: klient potrzebuje kampanii, grafik, filmu, landing page i planu publikacji. JARVIS dzieli pracę, ATHENA przygotowuje kontekst, specjaliści wykonują zadania, SENTINEL sprawdza wyniki, a właściciel zatwierdza działania zewnętrzne. To scenariusz ilustracyjny, nie zapis rzeczywistego wdrożenia.

![Workflow kampanii](assets/campaign-pl.svg)

Każde zadanie ma ID, właściciela, zakres danych, oczekiwany rezultat, budżet, kryteria akceptacji i dowody. Domyślnie maksymalnie trzy zadania równolegle i dwa poziomy delegowania. Router PL/EN podpowiada role, a JARVIS rozstrzyga niejednoznaczne polecenia. [Protokół zadań](TASK_PROTOCOL.md) · [Router](route.py) · [Workflowy](WORKFLOWS.md).

## Pamięć i przekazywanie zadań

![Mapa pamięci](assets/memory-pl.svg)

```text
company/
  AGENTS.md             # zasady pracy
  ACTIVE_CONTEXT.md     # aktualny kontekst i następny krok
  TASKS.md              # zadania i właściciele
  registry.json         # ID agentów, gotowość, status mobile
  agents/               # 12 profili
  skills/               # 12 procedur
  memory/               # fakty, decyzje i SOP
  projects/             # projekty i kontekst klientów
  output/               # rezultaty
  evidence/             # wyniki weryfikacji
  approvals/            # zgody na konkretne działania
  workflows/            # opcjonalne automatyzacje
```

Jedna informacja ma jedno miejsce. Nie kopiuj aktywnych rekordów między workspace'ami bez uzgodnienia źródła prawdy. Pliki nie zapewniają automatycznej synchronizacji ani izolacji klientów.

## Integracje

| Obszar | Narzędzia | Agent | Tryb początkowy |
| --- | --- | --- | --- |
| AI | Claude Code, Codex, Gemini | JARVIS | Sprawdzenie logowania |
| Automatyzacje | Hermes / ACP lub OpenBot routines | HERMES | Wyłączone |
| Development | GitHub, Supabase, Vercel | ATLAS | Odczyt |
| Firma | Gmail, Calendar, Drive, CRM | ECHO, ATHENA, VEGA | Odczyt / szkice |
| Wideo | Higgsfield, Remotion, Hyperframes | MOTION / PIXEL | Prompty / szkice |
| Marketing | Meta Ads, Search Console | NOVA / ORION | Odczyt / szkice |
| Dystrybucja | YouTube, Discord | PULSE | Szkice |
| Mobile | Oficjalny klient OpenBot i dostępny host | JARVIS | Test połączenia |

To propozycje integracji, nie gotowe połączenia. ZMotion wymaga potwierdzenia. Każde konto, API i płatne generowanie wymaga oddzielnej autoryzacji. Zobacz [macierz integracji](INTEGRATIONS.md).

### Przykładowe automatyzacje

| Zdarzenie | Zespół | Wynik |
| --- | --- | --- |
| Poranek | ECHO + ORION → JARVIS | Poczta, kalendarz, radar AI i priorytety |
| Nowy klient | VEGA → ATHENA → NOVA → SENTINEL | Brief i szkic kampanii |
| Błąd CI | HERMES → ATLAS → SENTINEL | Diagnoza, propozycja poprawki, dowody |
| Tygodniowy content | NOVA → PIXEL + MOTION → PULSE → SENTINEL | Materiały do zatwierdzenia |
| Raport miesięczny | ORION + NOVA → SENTINEL → JARVIS | KPI ze źródłami |

Harmonogramy są wyłączone do momentu zgody właściciela. Jedno zdarzenie powinien obsługiwać jeden scheduler, z ograniczeniem ponowień i testem na fikcyjnych danych.

## Rozbudowa biblioteki skilli

Skorzystaj z [referencji do konkretnych commitów](UPSTREAM-PINS.md) i [katalogu](UPSTREAM.md): SEO Audit, Superpowers, Agent Design Taste, Company Brain Builder, Social Motion Agent, Remotion, Hyperframes. Przed importem sprawdź kod, licencję, wymagania i uprawnienia. Nic zewnętrznego nie instaluje się automatycznie.

## Status i ograniczenia

| Funkcja | Stan |
| --- | --- |
| Manifest, profile i skille | Dostępne |
| Generator i router lokalny | Dostępne; testy regresji w repo |
| Natywne tworzenie agentów | Zależne od wersji i narzędzi OpenBota; wymaga testu |
| Aplikacja mobilna | Korzysta z połączenia OpenBota; wymaga testu |
| Zewnętrzne konta i harmonogramy | Nie są połączone ani uruchomione |

OpenBot ostrzega o szerokim dostępie agentów do hosta. Instrukcje zatwierdzania nie stanowią sandboxa. Stosuj izolację klientów, ograniczone uprawnienia, sprawdzone narzędzia i kopie zapasowe. [Bezpieczeństwo](SECURITY.md).

### Test lokalny

```bash
python3 -m unittest discover -s tests -v
```

Uruchom w katalogu rozszerzenia. Testy dotyczą plików, routera, kontraktów ról i ochrony istniejących danych, a nie integracji z działającą aplikacją.

[Starter](SKILL.md) · [Bootstrap](BOOTSTRAP.md) · [Manifest](team.json) · [Agent Workspace](../../README.pl.md)

<p align="center"><b>Jedno polecenie. Cały zespół. Workspace, który pamięta.</b><br><a href="https://www.aievolutionpolska.pl/">AI Evolution Polska</a> · <a href="../../LICENSE">MIT</a></p>

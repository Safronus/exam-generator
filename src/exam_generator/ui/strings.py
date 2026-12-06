"""User-facing strings in Czech.

Centralised here so the UI reads in one language today and can be localised
(e.g. via Qt translations) later without hunting strings across the code.
"""

from __future__ import annotations

APP_TITLE = "Exam Generator"  # brand name, not translated

CLI_DESCRIPTION = "Správa banky zkouškových otázek a generování písemek k tisku (DOCX/PDF)."

# --- Menus ---
MENU_FILE = "&Soubor"
MENU_HELP = "Nápo&věda"

# --- Actions ---
ACTION_QUIT = "&Konec"
ACTION_ABOUT = "O aplikaci Exam Generator"

# --- Main window ---
PLACEHOLDER_TEXT = (
    "Exam Generator — nová verze ve vývoji.\n\n"
    "Správa otázek, export písemek a další funkce budou doplněny v dalších fázích."
)
STATUS_VERSION = "Verze {version}"

# --- About dialog ---
ABOUT_TEXT = (
    "<h3>Exam Generator {version}</h3>"
    "<p>Správa banky zkouškových otázek a generování písemek k tisku "
    "ze šablon Wordu (DOCX/PDF).</p>"
    "<p>Licence MIT · <a href='https://github.com/Safronus/exam-generator'>"
    "github.com/Safronus/exam-generator</a></p>"
)

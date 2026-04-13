#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════
#  GHOST IPTV SCANNER — Script d'installation
#  Compatible : Kali Linux, Ubuntu, Debian, Parrot OS
# ═══════════════════════════════════════════════════════════

G="\033[1;32m[+]\033[0m"
E="\033[1;31m[-]\033[0m"
I="\033[1;36m[i]\033[0m"
M="\033[1;35m[*]\033[0m"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCANNER="$SCRIPT_DIR/iptv_scanner.py"
LINK="/usr/local/bin/iptv-scan"

clear
cat "$SCRIPT_DIR/banner/banner.txt" 2>/dev/null || true
echo
echo -e "$M Ghost IPTV Scanner — Installation"
echo    "  ─────────────────────────────────────"
echo

# ── Vérification Python 3 ────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo -e "$E Python 3 est requis mais non installé."
    echo -e "$I Installez-le avec : sudo apt-get install python3"
    exit 1
fi
echo -e "$G Python 3 détecté : $(python3 --version)"

# ── Installation de pip3 si absent ──────────────────────
if ! command -v pip3 &>/dev/null; then
    echo -e "$I Installation de pip3…"
    sudo apt-get install -y python3-pip &>/dev/null
fi

# ── Installation des dépendances Python ─────────────────
echo -e "$I Installation des dépendances Python (requests, colorama)…"
pip3 install --quiet --upgrade requests colorama

if [ $? -eq 0 ]; then
    echo -e "$G Dépendances installées avec succès."
else
    echo -e "$E Échec de l'installation des dépendances."
    echo -e "$I Essayez manuellement : pip3 install requests colorama"
    exit 1
fi

# ── Rendre le script exécutable ─────────────────────────
chmod +x "$SCANNER"
echo -e "$G Permissions configurées sur $SCANNER"

# ── Création du lien symbolique global ──────────────────
if [ -w /usr/local/bin ]; then
    ln -sf "$SCANNER" "$LINK"
    echo -e "$G Lien symbolique créé : $LINK"
    echo
    echo -e "$G Installation terminée ! Lancez le scanner avec :"
    echo   "        iptv-scan"
    echo   "  ou"
    echo   "        python3 $SCANNER"
else
    echo
    echo -e "$G Installation terminée ! Lancez le scanner avec :"
    echo   "        python3 $SCANNER"
fi

echo

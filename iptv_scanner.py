#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║              GHOST IPTV SCANNER  v1.0                       ║
║       Scanner Professionnel de Serveurs IPTV                ║
║  Stalker Portal (Adresse MAC) | Xtream Codes (User/Pass)    ║
║                  Compatible Kali Linux                       ║
╚══════════════════════════════════════════════════════════════╝

Auteur  : bassdinho / Ghost Framework
Usage   : python3 iptv_scanner.py
Modules : requests, colorama  (pip3 install requests colorama)
"""

import requests
import json
import sys
import os
import re
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

# ════════════════════════════════════════════════════════
#  Vérification des dépendances
# ════════════════════════════════════════════════════════
try:
    import requests
except ImportError:
    print("[-] Module manquant : requests")
    print("[>] Installez-le avec : pip3 install requests")
    sys.exit(1)

try:
    import colorama
    from colorama import Fore, Style, Back
    colorama.init(autoreset=True)
    _COLORAMA = True
except ImportError:
    _COLORAMA = False

# ════════════════════════════════════════════════════════
#  Palette de couleurs ANSI (fonctionne sans colorama)
# ════════════════════════════════════════════════════════
R   = '\033[1;31m'   # Rouge   — erreur / expiré
G   = '\033[1;32m'   # Vert    — succès / actif
Y   = '\033[1;33m'   # Jaune   — avertissement / essai
B   = '\033[1;34m'   # Bleu    — info
C   = '\033[1;36m'   # Cyan    — titres
M   = '\033[1;35m'   # Magenta — accent
W   = '\033[1;37m'   # Blanc   — texte
D   = '\033[2m'      # Grisé   — secondaire
NC  = '\033[0m'      # Reset

# Badges de statut
OK  = f'{G}[✔]{NC} '
NOK = f'{R}[✘]{NC} '
INF = f'{C}[i]{NC} '
QST = f'{Y}[?]{NC} '
PRG = f'{M}[►]{NC} '
SEP = f'{D}{"─" * 60}{NC}'

# ════════════════════════════════════════════════════════
#  Bannière ASCII
# ════════════════════════════════════════════════════════
BANNER = f"""
{M}  ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗{NC}
{M} ██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝{NC}
{M} ██║  ███╗███████║██║   ██║███████╗   ██║   {NC}
{M} ██║   ██║██╔══██║██║   ██║╚════██║   ██║   {NC}
{M} ╚██████╔╝██║  ██║╚██████╔╝███████║   ██║   {NC}
{M}  ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝  {NC}
{C}          ██╗██████╗ ████████╗██╗   ██╗     {NC}
{C}          ██║██╔══██╗╚══██╔══╝██║   ██║     {NC}
{C}          ██║██████╔╝   ██║   ██║   ██║     {NC}
{C}          ██║██╔═══╝    ██║   ╚██╗ ██╔╝     {NC}
{C}          ██║██║        ██║    ╚████╔╝      {NC}
{C}          ╚═╝╚═╝        ╚═╝     ╚═══╝       {NC}
{Y}  ███████╗ ██████╗ █████╗ ███╗  ██╗         {NC}
{Y}  ██╔════╝██╔════╝██╔══██╗████╗ ██║         {NC}
{Y}  ███████╗██║     ███████║██╔██╗██║         {NC}
{Y}  ╚════██║██║     ██╔══██║██║╚████║         {NC}
{Y}  ███████║╚██████╗██║  ██║██║ ╚███║         {NC}
{Y}  ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚══╝         {NC}
{W}╔═══════════════════════════════════════════╗{NC}
{W}║  Scanner Professionnel de Serveurs IPTV  ║{NC}
{W}║  Stalker Portal  │  Xtream Codes  v1.0   ║{NC}
{W}╚═══════════════════════════════════════════╝{NC}
"""

# ════════════════════════════════════════════════════════
#  Utilitaires d'affichage
# ════════════════════════════════════════════════════════

def clear_screen():
    os.system('clear' if os.name != 'nt' else 'cls')


def print_banner():
    clear_screen()
    print(BANNER)


def ask(prompt):
    """Demande une saisie utilisateur avec un style cohérent."""
    try:
        return input(f"{QST}{W}{prompt}{NC} ").strip()
    except (KeyboardInterrupt, EOFError):
        print()
        return None


def spin(message, duration=0.6):
    """Animation de chargement simple."""
    frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        sys.stdout.write(f"\r{M}[{frames[i % len(frames)]}]{NC} {message}  ")
        sys.stdout.flush()
        time.sleep(0.07)
        i += 1
    sys.stdout.write(f"\r{' ' * (len(message) + 10)}\r")
    sys.stdout.flush()


def status_color(active):
    """Retourne une couleur selon le statut actif/inactif."""
    if isinstance(active, bool):
        return G if active else R
    s = str(active).lower()
    if s in ('1', 'active', 'actif', 'true', 'yes', 'oui'):
        return G
    if s in ('trial', 'essai'):
        return Y
    return R


def format_date(raw):
    """Formate un timestamp ou une chaîne date en format lisible."""
    if not raw or raw in ('0', 'None', '', 'null'):
        return f"{Y}Non définie{NC}"
    try:
        ts = int(raw)
        if ts <= 0:
            return f"{Y}Non définie{NC}"
        dt = datetime.fromtimestamp(ts)
        return dt.strftime('%d/%m/%Y à %H:%M')
    except (ValueError, TypeError, OSError):
        pass
    # Essai format texte (ex: "2024-12-31 23:59:59")
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%d/%m/%Y'):
        try:
            dt = datetime.strptime(str(raw).strip(), fmt)
            return dt.strftime('%d/%m/%Y à %H:%M')
        except ValueError:
            continue
    return str(raw)


def compute_duration(created_raw, expire_raw):
    """Calcule la durée d'un abonnement en jours / mois."""
    try:
        def to_dt(val):
            try:
                ts = int(val)
                return datetime.fromtimestamp(ts) if ts > 0 else None
            except (ValueError, TypeError):
                pass
            for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
                try:
                    return datetime.strptime(str(val).strip(), fmt)
                except ValueError:
                    continue
            return None

        dt_created = to_dt(created_raw)
        dt_expire  = to_dt(expire_raw)
        if not dt_created or not dt_expire:
            return f"{Y}Inconnue{NC}"
        delta = dt_expire - dt_created
        days  = delta.days
        if days < 0:
            return f"{R}Expiré{NC}"
        months = days // 30
        if months >= 1:
            return f"{G}{months} mois ({days} jours){NC}"
        return f"{G}{days} jours{NC}"
    except Exception:
        return f"{Y}Inconnue{NC}"


def is_expired(expire_raw):
    """Vérifie si l'abonnement est expiré."""
    try:
        try:
            ts = int(expire_raw)
            dt = datetime.fromtimestamp(ts)
        except (ValueError, TypeError):
            for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
                try:
                    dt = datetime.strptime(str(expire_raw).strip(), fmt)
                    break
                except ValueError:
                    continue
            else:
                return False
        return dt < datetime.now()
    except Exception:
        return False


def validate_mac(mac):
    """Valide et normalise une adresse MAC."""
    mac = mac.upper().replace('-', ':').strip()
    pattern = r'^([0-9A-F]{2}:){5}[0-9A-F]{2}$'
    if re.match(pattern, mac):
        return mac
    # Essai sans séparateurs (AABBCCDDEEFF)
    raw = mac.replace(':', '').replace('-', '')
    if len(raw) == 12 and re.match(r'^[0-9A-F]{12}$', raw):
        return ':'.join(raw[i:i+2] for i in range(0, 12, 2))
    return None


def normalize_url(url):
    """Normalise une URL de serveur IPTV."""
    url = url.strip().rstrip('/')
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    return url


def print_results_box(title, rows):
    """
    Affiche un tableau de résultats encadré.
    rows : liste de tuples (label, valeur)
    """
    # Calcul de la largeur
    max_label = max(len(r[0]) for r in rows) if rows else 10
    max_val   = 40  # Tronquer les très longues valeurs
    width     = max_label + max_val + 7

    top    = f'{C}╔{"═" * width}╗{NC}'
    sep    = f'{C}╠{"═" * width}╣{NC}'
    bot    = f'{C}╚{"═" * width}╝{NC}'
    title_line = f'{C}║{NC}{W}{title.center(width)}{NC}{C}║{NC}'

    print()
    print(top)
    print(title_line)
    print(sep)
    for label, val in rows:
        # Supprimer les codes ANSI pour mesurer la longueur réelle
        ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
        clean_val   = ansi_escape.sub('', str(val))
        padding     = max_val - len(clean_val[:max_val])
        label_pad   = max_label - len(label)
        line = (f'{C}║{NC}  {Y}{label}{NC}'
                f'{" " * label_pad}  {D}│{NC}  '
                f'{val[:max_val]}{" " * padding}  {C}║{NC}')
        print(line)
    print(bot)
    print()


# ════════════════════════════════════════════════════════
#  SCANNER — STALKER PORTAL (Adresse MAC)
# ════════════════════════════════════════════════════════

class StalkerScanner:
    """
    Scanner pour serveurs IPTV utilisant le middleware Stalker Portal.
    Authentification par adresse MAC (comme les boîtiers MAG).
    """

    # En-têtes imitant un décodeur MAG250 réel
    BASE_HEADERS = {
        'User-Agent': (
            'Mozilla/5.0 (QtEmbedded; U; Linux; C) '
            'AppleWebKit/533.3 (KHTML, like Gecko) '
            'MAG200 stbapp ver: 2 rev: 250 Safari/533.3'
        ),
        'Accept': '*/*',
        'Accept-Charset': 'UTF-8,*;q=0.8',
        'X-User-Agent': 'Model: MAG250; Link: WiFi',
        'Referer': '',
    }

    def __init__(self, server_url, mac):
        self.server_url = server_url.rstrip('/')
        self.mac        = mac
        self.token      = None
        self.session    = requests.Session()
        self.session.headers.update(self.BASE_HEADERS)
        self.session.headers['Referer'] = f"{self.server_url}/c/"
        self._set_cookies()

    # ── Helpers internes ──────────────────────────────────

    def _set_cookies(self, token=None):
        cookie_str = f"mac={self.mac}; stb_lang=en; timezone=Europe/Paris"
        if token:
            cookie_str += f"; token={token}"
        self.session.headers['Cookie'] = cookie_str

    def _portal_url(self):
        return f"{self.server_url}/portal.php"

    def _get(self, params, timeout=12):
        """Effectue un GET sur portal.php avec les paramètres donnés."""
        try:
            r = self.session.get(
                self._portal_url(),
                params=params,
                timeout=timeout,
                verify=False,
            )
            r.raise_for_status()
            return r.json()
        except requests.exceptions.Timeout:
            raise ConnectionError("Délai d'attente dépassé (timeout).")
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Impossible de joindre le serveur.")
        except (ValueError, requests.exceptions.JSONDecodeError):
            raise ValueError("Réponse non-JSON du serveur (portail non reconnu).")
        except requests.exceptions.HTTPError as e:
            raise ConnectionError(f"Erreur HTTP {e.response.status_code}.")

    # ── Étapes d'authentification ─────────────────────────

    def _handshake(self):
        """Étape 1 : récupérer le token d'authentification."""
        data = self._get({
            'type': 'stb',
            'action': 'handshake',
            'token': '',
            'JsHttpRequest': '1-xml',
        })
        token = data.get('js', {}).get('token', '')
        if not token:
            raise ValueError("Handshake échoué : aucun token reçu. "
                             "Vérifiez l'URL ou l'adresse MAC.")
        self.token = token
        self._set_cookies(token)
        self.session.headers['Authorization'] = f"Bearer {token}"

    def _get_profile(self):
        """Étape 2 : initialiser la session (profil STB)."""
        self._get({
            'type': 'stb',
            'action': 'get_profile',
            'hd': '1',
            'num_banks': '2',
            'stb_type': 'MAG250',
            'client_type': 'STB',
            'image_version': '218',
            'video_out': 'hdmi',
            'JsHttpRequest': '1-xml',
        })

    # ── Récupération des données ──────────────────────────

    def _account_info(self):
        """Récupère les informations du compte abonné."""
        return self._get({
            'type': 'account_info',
            'action': 'get_main_info',
            'JsHttpRequest': '1-xml',
        }).get('js', {})

    def _count_channels(self):
        """Compte le nombre de chaînes en direct."""
        try:
            data = self._get({
                'type': 'itv',
                'action': 'get_all_channels',
                'JsHttpRequest': '1-xml',
            })
            js = data.get('js', {})
            if isinstance(js, dict):
                return int(js.get('total_items', 0))
            if isinstance(js, list):
                return len(js)
        except Exception:
            pass
        return 0

    def _count_vod(self):
        """Compte le nombre de films (VOD)."""
        try:
            data = self._get({
                'type': 'vod',
                'action': 'get_ordered_list',
                'category': '*',
                'sortby': 'added',
                'p': '1',
                'pg': '1',
                'JsHttpRequest': '1-xml',
            })
            js = data.get('js', {})
            if isinstance(js, dict):
                return int(js.get('total_items', 0))
        except Exception:
            pass
        return 0

    def _count_series(self):
        """Compte le nombre de séries."""
        try:
            data = self._get({
                'type': 'series',
                'action': 'get_ordered_list',
                'movie_id': '0',
                'season_id': '0',
                'episode_id': '0',
                'JsHttpRequest': '1-xml',
            })
            js = data.get('js', {})
            if isinstance(js, dict):
                return int(js.get('total_items', 0))
        except Exception:
            pass
        return 0

    # ── Point d'entrée public ─────────────────────────────

    def scan(self):
        """
        Effectue le scan complet.
        Retourne un dict avec toutes les informations ou lève une exception.
        """
        # Authentification
        spin("Établissement de la connexion (handshake)…", 0.8)
        self._handshake()

        spin("Initialisation du profil STB…", 0.6)
        self._get_profile()

        # Infos compte
        spin("Récupération des informations du compte…", 0.8)
        info = self._account_info()

        # Extraction des champs — deux niveaux possibles selon le portail
        acc = info.get('account_info', info)

        mac_addr     = info.get('mac', self.mac)
        status_raw   = acc.get('status', info.get('status', '0'))
        tariff_name  = (acc.get('tariff_name')
                        or info.get('tariff_name', 'Standard'))
        created_raw  = acc.get('created', '')
        expire_raw   = (acc.get('expire')
                        or info.get('tariff_expired_date', ''))

        # Compteurs (non bloquants)
        spin("Comptage des chaînes en direct…", 0.8)
        nb_channels = self._count_channels()

        spin("Comptage des films (VOD)…", 0.8)
        nb_vod = self._count_vod()

        spin("Comptage des séries…", 0.8)
        nb_series = self._count_series()

        expired = is_expired(expire_raw)
        active  = (str(status_raw) in ('1', 'active') and not expired)

        return {
            'protocole':     'Stalker Portal',
            'serveur':        self.server_url,
            'mac':            mac_addr,
            'statut':         'Actif' if active else ('Expiré' if expired else 'Inactif'),
            'statut_actif':   active,
            'type_abonnement': tariff_name,
            'date_creation':  format_date(created_raw),
            'date_expiration': format_date(expire_raw),
            'duree':          compute_duration(created_raw, expire_raw),
            'nb_chaines':     nb_channels,
            'nb_films':       nb_vod,
            'nb_series':      nb_series,
        }


# ════════════════════════════════════════════════════════
#  SCANNER — XTREAM CODES (Utilisateur / Mot de passe)
# ════════════════════════════════════════════════════════

class XtreamScanner:
    """
    Scanner pour serveurs IPTV utilisant l'API Xtream Codes.
    Authentification par nom d'utilisateur et mot de passe.
    """

    def __init__(self, server_url, username, password):
        self.server_url = server_url.rstrip('/')
        self.username   = username
        self.password   = password
        self.session    = requests.Session()
        self.session.headers.update({
            'User-Agent': 'IPTV Scanner / Ghost v1.0',
        })

    # ── Helpers ──────────────────────────────────────────

    def _api_url(self):
        return f"{self.server_url}/player_api.php"

    def _base_params(self):
        return {'username': self.username, 'password': self.password}

    def _get(self, extra_params=None, timeout=15):
        params = self._base_params()
        if extra_params:
            params.update(extra_params)
        try:
            r = self.session.get(
                self._api_url(),
                params=params,
                timeout=timeout,
                verify=False,
            )
            r.raise_for_status()
            return r.json()
        except requests.exceptions.Timeout:
            raise ConnectionError("Délai d'attente dépassé (timeout).")
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Impossible de joindre le serveur.")
        except (ValueError, requests.exceptions.JSONDecodeError):
            raise ValueError("Réponse non-JSON du serveur (API non reconnue).")
        except requests.exceptions.HTTPError as e:
            raise ConnectionError(f"Erreur HTTP {e.response.status_code}.")

    # ── Récupération des données ──────────────────────────

    def _authenticate(self):
        """Authentification et récupération des infos utilisateur/serveur."""
        data = self._get()
        if not data or 'user_info' not in data:
            raise ValueError(
                "Authentification échouée : identifiants incorrects "
                "ou serveur non compatible Xtream Codes."
            )
        return data

    def _count_live(self):
        """Compte les chaînes en direct."""
        try:
            data = self._get({'action': 'get_live_streams'})
            if isinstance(data, list):
                return len(data)
        except Exception:
            pass
        return 0

    def _count_vod(self):
        """Compte les films VOD."""
        try:
            data = self._get({'action': 'get_vod_streams'})
            if isinstance(data, list):
                return len(data)
        except Exception:
            pass
        return 0

    def _count_series(self):
        """Compte les séries."""
        try:
            data = self._get({'action': 'get_series'})
            if isinstance(data, list):
                return len(data)
        except Exception:
            pass
        return 0

    # ── Point d'entrée public ─────────────────────────────

    def scan(self):
        """Effectue le scan complet. Retourne un dict avec les infos."""
        spin("Connexion à l'API Xtream Codes…", 0.8)
        data = self._authenticate()

        user   = data['user_info']
        server = data.get('server_info', {})

        status_raw  = user.get('status', '0')
        is_trial    = str(user.get('is_trial', '0')) == '1'
        created_raw = user.get('created_at', '')
        expire_raw  = user.get('exp_date', '')
        max_conn    = user.get('max_connections', '1')
        active_conn = user.get('active_cons', '0')

        expired = is_expired(expire_raw)
        active  = (status_raw.lower() == 'active' and not expired)

        if is_trial:
            tariff = 'Essai gratuit'
        elif active:
            tariff = f'Premium (max {max_conn} connexion{"s" if int(max_conn) > 1 else ""})'
        else:
            tariff = 'Standard'

        # Compteurs (non bloquants)
        spin("Comptage des chaînes en direct…", 0.8)
        nb_channels = self._count_live()

        spin("Comptage des films (VOD)…", 0.8)
        nb_vod = self._count_vod()

        spin("Comptage des séries…", 0.8)
        nb_series = self._count_series()

        return {
            'protocole':      'Xtream Codes',
            'serveur':         self.server_url,
            'utilisateur':     user.get('username', self.username),
            'statut':         'Actif' if active else ('Expiré' if expired else 'Inactif'),
            'statut_actif':    active,
            'essai':           is_trial,
            'connexions':      f"{active_conn} / {max_conn}",
            'type_abonnement': tariff,
            'date_creation':   format_date(created_raw),
            'date_expiration': format_date(expire_raw),
            'duree':           compute_duration(created_raw, expire_raw),
            'nb_chaines':      nb_channels,
            'nb_films':        nb_vod,
            'nb_series':       nb_series,
        }


# ════════════════════════════════════════════════════════
#  AFFICHAGE DES RÉSULTATS
# ════════════════════════════════════════════════════════

def display_results(result):
    """Affiche les résultats du scan dans un tableau coloré."""
    sc  = status_color(result.get('statut_actif', False))
    proto = result['protocole']

    print()
    print(f"{SEP}")
    print(f"  {C}RÉSULTATS DU SCAN  {D}─  {W}{proto}{NC}")
    print(f"{SEP}")
    print()

    rows = []

    # Infos connexion
    rows.append(('Serveur',          f"{W}{result['serveur']}{NC}"))

    if proto == 'Stalker Portal':
        rows.append(('Adresse MAC',  f"{C}{result['mac']}{NC}"))
    else:
        rows.append(('Utilisateur',  f"{C}{result['utilisateur']}{NC}"))
        rows.append(('Connexions',   f"{W}{result['connexions']}{NC}"))

    # Statut
    statut_str = result['statut']
    rows.append(('Statut',           f"{sc}{statut_str}{NC}"))

    # Abonnement
    rows.append(('Type abonnement',  f"{M}{result['type_abonnement']}{NC}"))
    rows.append(('Durée totale',     result['duree']))
    rows.append(('Date création',    f"{D}{result['date_creation']}{NC}"))

    expire_col = R if is_expired_from_result(result) else G
    rows.append(('Date expiration',  f"{expire_col}{result['date_expiration']}{NC}"))

    # Contenu
    rows.append(('',                 ''))   # séparateur vide
    rows.append(('Chaînes en direct', f"{G}{result['nb_chaines']:,}{NC}".replace(',', ' ')))
    rows.append(('Films (VOD)',       f"{B}{result['nb_films']:,}{NC}".replace(',', ' ')))
    rows.append(('Séries',            f"{Y}{result['nb_series']:,}{NC}".replace(',', ' ')))

    print_results_box(f"  {proto}  ", rows)


def is_expired_from_result(result):
    """Détecte si le résultat indique un abonnement expiré."""
    return result.get('statut') == 'Expiré' or not result.get('statut_actif', True)


def save_to_file(result, filename=None):
    """Sauvegarde les résultats dans un fichier texte."""
    if not filename:
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"scan_iptv_{ts}.txt"

    ansi_escape = re.compile(r'\x1b\[[0-9;]*m')

    lines = [
        "=" * 55,
        " GHOST IPTV SCANNER — Rapport de Scan",
        f" Date : {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}",
        "=" * 55,
        "",
    ]
    for key, val in result.items():
        clean_val = ansi_escape.sub('', str(val))
        lines.append(f"  {key:<20} : {clean_val}")
    lines += ["", "=" * 55, ""]

    with open(filename, 'a', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"{OK}Résultats sauvegardés dans : {W}{filename}{NC}")
    return filename


# ════════════════════════════════════════════════════════
#  MENUS INTERACTIFS
# ════════════════════════════════════════════════════════

def menu_stalker():
    """Menu pour scanner un serveur Stalker Portal."""
    print()
    print(f"{C}╔══════════════════════════════════════╗{NC}")
    print(f"{C}║   SCANNER — STALKER PORTAL (MAC)     ║{NC}")
    print(f"{C}╚══════════════════════════════════════╝{NC}")
    print()
    print(f"{INF}Exemple d'URL  : {D}http://monserveur.com:8080{NC}")
    print(f"{INF}Exemple de MAC : {D}00:1A:79:XX:XX:XX{NC}")
    print()

    # URL du serveur
    server_url = ask("URL du serveur IPTV")
    if not server_url:
        return
    server_url = normalize_url(server_url)

    # Adresse MAC
    mac_raw = ask("Adresse MAC de la box (ex: 00:1A:79:AB:CD:EF)")
    if not mac_raw:
        return
    mac = validate_mac(mac_raw)
    if not mac:
        print(f"{NOK}Adresse MAC invalide : {mac_raw}")
        print(f"{INF}Format attendu : XX:XX:XX:XX:XX:XX")
        return

    print()
    print(f"{PRG}Scan en cours sur {W}{server_url}{NC} avec MAC {C}{mac}{NC}…")
    print()

    try:
        requests.packages.urllib3.disable_warnings()
        scanner = StalkerScanner(server_url, mac)
        result  = scanner.scan()
        display_results(result)
        _ask_save(result)
    except (ConnectionError, ValueError) as e:
        print(f"\n{NOK}{R}{e}{NC}")
    except Exception as e:
        print(f"\n{NOK}Erreur inattendue : {R}{e}{NC}")


def menu_xtream():
    """Menu pour scanner un serveur Xtream Codes."""
    print()
    print(f"{C}╔══════════════════════════════════════════╗{NC}")
    print(f"{C}║  SCANNER — XTREAM CODES (USER / PASS)   ║{NC}")
    print(f"{C}╚══════════════════════════════════════════╝{NC}")
    print()
    print(f"{INF}Exemple d'URL : {D}http://monserveur.com:8080{NC}")
    print()

    server_url = ask("URL du serveur IPTV")
    if not server_url:
        return
    server_url = normalize_url(server_url)

    username = ask("Nom d'utilisateur")
    if not username:
        return

    password = ask("Mot de passe")
    if not password:
        return

    print()
    print(f"{PRG}Scan en cours sur {W}{server_url}{NC} "
          f"avec l'utilisateur {C}{username}{NC}…")
    print()

    try:
        requests.packages.urllib3.disable_warnings()
        scanner = XtreamScanner(server_url, username, password)
        result  = scanner.scan()
        display_results(result)
        _ask_save(result)
    except (ConnectionError, ValueError) as e:
        print(f"\n{NOK}{R}{e}{NC}")
    except Exception as e:
        print(f"\n{NOK}Erreur inattendue : {R}{e}{NC}")


def _ask_save(result):
    """Demande à l'utilisateur s'il veut sauvegarder les résultats."""
    print()
    choice = ask("Sauvegarder les résultats dans un fichier ? [o/N]")
    if choice and choice.lower() in ('o', 'oui', 'y', 'yes'):
        fname = ask("Nom du fichier (Entrée = nom auto)")
        save_to_file(result, fname if fname else None)


def print_main_menu():
    """Affiche le menu principal."""
    print(f"{SEP}")
    print(f"  {C}MENU PRINCIPAL{NC}")
    print(f"{SEP}")
    print()
    print(f"  {M}[1]{NC}  Scanner un serveur {W}Stalker Portal{NC} (Adresse MAC)")
    print(f"  {M}[2]{NC}  Scanner un serveur {W}Xtream Codes{NC}   (User / Mot de passe)")
    print()
    print(f"  {D}[0]{NC}  {D}Quitter{NC}")
    print()


# ════════════════════════════════════════════════════════
#  POINT D'ENTRÉE PRINCIPAL
# ════════════════════════════════════════════════════════

def main():
    # Désactiver les avertissements SSL (serveurs IPTV souvent sans cert valide)
    try:
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    except Exception:
        pass

    print_banner()

    while True:
        print_main_menu()
        choice = ask("Votre choix")

        if choice is None or choice == '0':
            print()
            print(f"{INF}Merci d'avoir utilisé {M}Ghost IPTV Scanner{NC}. À bientôt !")
            print()
            sys.exit(0)

        elif choice == '1':
            menu_stalker()

        elif choice == '2':
            menu_xtream()

        else:
            print(f"\n{NOK}Option invalide. Choisissez {M}1{NC}, {M}2{NC} ou {M}0{NC}.\n")

        # Pause avant de réafficher le menu
        print()
        try:
            input(f"{D}Appuyez sur Entrée pour continuer…{NC}")
        except (KeyboardInterrupt, EOFError):
            print()

        print_banner()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{INF}Interruption utilisateur. Au revoir !\n")
        sys.exit(0)

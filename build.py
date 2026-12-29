#!/usr/bin/env python3
"""Build the WorldInColours static storefront.

Reads the product catalogue defined below (source of truth:
~/memory/topics/digital-shop-products.md), copies + web-optimises the
cover images into images/, and generates index.html, style.css,
script.js and README.md in ~/workspace/site-worldincolours/.

Run: python3 build.py
Deploy: drag the whole folder into Cloudflare Pages (or `npx wrangler
pages deploy .`), no build step needed.
"""
import os
import re
import json
import html as _html
from PIL import Image

BASE = '/home/hatch/workspace/your_files/produse-digitale'
OUT = '/home/hatch/workspace/site-worldincolours'
IMG = os.path.join(OUT, 'images')
os.makedirs(IMG, exist_ok=True)

# (payhip_code, title, price_usd, category, kind, image_relpath, fallback_relpath)
# categories: sets, singles, tropical-sets, tropical-singles,
#             vintage-sets, vintage-singles, christmas
# kinds: set3, set6, single
# NOTE (27 Dec 2026, 22:16 EET): the site shows ONLY the improved (premium
# high-res) products for now — 50 premium products (12 sets + 38 singles =
# 38 distinct artworks). The other products come back gradually as they are
# upgraded (Alexandra's decision).
# 22:42 EET: Nativity (rT3hk) + Christmas Village (cnQdr) were also taken off
# the site until they get the premium treatment too; the 'christmas' filter
# was removed with them and comes back when they do.
# 28 Dec 2026, 00:24 EET: standing rule (her words) — after every Payhip
# update, the same items go on the site too (and get new Pinterest pins):
# "Pune-l si pe site. Si procedează asa cu toate articolele dupa ce le pui
# pe Payhip". Magnolia set added 28 Dec (Payhip update + pins done 00:20 EET).
# Gold set added 28 Dec 02:26 EET (Payhip update done; site 32 -> 36 products).
# Blue set added 28 Dec (Payhip update done + verified 11:37 EET; site 36 -> 40 products).
# Ficus Benjamina set added 28 Dec 23:42 EET (Payhip publish approved, pending sign-in; site 40 -> 48 products with conifer).
# Conifer set added 28 Dec 23:42 EET (Payhip publish approved 23:11 EET, pending sign-in).
# Blush Peony Bouquet single (fPiqB) added 29 Dec 2026 (Payhip premium publish done 17:28 EET; site 48 -> 49 products). It is a lone single, not part of a set — see RELATED_EXTRA below for its "You may also like" row.
# Yellow Daffodil Bouquet single (XGZmM) added 29 Dec 2026 (Payhip premium publish in progress; site 49 -> 50 products). Also a lone single, not part of a set — second entry in RELATED_EXTRA below. Its lifestyle v2 photo (cozy boho, yellow + sage) already sits in images/; the band thumbnail is images/banda/lifestyle-yellow-daffodil-bouquet-v2-thumb.jpg.
# PRODUCTS is in live Payhip storefront order.
# Category filters only filter; the grid order is this list's order.
PRODUCTS = [
    ('Oi7Z9', 'Premium White Flowers Watercolour Prints — Garden Rose, Lily & Camellia | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-premium-flori-albe/coperta-lifestyle.jpg', ''),
    ('A03Fb', 'White Garden Rose Watercolour Print — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-premium-flori-albe/mockup-trandafir-alb-rama-stejar.jpg', 'set-premium-flori-albe/print-1-trandafir-alb.jpg'),
    ('8E0uS', 'White Lily Watercolour Print — Delicate Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-premium-flori-albe/mockup-crin-alb-rama-stejar.jpg', 'set-premium-flori-albe/print-2-crin-alb.jpg'),
    ('oflNC', 'White Camellia Watercolour Print — Classic Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-premium-flori-albe/mockup-camelie-alba-rama-stejar.jpg', 'set-premium-flori-albe/print-3-camelie-alba.jpg'),
    ('VJUrq', 'Premium White Poppies Watercolour Prints — Poppy in Bloom, Poppy Bud & Two Poppies | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-maci-albi/coperta-lifestyle.jpg', ''),
    ('pyVcO', 'White Poppy in Bloom Watercolour Print — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-maci-albi/mockup-mac-alb-rama-stejar.jpg', 'set-maci-albi/print-1-mac-alb.jpg'),
    ('UnNQt', 'White Poppy Bud Watercolour Print — Delicate Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-maci-albi/mockup-mac-alb-boboc-rama-stejar.jpg', 'set-maci-albi/print-2-mac-alb-boboc.jpg'),
    ('0eCpP', 'Two White Poppies Watercolour Print — Classic Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-maci-albi/mockup-maci-albi-doi-rama-stejar.jpg', 'set-maci-albi/print-3-maci-albi-doi.jpg'),
    ('Dz6g7', 'Premium Red Poppies Watercolour Prints — Poppy in Bloom, Poppy Bud & Two Poppies | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-maci/coperta-lifestyle.jpg', ''),
    ('I8VAP', 'Red Poppy in Bloom Watercolour Print — Bold Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-maci/mockup-mac-in-florit-rama-stejar.jpg', 'set-maci/print-1-mac.jpg'),
    ('BFg8L', 'Red Poppy Bud Watercolour Print — Delicate Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-maci/mockup-mac-boboc-rama-stejar.jpg', 'set-maci/print-2-mac-boboc.jpg'),
    ('FPRUu', 'Two Red Poppies Watercolour Print — Classic Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-maci/mockup-maci-doi-rama-stejar.jpg', 'set-maci/print-3-maci-doi.jpg'),
    ('5akyB', 'Premium Tulip Watercolour Prints — Pink, Yellow & White | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-lalele/coperta-lifestyle.jpg', ''),
    ('EnP8H', 'Pink Tulip Watercolour Print — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-lalele/mockup-lalea-roz-rama-stejar.jpg', 'set-lalele/print-1-lalea-roz.jpg'),
    ('k9qxV', 'Yellow Tulip Watercolour Print — Bright Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-lalele/mockup-lalea-galbena-rama-stejar.jpg', 'set-lalele/print-2-lalea-galbena.jpg'),
    ('htGsB', 'White Tulip Watercolour Print — Delicate Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-lalele/mockup-lalea-alba-rama-stejar.jpg', 'set-lalele/print-3-lalea-alba.jpg'),
    ('qJWXA', 'Premium Botanical Watercolour Prints — Magnolia, Peony & Orchid | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-arta-botanica-premium/coperta-lifestyle.jpg', ''),
    ('5MWd8', 'Magnolia Watercolour Print — Delicate Pink Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-arta-botanica-premium/mockup-magnolie-rama-stejar.jpg', 'set-arta-botanica-premium/print-1-magnolie-color.jpg'),
    ('m6hsU', 'Peony Watercolour Print — Blush Pink Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-arta-botanica-premium/mockup-bujor-rama-stejar.jpg', 'set-arta-botanica-premium/print-2-bujor-color.jpg'),
    ('DrRm3', 'Orchid Watercolour Print — Elegant White & Pink Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-arta-botanica-premium/mockup-orhidee-rama-stejar.jpg', 'set-arta-botanica-premium/print-3-orhidee-color.jpg'),
    ('hJ3cn', 'Gold Botanical Watercolour Prints on Dark Green — Eucalyptus, Fern & Magnolia | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-arta-botanica-premium-aurie/coperta-lifestyle.jpg', ''),
    ('aGvqD', 'Gold Eucalyptus Watercolour Print on Dark Green — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-arta-botanica-premium-aurie/mockup-eucalipt-rama-stejar.jpg', 'set-arta-botanica-premium-aurie/print-1-eucalipt-auriu.jpg'),
    ('Vynqp', 'Gold Fern Watercolour Print on Dark Green — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-arta-botanica-premium-aurie/mockup-feriga-rama-stejar.jpg', 'set-arta-botanica-premium-aurie/print-2-feriga-aurie.jpg'),
    ('V3Wbz', 'Gold Magnolia Watercolour Print on Dark Green — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-arta-botanica-premium-aurie/mockup-magnolie-rama-stejar.jpg', 'set-arta-botanica-premium-aurie/print-3-magnolie-aurie.jpg'),
    ('TDV7r', 'Premium Blue Flower Watercolour Prints — Hydrangea, Delphinium & Iris | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-flori-albastre-nou/coperta-lifestyle.jpg', ''),
    ('4FbYm', 'Blue Hydrangea Watercolour Print — Floral Bouquet on Cream | Instant Download', 2.99, 'singles', 'single', 'set-flori-albastre-nou/mockup-hortensie-rama-stejar.jpg', 'set-flori-albastre-nou/print-1-hortensie.jpg'),
    ('Tb3A2', 'Blue Delphinium Watercolour Print — Floral Bouquet on Cream | Instant Download', 2.99, 'singles', 'single', 'set-flori-albastre-nou/mockup-delphinium-rama-stejar.jpg', 'set-flori-albastre-nou/print-2-delphinium.jpg'),
    ('cuf0q', 'Blue Iris Watercolour Print — Floral Bouquet on Cream | Instant Download', 2.99, 'singles', 'single', 'set-flori-albastre-nou/mockup-iris-rama-stejar.jpg', 'set-flori-albastre-nou/print-3-iris.jpg'),
    ('3jnu6', 'Premium Savanna Plants Watercolour Prints — Acacia, Baobab & Aloe | Set of 3 Botanical Wall Art | Instant Download', 6, 'tropical-sets', 'set3', 'set-plante-savana/coperta-lifestyle.jpg', ''),
    ('es0aO', 'Acacia Watercolour Print — Savanna Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-plante-savana/mockup-acacia-rama-stejar.jpg', 'set-plante-savana/print-1-acacia.jpg'),
    ('8N9pY', 'Baobab Watercolour Print — Savanna Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-plante-savana/mockup-baobab-rama-stejar.jpg', 'set-plante-savana/print-2-baobab.jpg'),
    ('RimrF', 'Aloe Watercolour Print — Savanna Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-plante-savana/mockup-aloe-rama-stejar.jpg', 'set-plante-savana/print-3-aloe.jpg'),
    ('RCtvU', 'Premium Exotic Flower Watercolour Prints — Bird of Paradise, Protea & Hibiscus | Set of 3 Botanical Wall Art | Instant Download', 6, 'tropical-sets', 'set3', 'set-premium-exotic/coperta-lifestyle.jpg', ''),
    ('3f9oe', 'Bird of Paradise Watercolour Print — Exotic Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-premium-exotic/mockup-strelitzia-rama-stejar.jpg', 'set-premium-exotic/print-1-strelitzia.jpg'),
    ('K36CJ', 'Protea Watercolour Print — Exotic Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-premium-exotic/mockup-protea-rama-stejar.jpg', 'set-premium-exotic/print-2-protea.jpg'),
    ('DkZS3', 'Hibiscus Watercolour Print — Tropical Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-premium-exotic/mockup-hibiscus-rama-stejar.jpg', 'set-premium-exotic/print-3-hibiscus.jpg'),
    ('KX0iJ', 'Premium Tropical Plants Watercolour Prints — Fiddle-Leaf Fig, Alocasia & Calathea | Set of 3 Botanical Wall Art | Instant Download', 6, 'tropical-sets', 'set3', 'set-plante-tropicale-nou/coperta-lifestyle.jpg', ''),
    ('T3gvH', 'Fiddle-Leaf Fig Watercolour Print — Tropical Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-plante-tropicale-nou/mockup-ficus-rama-stejar.jpg', 'set-plante-tropicale-nou/print-1-ficus-nou.jpg'),
    ('oNAVD', 'Alocasia Watercolour Print — Tropical Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-plante-tropicale-nou/mockup-alocasia-rama-stejar.jpg', 'set-plante-tropicale-nou/print-2-alocasia-nou.jpg'),
    ('nBJk9', 'Calathea Watercolour Print — Tropical Botanical Wall Art | Instant Download', 2.99, 'tropical-singles', 'single', 'set-plante-tropicale-nou/mockup-calathea-rama-stejar.jpg', 'set-plante-tropicale-nou/print-3-calathea-nou.jpg'),
    ('pOqDn', 'Premium Ficus Benjamina Watercolour Prints — Cascading Branches, Crossing Branches & Branch Tip | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-ficus-benjamina-nou/coperta-lifestyle.jpg', ''),
    ('67QgE', 'Ficus Benjamina Cascading Branches Watercolour Print — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-ficus-benjamina-nou/mockup-benjamina-cascada-rama-stejar.jpg', 'set-ficus-benjamina-nou/print-1-benjamina-cascada.jpg'),
    ('46W5o', 'Ficus Benjamina Crossing Branches Watercolour Print — Elegant Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-ficus-benjamina-nou/mockup-benjamina-incrucisate-rama-stejar.jpg', 'set-ficus-benjamina-nou/print-2-benjamina-incrucisate-v4a.jpg'),
    ('xrtCQ', 'Ficus Benjamina Branch Tip Watercolour Print — Delicate Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-ficus-benjamina-nou/mockup-benjamina-varf-rama-stejar.jpg', 'set-ficus-benjamina-nou/print-3-benjamina-varf-v5a.jpg'),
    ('QuyAI', 'Premium Conifer Watercolour Prints — Pine, Spruce & Cedar | Set of 3 Botanical Wall Art | Instant Download', 6, 'sets', 'set3', 'set-conifere-nou/coperta-lifestyle.jpg', ''),
    ('PfA8g', 'Pine Watercolour Print — Evergreen Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-conifere-nou/mockup-conifere-pin-rama-stejar.jpg', 'set-conifere/print-1-pin.jpg'),
    ('V21Rk', 'Spruce Watercolour Print — Evergreen Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-conifere-nou/mockup-conifere-molid-rama-stejar.jpg', 'set-conifere/print-2-molid.jpg'),
    ('2hq0n', 'Cedar Watercolour Print — Evergreen Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'set-conifere-nou/mockup-conifere-cedru-rama-stejar.jpg', 'set-conifere-nou/cedru-vB2a-teal-moderat.jpg'),
    ('fPiqB', 'Blush Peony Bouquet Watercolour Print — Romantic Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'buchet-bujori-nou/mockup-buchet-bujori-rama-stejar.jpg', 'buchet-bujori-nou/formate/buchet-bujori-3x4.jpg'),
    ('XGZmM', 'Yellow Daffodil Bouquet Watercolour Print — Cheerful Spring Botanical Wall Art | Instant Download', 2.99, 'singles', 'single', 'buchet-narcise-nou/mockup-buchet-narcise-rama-stejar.jpg', 'buchet-narcise-nou/formate/buchet-narcise-3x4.jpg'),
]
# ---- Product pages (29 Dec 2026) ----
# Explicit slugs per Payhip code: short, lowercase, hyphenated, unique.
# Product pages live at https://worldincolours.com/products/<slug>.html
SLUGS = {
    'Oi7Z9': 'white-flowers-set',
    'A03Fb': 'white-garden-rose',
    '8E0uS': 'white-lily',
    'oflNC': 'white-camellia',
    'VJUrq': 'white-poppies-set',
    'pyVcO': 'white-poppy-in-bloom',
    'UnNQt': 'white-poppy-bud',
    '0eCpP': 'two-white-poppies',
    'Dz6g7': 'red-poppies-set',
    'I8VAP': 'red-poppy-in-bloom',
    'BFg8L': 'red-poppy-bud',
    'FPRUu': 'two-red-poppies',
    '5akyB': 'tulip-set',
    'EnP8H': 'pink-tulip',
    'k9qxV': 'yellow-tulip',
    'htGsB': 'white-tulip',
    'qJWXA': 'magnolia-peony-orchid-set',
    '5MWd8': 'magnolia',
    'm6hsU': 'peony',
    'DrRm3': 'orchid',
    'hJ3cn': 'gold-on-dark-green-set',
    'aGvqD': 'gold-eucalyptus',
    'Vynqp': 'gold-fern',
    'V3Wbz': 'gold-magnolia',
    'TDV7r': 'blue-flowers-set',
    '4FbYm': 'blue-hydrangea',
    'Tb3A2': 'blue-delphinium',
    'cuf0q': 'blue-iris',
    '3jnu6': 'savanna-plants-set',
    'es0aO': 'acacia',
    '8N9pY': 'baobab',
    'RimrF': 'aloe',
    'RCtvU': 'exotic-flowers-set',
    '3f9oe': 'bird-of-paradise',
    'K36CJ': 'protea',
    'DkZS3': 'hibiscus',
    'KX0iJ': 'tropical-plants-set',
    'T3gvH': 'fiddle-leaf-fig',
    'oNAVD': 'alocasia',
    'nBJk9': 'calathea',
    'pOqDn': 'ficus-benjamina-set',
    '67QgE': 'ficus-benjamina-cascading-branches',
    '46W5o': 'ficus-benjamina-crossing-branches',
    'xrtCQ': 'ficus-benjamina-branch-tip',
    'QuyAI': 'conifer-set',
    'PfA8g': 'pine',
    'V21Rk': 'spruce',
    '2hq0n': 'cedar',
    'fPiqB': 'blush-peony-bouquet',
    'XGZmM': 'yellow-daffodil-bouquet',
}


# ---- Product detail close-ups (29 Dec 2026) ----
# REMOVED 29 Dec 2026 at her say-so: detail photos stay on Payhip only,
# no Detail section on the product pages. Kept here commented, in case
# she wants them back on the site later.
# Only the Ficus Benjamina + Conifer products had detail photos.
# Singles got their own close-up; set pages got all 3 close-ups of their prints.
DETAILS = {}
# Former entries (ficus pOqDn/67QgE/46W5o/xrtCQ, conifer QuyAI/PfA8g/V21Rk/2hq0n):
#   'pOqDn': [('set-ficus-benjamina-nou/detaliu-benjamina-cascada.jpg', 'Detail — Cascading Branches'),
#             ('set-ficus-benjamina-nou/detaliu-benjamina-incrucisate.jpg', 'Detail — Crossing Branches'),
#             ('set-ficus-benjamina-nou/detaliu-benjamina-varf.jpg', 'Detail — Branch Tip')],
#   '67QgE': [('set-ficus-benjamina-nou/detaliu-benjamina-cascada.jpg', 'Detail — Cascading Branches')],
#   '46W5o': [('set-ficus-benjamina-nou/detaliu-benjamina-incrucisate.jpg', 'Detail — Crossing Branches')],
#   'xrtCQ': [('set-ficus-benjamina-nou/detaliu-benjamina-varf.jpg', 'Detail — Branch Tip')],
#   'QuyAI': [('set-conifere-nou/detaliu-conifere-pin.jpg', 'Detail — Pine'),
#             ('set-conifere-nou/detaliu-conifere-molid.jpg', 'Detail — Spruce'),
#             ('set-conifere-nou/detaliu-conifere-cedru.jpg', 'Detail — Cedar')],
#   'PfA8g': [('set-conifere-nou/detaliu-conifere-pin.jpg', 'Detail — Pine')],
#   'V21Rk': [('set-conifere-nou/detaliu-conifere-molid.jpg', 'Detail — Spruce')],
#   '2hq0n': [('set-conifere-nou/detaliu-conifere-cedru.jpg', 'Detail — Cedar')],


def product_slug(code):
    return SLUGS[code]


def _first_segment(title):
    return title.split(' | ')[0]


def _dash_parts(title):
    """Split the first title segment on the em dash: (left, right-or-'')."""
    first = _first_segment(title)
    if ' — ' in first:
        left, right = first.split(' — ', 1)
        return left.strip(), right.strip()
    return first.strip(), ''


def product_display_name(title, kind):
    """Name shown as the H1: full first segment for sets (it lists the
    flowers), left part only for singles (the right part is a generic
    adjective like 'Elegant Botanical Wall Art')."""
    left, _right = _dash_parts(title)
    if kind == 'set3':
        return _first_segment(title)
    return left


def _set_name(title):
    """Set name from the left title part, e.g. 'White Poppies',
    'Tropical Plants', 'Gold Botanical on Dark Green'."""
    left, _right = _dash_parts(title)
    name = left
    if name.startswith('Premium '):
        name = name[len('Premium '):]
    return name.replace(' Watercolour Prints', '').replace(' Watercolour Print', '')


def product_meta(title, kind):
    """Unique meta description per product, under 160 chars."""
    left, right = _dash_parts(title)
    if kind == 'set3':
        meta = ('Set of 3 %s watercolour prints — %s. Instant download, '
                '6 print sizes, up to A2 at 300 DPI.'
                % (_set_name(title), right))
    else:
        name = left.replace(' Watercolour Print', '').replace(' Watercolour Prints', '')
        meta = ('%s botanical watercolour print. Instant download, 6 print sizes, '
                'up to A2 at 300 DPI. Print at home.' % name)
    assert len(meta) <= 160, 'meta too long (%d): %s' % (len(meta), meta)
    return meta


def product_intro(title, kind):
    """One factual intro line for the product page, from the title."""
    left, right = _dash_parts(title)
    if kind == 'set3':
        return ('A set of 3 %s watercolour prints — %s — as an instant download. '
                'Print at home in any of six ready-to-print formats, up to A2 at 300 DPI.'
                % (_set_name(title), right))
    name = left.replace(' Watercolour Print', '').replace(' Watercolour Prints', '')
    return ('A botanical watercolour print of %s — as an instant download. '
            'Print at home in any of six ready-to-print formats, up to A2 at 300 DPI.' % name)


def product_seo_title(title):
    first = _first_segment(title)
    if first.startswith('Premium '):
        first = first[len('Premium '):]
    return first + ' | WorldInColours'


CATEGORIES = [
    ('all', 'All prints'),
    ('sets', 'Classic sets'),
    ('singles', 'Classic singles'),
    ('tropical-sets', 'Tropical sets'),
    ('tropical-singles', 'Tropical singles'),
    ('vintage-sets', 'Vintage sets'),
    ('vintage-singles', 'Vintage singles'),
]

KIND_LABEL = {'set3': 'Set of 3', 'set6': 'Set of 6', 'single': 'Single print'}

ARTICLES_SRC = '/home/hatch/workspace/goals/magazin-etsy-produse-digitale-din-culori/articole'
# (slug, markdown draft filename, publish date) — article pages live at
# https://worldincolours.com/articles/<slug>.html
# 28 Dec 2026: first 4 articles. They are published on the site first, then
# republished externally (Medium/Substack) with a canonical link back here.
# 29 Dec 2026: articles 05–08. Exception: 08 went to Substack first, at her say-so.
ARTICLES = [
    ('how-to-print-digital-art-at-home', '01-print-acasa.md', '2026-12-28'),
    ('how-to-choose-and-frame-a-botanical-print', '02-inramare.md', '2026-12-28'),
    ('seasonal-flowers-for-your-home', '03-flori-sezon.md', '2026-12-28'),
    ('watercolour-vs-photography-on-your-wall', '04-acuarela-vs-fotografie.md', '2026-12-28'),
    ('how-to-choose-the-right-wall-art-size-for-every-room', '05-dimensiune-perete.md', '2026-12-29'),
    ('gallery-walls-with-botanical-prints-a-beginners-guide', '06-galerie-perete.md', '2026-12-29'),
    ('botanical-prints-in-the-bedroom-calm-colours-for-better-sleep', '07-dormitor-culori-calme.md', '2026-12-29'),
    ('the-meaning-of-flowers-what-each-bloom-says-on-your-wall', '08-semnificatia-florilor.md', '2026-12-29'),
]

# ---- Romanian version (29 Dec 2026) ----
# Every page exists in English and Romanian; the language switch in the
# header links each page to its twin. English URLs never change.
# Romanian pages live under /ro/: /ro/index.html, /ro/articole/<slug>.html,
# /ro/produse/<slug>.html (same product slugs as English),
# /ro/termeni.html, /ro/confidentialitate.html.
CSS_VER = '29'

# Google Analytics 4 (29 Dec 2026, her ask 23:16 EET) — property
# "WorldInColours", Measurement ID G-09ZNMRHYMX, stream worldincolours.com.
# Consent Mode v2: analytics + ads storage DENIED by default; the cookie
# banner below grants analytics_storage only when the visitor accepts.
GA_ID = 'G-09ZNMRHYMX'


def ga_head_html():
    return ('<!-- Google Analytics 4, Consent Mode v2 (denied by default) -->\n'
            '<script>\n'
            "window.dataLayer = window.dataLayer || [];\n"
            "function gtag(){dataLayer.push(arguments);}\n"
            "gtag('consent', 'default', {'analytics_storage': 'denied', 'ad_storage': 'denied'});\n"
            '</script>\n'
            '<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '"></script>\n'
            '<script>\n'
            "gtag('js', new Date());\n"
            "gtag('config', '" + GA_ID + "');\n"
            '</script>')


COOKIE_TEXT = {
    'en': ("We use cookies to understand how visitors use our site "
           "(Google Analytics). You can accept or decline."),
    'ro': ("Folosim cookie-uri ca s\u0103 \u00een\u021belegem cum folosesc vizitatorii "
           "site-ul (Google Analytics). Po\u021bi accepta sau refuza."),
}
COOKIE_ACCEPT = {'en': 'Accept', 'ro': 'Accept'}
COOKIE_DECLINE = {'en': 'Decline', 'ro': 'Refuz'}


def cookie_banner_html(lang='en'):
    return ('<div class="cookie-banner" id="cookie-banner" hidden>\n'
            '  <p>' + COOKIE_TEXT[lang] + '</p>\n'
            '  <div class="cookie-banner-buttons">\n'
            '    <button type="button" class="cookie-accept">' + COOKIE_ACCEPT[lang] + '</button>\n'
            '    <button type="button" class="cookie-decline">' + COOKIE_DECLINE[lang] + '</button>\n'
            '  </div>\n'
            '</div>\n'
            '<script>\n'
            '(function () {\n'
            "  var banner = document.getElementById('cookie-banner');\n"
            '  var choice = null;\n'
            "  try { choice = localStorage.getItem('cookie-consent'); } catch (e) {}\n"
            "  if (choice === 'granted') {\n"
            "    gtag('consent', 'update', {'analytics_storage': 'granted'});\n"
            "  } else if (choice === 'denied') {\n"
            '    banner.hidden = true;\n'
            '  } else {\n'
            '    banner.hidden = false;\n'
            '  }\n'
            '  function save(value) {\n'
            "    try { localStorage.setItem('cookie-consent', value); } catch (e) {}\n"
            '    banner.hidden = true;\n'
            '  }\n'
            "  banner.querySelector('.cookie-accept').addEventListener('click', function () {\n"
            "    gtag('consent', 'update', {'analytics_storage': 'granted'});\n"
            "    save('granted');\n"
            '  });\n'
            "  banner.querySelector('.cookie-decline').addEventListener('click', function () {\n"
            "    save('denied');\n"
            '  });\n'
            '})();\n'
            '</script>')

ARTICLES_RO = [
    ('cum-sa-printezi-arta-digitala-acasa', '01-print-acasa-ro.md', '2026-12-29'),
    ('cum-sa-alegi-si-sa-inramezi-un-print-botanic', '02-inramare-ro.md', '2026-12-29'),
    ('flori-de-sezon-pentru-casa-ta', '03-flori-sezon-ro.md', '2026-12-29'),
    ('acuarela-vs-fotografie-pe-peretele-tau', '04-acuarela-vs-fotografie-ro.md', '2026-12-29'),
    ('cum-sa-alegi-dimensiunea-potrivita-a-artei-de-perete-pentru-fiecare-camera', '05-dimensiune-perete-ro.md', '2026-12-29'),
    ('pereti-galerie-cu-printuri-botanice-ghid-pentru-incepatori', '06-galerie-perete-ro.md', '2026-12-29'),
    ('printuri-botanice-in-dormitor-culori-calme-pentru-un-somn-mai-bun', '07-dormitor-culori-calme-ro.md', '2026-12-29'),
    ('semnificatia-florilor-ce-spune-fiecare-floare-pe-peretele-tau', '08-semnificatia-florilor-ro.md', '2026-12-29'),
]

# Romanian product titles, same structure as the English ones:
# 'Name — flowers | Set of 3 ... | Descărcare instant' (sets),
# 'Name — description | Descărcare instant' (singles).
# The display name is the first segment (sets) or its left part (singles),
# parsed by the same _dash_parts() helper.
RO_TITLES = {
    'Oi7Z9': 'Flori albe premium — Trandafir de grădină, Crin și Camelie | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'A03Fb': 'Trandafir alb de grădină — Print botanic acuarelă elegant | Descărcare instant',
    '8E0uS': 'Crin alb — Print botanic acuarelă delicat | Descărcare instant',
    'oflNC': 'Camelie albă — Print botanic acuarelă clasic | Descărcare instant',
    'VJUrq': 'Maci albi premium — Mac în floare, Boboc de mac și Doi maci | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'pyVcO': 'Mac alb în floare — Print botanic acuarelă elegant | Descărcare instant',
    'UnNQt': 'Boboc de mac alb — Print botanic acuarelă delicat | Descărcare instant',
    '0eCpP': 'Doi maci albi — Print botanic acuarelă clasic | Descărcare instant',
    'Dz6g7': 'Maci roșii premium — Mac în floare, Boboc de mac și Doi maci | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'I8VAP': 'Mac roșu în floare — Print botanic acuarelă îndrăzneț | Descărcare instant',
    'BFg8L': 'Boboc de mac roșu — Print botanic acuarelă delicat | Descărcare instant',
    'FPRUu': 'Doi maci roșii — Print botanic acuarelă clasic | Descărcare instant',
    '5akyB': 'Lalele premium — Roz, Galbenă și Albă | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'EnP8H': 'Lalea roz — Print botanic acuarelă elegant | Descărcare instant',
    'k9qxV': 'Lalea galbenă — Print botanic acuarelă luminos | Descărcare instant',
    'htGsB': 'Lalea albă — Print botanic acuarelă delicat | Descărcare instant',
    'qJWXA': 'Flori botanice premium — Magnolie, Bujor și Orhidee | Set de 3 printuri botanice acuarelă | Descărcare instant',
    '5MWd8': 'Magnolie — Print botanic acuarelă roz, delicat | Descărcare instant',
    'm6hsU': 'Bujor — Print botanic acuarelă roz pal | Descărcare instant',
    'DrRm3': 'Orhidee — Print botanic acuarelă alb și roz, elegant | Descărcare instant',
    'hJ3cn': 'Flori aurii pe verde închis — Eucalipt, Ferigă și Magnolie | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'aGvqD': 'Eucalipt auriu pe verde închis — Print botanic acuarelă elegant | Descărcare instant',
    'Vynqp': 'Ferigă aurie pe verde închis — Print botanic acuarelă elegant | Descărcare instant',
    'V3Wbz': 'Magnolie aurie pe verde închis — Print botanic acuarelă elegant | Descărcare instant',
    'TDV7r': 'Flori albastre premium — Hortensie, Delphinium și Iris | Set de 3 printuri botanice acuarelă | Descărcare instant',
    '4FbYm': 'Hortensie albastră — Buchet floral pe crem | Descărcare instant',
    'Tb3A2': 'Delphinium albastru — Buchet floral pe crem | Descărcare instant',
    'cuf0q': 'Iris albastru — Buchet floral pe crem | Descărcare instant',
    '3jnu6': 'Plante de savană — Acacia, Baobab și Aloe | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'es0aO': 'Acacia — Print botanic acuarelă de savană | Descărcare instant',
    '8N9pY': 'Baobab — Print botanic acuarelă de savană | Descărcare instant',
    'RimrF': 'Aloe — Print botanic acuarelă de savană | Descărcare instant',
    'RCtvU': 'Flori exotice premium — Strelitzia, Protea și Hibiscus | Set de 3 printuri botanice acuarelă | Descărcare instant',
    '3f9oe': 'Strelitzia — Print botanic acuarelă exotic | Descărcare instant',
    'K36CJ': 'Protea — Print botanic acuarelă exotic | Descărcare instant',
    'DkZS3': 'Hibiscus — Print botanic acuarelă tropical | Descărcare instant',
    'KX0iJ': 'Plante tropicale premium — Ficus, Alocasia și Calathea | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'T3gvH': 'Ficus — Print botanic acuarelă tropical | Descărcare instant',
    'oNAVD': 'Alocasia — Print botanic acuarelă tropical | Descărcare instant',
    'nBJk9': 'Calathea — Print botanic acuarelă tropical | Descărcare instant',
    'pOqDn': 'Ficus Benjamina premium — Ramuri în cascadă, Ramuri încrucișate și Vârf de ramură | Set de 3 printuri botanice acuarelă | Descărcare instant',
    '67QgE': 'Ramuri de Ficus Benjamina în cascadă — Print botanic acuarelă elegant | Descărcare instant',
    '46W5o': 'Ramuri de Ficus Benjamina încrucișate — Print botanic acuarelă elegant | Descărcare instant',
    'xrtCQ': 'Vârf de ramură de Ficus Benjamina — Print botanic acuarelă delicat | Descărcare instant',
    'QuyAI': 'Conifere premium — Pin, Molid și Cedru | Set de 3 printuri botanice acuarelă | Descărcare instant',
    'PfA8g': 'Pin — Print botanic acuarelă cu conifere | Descărcare instant',
    'V21Rk': 'Molid — Print botanic acuarelă cu conifere | Descărcare instant',
    '2hq0n': 'Cedru — Print botanic acuarelă cu conifere | Descărcare instant',
    'fPiqB': 'Buchet de bujori roz pal — Print botanic acuarelă romantic | Descărcare instant',
    'XGZmM': 'Buchet de narcise galbene — Print botanic acuarelă de primăvară | Descărcare instant',
}

CATEGORIES_RO = [
    ('all', 'Toate printurile'),
    ('sets', 'Seturi clasice'),
    ('singles', 'Printuri simple clasice'),
    ('tropical-sets', 'Seturi tropicale'),
    ('tropical-singles', 'Printuri simple tropicale'),
    ('vintage-sets', 'Seturi vintage'),
    ('vintage-singles', 'Printuri simple vintage'),
]

KIND_LABEL_RO = {'set3': 'Set de 3', 'set6': 'Set de 6', 'single': 'Print simplu'}

# UI strings per language. English strings are the exact texts the site
# already used, so the English pages stay the same apart from the language
# switch, hreflang tags and the articles "See more" toggle.
STR = {
'en': {
    'lang': 'en', 'og_locale': 'en_US',
    'sec_shop': 'shop', 'sec_about': 'about', 'sec_articles': 'articles',
    'site_title': 'WorldInColours — Botanical Prints, Instant Download',
    'site_meta': 'Botanical prints — instant download digital art for your walls. Premium watercolour flowers and houseplants at high resolution, from $2.99.',
    'announce1': 'Instant download &middot; Print at home &middot; From $2.99',
    'announce2': 'No shipping, no waiting',
    'nav_shop': 'Shop', 'nav_about': 'About', 'nav_payhip': 'Payhip store', 'nav_pinterest': 'Pinterest',
    'hero_h1': 'Botanical prints &mdash; <em>instant download</em> digital art for your walls.',
    'hero_p': '38 premium watercolour botanical artworks, remade at high resolution. Buy once, download instantly, print at home.',
    'hero_cta': 'Shop the collection',
    'hero_note': 'from $2.99 &middot; no shipping, no waiting',
    'shop_title': 'The collection',
    'showing_all': 'Showing all {n} prints',
    'showing_some': 'Showing {n} prints — {label}',
    'view_print': 'View print',
    'articles_h2': 'Articles',
    'articles_intro': 'Practical guides for printing, framing and living with botanical art — written for the prints in this shop.',
    'see_more': 'See more', 'see_less': 'See less',
    'about_h2': 'About the shop',
    'about_p': 'WorldInColours is a small shop of botanical prints — delicate watercolour flowers, houseplants and trees, painted on warm cream.',
    'feat1_h': 'Instant download',
    'feat1_p': 'Your files are ready right after checkout. No shipping, no waiting — buy once, keep them forever.',
    'feat2_h': 'Print at home',
    'feat2_p': 'Each print is a high-resolution JPG. Premium sets and singles are delivered at 5376 × 7168 px (up to A2 at 300 DPI), in 6 ready-to-print formats: 1:1 square, 2:3, 3:4, 4:5, 5:7 and A-size — so a set of 3 contains 18 files. Print it at home, at a local print shop, or on your favourite online service.',
    'feat3_h': 'Sets &amp; singles',
    'feat3_p': 'Premium sets of 3 are $6 and premium singles are $2.99. Mix and match to build your own gallery wall.',
    'about_note': 'Please note: this is a digital product — no physical item will be shipped. Colours may look slightly different on screen and in print. Checkout and delivery are handled securely by <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">Payhip</a>. Prices are shown in USD and exclude VAT; EU buyers pay the VAT of their country at checkout. Please note: these images are AI-generated digital artworks.',
    'footer_tag': 'Botanical prints — instant download digital art for your walls.',
    'footer_articles': 'Articles',
    'footer_terms': 'Terms &amp; Conditions',
    'footer_privacy': 'Privacy Policy',
    'copyright': '© 2026 WorldInColours. All prints are original designs — for personal use only.',
    'eyebrow_articles': 'Articles',
    'more_articles': 'More articles',
    'back_shop': '&larr; Back to the shop',
    'browse_shop': 'Browse the shop',
    'what_you_get': 'What you get',
    'wyg_files_set': '18 high-resolution JPG files — 3 prints × 6 formats',
    'wyg_files_single': '6 high-resolution JPG files — 1 print × 6 formats',
    'wyg_formats': '6 ready-to-print formats: 1:1 square, 2:3, 3:4, 4:5, 5:7 and A-size',
    'wyg_res': '5376 × 7168 px — prints beautifully up to A2 at 300 DPI',
    'wyg_instant': 'Instant download — no shipping, no waiting',
    'buy_payhip': 'Buy on Payhip',
    'ai_note': 'Please note: these images are AI-generated digital artworks.',
    'you_may_like': 'You may also like',
    'in_your_home': 'In your home',
    'lifestyle_alt': ' in a styled room',
},
'ro': {
    'lang': 'ro', 'og_locale': 'ro_RO',
    'sec_shop': 'magazin', 'sec_about': 'despre', 'sec_articles': 'articole',
    'site_title': 'WorldInColours — Printuri botanice, descărcare instant',
    'site_meta': 'Printuri botanice — artă digitală cu descărcare instant pentru pereții tăi. Flori acuarelă premium și plante de interior la rezoluție mare, de la $2.99.',
    'announce1': 'Descărcare instant &middot; Printează acasă &middot; De la $2.99',
    'announce2': 'Fără livrare, fără așteptare',
    'nav_shop': 'Magazin', 'nav_about': 'Despre', 'nav_payhip': 'Magazin Payhip', 'nav_pinterest': 'Pinterest',
    'hero_h1': 'Printuri botanice — artă digitală cu <em>descărcare instant</em> pentru pereții tăi.',
    'hero_p': '38 de opere botanice acuarelă premium, refăcute la rezoluție mare. Cumperi o dată, descarci instant, printezi acasă.',
    'hero_cta': 'Vezi colecția',
    'hero_note': 'de la $2.99 &middot; fără livrare, fără așteptare',
    'shop_title': 'Colecția',
    'showing_all': 'Se afișează toate cele {n} printuri',
    'showing_some': 'Se afișează {n} printuri — {label}',
    'view_print': 'Vezi printul',
    'articles_h2': 'Articole',
    'articles_intro': 'Ghiduri practice pentru printare, înrămare și viața cu arta botanică — scrise pentru printurile din acest magazin.',
    'see_more': 'Vezi mai mult', 'see_less': 'Vezi mai puțin',
    'about_h2': 'Despre magazin',
    'about_p': 'WorldInColours este un mic magazin de printuri botanice — flori delicate acuarelă, plante de interior și copaci, pictate pe crem cald.',
    'feat1_h': 'Descărcare instant',
    'feat1_p': 'Fișierele tale sunt gata imediat după plată. Fără livrare, fără așteptare — cumperi o dată și le păstrezi pentru totdeauna.',
    'feat2_h': 'Printează acasă',
    'feat2_p': 'Fiecare print este un JPG la rezoluție mare. Seturile și printurile simple premium sunt livrate la 5376 × 7168 px (până la A2 la 300 DPI), în 6 formate gata de printat: 1:1 pătrat, 2:3, 3:4, 4:5, 5:7 și format A — deci un set de 3 conține 18 fișiere. Printează acasă, la un centru de printare local sau prin serviciul tău online preferat.',
    'feat3_h': 'Seturi și printuri simple',
    'feat3_p': 'Seturile premium de 3 sunt $6, iar printurile simple premium sunt $2.99. Combină-le cum vrei ca să-ți construiești propriul perete galerie.',
    'about_note': 'Vă rugăm să rețineți: acesta este un produs digital — nu se livrează niciun obiect fizic. Culorile pot arăta puțin diferit pe ecran față de print. Plata și livrarea sunt gestionate în siguranță de <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">Payhip</a>. Prețurile sunt afișate în USD și nu includ TVA; cumpărătorii din UE plătesc TVA-ul țării lor la checkout. Vă rugăm să rețineți: aceste imagini sunt opere de artă digitale generate cu AI.',
    'footer_tag': 'Printuri botanice — artă digitală cu descărcare instant pentru pereții tăi.',
    'footer_articles': 'Articole',
    'footer_terms': 'Termeni și condiții',
    'footer_privacy': 'Politica de confidențialitate',
    'copyright': '© 2026 WorldInColours. Toate printurile sunt modele originale — doar pentru uz personal.',
    'eyebrow_articles': 'Articole',
    'more_articles': 'Mai multe articole',
    'back_shop': '&larr; Înapoi la magazin',
    'browse_shop': 'Vezi magazinul',
    'what_you_get': 'Ce primești',
    'wyg_files_set': '18 fișiere JPG la rezoluție mare — 3 printuri × 6 formate',
    'wyg_files_single': '6 fișiere JPG la rezoluție mare — 1 print × 6 formate',
    'wyg_formats': '6 formate gata de printat: 1:1 pătrat, 2:3, 3:4, 4:5, 5:7 și format A',
    'wyg_res': '5376 × 7168 px — se printează superb până la A2 la 300 DPI',
    'wyg_instant': 'Descărcare instant — fără livrare, fără așteptare',
    'buy_payhip': 'Cumpără pe Payhip',
    'ai_note': 'Vă rugăm să rețineți: aceste imagini sunt opere de artă digitale generate cu AI.',
    'you_may_like': 'Ți-ar mai putea plăcea',
    'in_your_home': 'În casa ta',
    'lifestyle_alt': ' într-o cameră amenajată',
},
}


def ro_product_display_name(title, kind):
    """Same logic as product_display_name, on the Romanian title."""
    left, _right = _dash_parts(title)
    if kind == 'set3':
        return _first_segment(title)
    return left


def ro_product_meta(title, kind):
    """Unique Romanian meta description per product, under 160 chars."""
    left, right = _dash_parts(title)
    if kind == 'set3':
        meta = ('Set de 3 printuri: %s — %s. Descărcare instant, '
                '6 formate, până la A2 la 300 DPI.' % (left, right))
    else:
        name = left
        meta = ('%s — print botanic acuarelă. Descărcare instant, 6 formate, '
                'până la A2 la 300 DPI.' % name)
    assert len(meta) <= 160, 'meta too long (%d): %s' % (len(meta), meta)
    return meta


def ro_product_intro(title, kind):
    """One factual intro line for the Romanian product page."""
    left, right = _dash_parts(title)
    if kind == 'set3':
        return ('Un set de 3 printuri acuarelă: %s (%s), cu descărcare instant. '
                'Printează acasă în oricare dintre cele șase formate, până la A2 la 300 DPI.'
                % (left, right))
    return ('Un print botanic acuarelă — %s — cu descărcare instant. '
            'Printează acasă în oricare dintre cele șase formate, până la A2 la 300 DPI.' % left)


def ro_product_seo_title(title):
    return _first_segment(title) + ' | WorldInColours'


def lang_switch_html(other_url, lang):
    """RO | EN switch for the header: the current language is plain text,
    the other one links to the same page in the other language."""
    if lang == 'en':
        ro = '<a href="%s" lang="ro">RO</a>' % other_url
        en = '<span class="lang-current" aria-current="true">EN</span>'
    else:
        ro = '<span class="lang-current" aria-current="true">RO</span>'
        en = '<a href="%s" lang="en">EN</a>' % other_url
    return ('<div class="lang-switch" role="navigation" aria-label="Language / Limbă">'
            '%s<span aria-hidden="true"> | </span>%s</div>' % (ro, en))


def hreflang_html(en_url, ro_url):
    """hreflang alternates for a page pair; x-default is the English page."""
    return ('<link rel="alternate" hreflang="en" href="%s">\n'
            '<link rel="alternate" hreflang="ro" href="%s">\n'
            '<link rel="alternate" hreflang="x-default" href="%s">'
            % (en_url, ro_url, en_url))



def price_str(p):
    return '$%.2f' % p


def web_image(src_rel, code):
    """Copy + web-optimise an image into images/<code>.jpg. Returns filename."""
    src = os.path.join(BASE, src_rel)
    if not os.path.exists(src):
        return None
    dst = os.path.join(IMG, code + '.jpg')
    im = Image.open(src).convert('RGB')
    w, h = im.size
    max_w = 1200 if w > h else 760
    if w > max_w:
        im = im.resize((max_w, int(h * max_w / w)), Image.LANCZOS)
    im.save(dst, 'JPEG', quality=82, optimize=True)
    return code + '.jpg'


def web_image_named(src_rel, name):
    """Copy + web-optimise an image into images/<name>.jpg. Returns filename."""
    src = os.path.join(BASE, src_rel)
    if not os.path.exists(src):
        return None
    dst = os.path.join(IMG, name + '.jpg')
    im = Image.open(src).convert('RGB')
    w, h = im.size
    max_w = 1200 if w > h else 760
    if w > max_w:
        im = im.resize((max_w, int(h * max_w / w)), Image.LANCZOS)
    im.save(dst, 'JPEG', quality=82, optimize=True)
    return name + '.jpg'


# ---- Articles (minimal markdown -> HTML for the article drafts) ----
_URL_RE = re.compile(r'(?<![\"\'=])https?://[^\s<>"\']+')
_MD_LINK_RE = re.compile(r'\[([^\]]+)\]\((https?://[^)\s]+)\)')
_BOLD_RE = re.compile(r'\*\*([^*]+)\*\*')
_ITALIC_RE = re.compile(r'\*([^*]+)\*')
# Article image lines (site-only — strip them when pasting an article to
# Medium/Substack): [![alt](../images/x.jpg)](https://payhip.com/b/x)
# renders a clickable figure; ![alt](../images/x.jpg) renders it unlinked.
_LINKED_IMG_RE = re.compile(r'^\[!\[([^\]]*)\]\(([^)\s]+)\)\]\((https?://[^)\s]+)\)$')
_IMG_RE = re.compile(r'^!\[([^\]]*)\]\(([^)\s]+)\)$')
# Caption line under an article image (Romanian drafts): a lone italic link
# *[label](https://...)* — renders as a centred caption linking to the
# flower's product page on worldincolours.com (no visible URL in the text).
_CAPTION_RE = re.compile(r'^\*\[([^\]]+)\]\((https?://[^)\s]+)\)\*$')


def _inline_md(text):
    """Escape HTML, then apply bold / italic / links / bare-URL autolink."""
    text = _html.escape(text)
    text = _MD_LINK_RE.sub(
        lambda m: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (m.group(2), m.group(1)), text)
    text = _BOLD_RE.sub(r'<strong>\1</strong>', text)
    text = _ITALIC_RE.sub(r'<em>\1</em>', text)

    def _auto(m):
        url = m.group(1)
        label = url.split('://', 1)[1]
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

    return _URL_RE.sub(_auto, text)


def _list_item_html(item):
    """A list item that is just 'Label: https://...' becomes a linked label."""
    item = item.strip()
    m = re.match(r'^(.+?):\s*(https?://\S+)\s*$', item)
    if m:
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (m.group(2), _html.escape(m.group(1)))
    return _inline_md(item)


def md_body_to_html(body_md):
    """Convert the article body (h2, paragraphs, lists) to HTML."""
    out = []
    lines = body_md.splitlines()
    i = 0
    para = []

    def flush_para():
        nonlocal para
        if para:
            text = ' '.join(x.strip() for x in para)
            cls = ' class="article-note"' if (text.startswith('*Please note:') or text.startswith('*Vă rugăm să rețineți:')) else ''
            out.append('<p%s>%s</p>' % (cls, _inline_md(text)))
            para = []

    while i < len(lines):
        s = lines[i].strip()
        if not s:
            flush_para()
            i += 1
            continue
        if s.startswith('## '):
            flush_para()
            out.append('<h2>%s</h2>' % _inline_md(s[3:].strip()))
            i += 1
            continue
        if s.startswith('- ') or re.match(r'^\d+\.\s', s):
            flush_para()
            ordered = bool(re.match(r'^\d+\.\s', s))
            tag = 'ol' if ordered else 'ul'
            items = []
            check = False
            while i < len(lines):
                ls = lines[i].strip()
                if ordered:
                    m = re.match(r'^\d+\.\s+(.*)$', ls)
                    if not m:
                        break
                    items.append(_list_item_html(m.group(1)))
                else:
                    if not ls.startswith('- '):
                        break
                    content = ls[2:].strip()
                    if content.startswith('[ ] '):
                        check = True
                        items.append('☐ ' + _list_item_html(content[4:].strip()))
                    else:
                        items.append(_list_item_html(content))
                i += 1
            cls = ' class="checklist"' if check else ''
            out.append('<%s%s>%s</%s>' % (tag, cls, ''.join('<li>%s</li>' % x for x in items), tag))
            continue
        m = _LINKED_IMG_RE.match(s)
        if m:
            flush_para()
            out.append('<figure class="article-figure"><a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy"></a></figure>' % (_html.escape(m.group(3)), _html.escape(m.group(2)), _html.escape(m.group(1))))
            i += 1
            continue
        m = _IMG_RE.match(s)
        if m:
            flush_para()
            out.append('<figure class="article-figure"><img src="%s" alt="%s" loading="lazy"></figure>' % (_html.escape(m.group(2)), _html.escape(m.group(1))))
            i += 1
            continue
        m = _CAPTION_RE.match(s)
        if m:
            flush_para()
            out.append('<p class="article-figure-caption"><em><a href="%s" target="_blank" rel="noopener">%s</a></em></p>' % (_html.escape(m.group(2)), _html.escape(m.group(1))))
            i += 1
            continue
        para.append(s)
        i += 1
    flush_para()
    return '\n'.join(out)


def parse_article(md_text):
    """Split a draft into title, SEO title, meta description, body HTML, CTA."""
    title = re.search(r'^# (.+?)\s*$', md_text, re.M).group(1)
    seo = re.search(r'^\*\*SEO title:\*\*\s*(.+?)\s*$', md_text, re.M).group(1)
    meta = re.search(r'^\*\*Meta description:\*\*\s*(.+?)\s*$', md_text, re.M).group(1)
    parts = md_text.split('\n---\n')
    body_html = md_body_to_html(parts[1].strip())
    cta_text = ''
    cta_links = []
    if len(parts) > 2:
        for line in parts[2].splitlines():
            s = line.strip()
            if s.startswith('**Call to action:**'):
                cta_text = s[len('**Call to action:**'):].strip()
            elif s.startswith('**Payhip links used'):
                break
            elif s.startswith('- '):
                m = re.match(r'^-\s*(.+?):\s*(https?://\S+)\s*$', s)
                if m:
                    cta_links.append((m.group(1), m.group(2)))
    return {'title': title, 'seo_title': seo, 'meta': meta,
            'body_html': body_html, 'cta_text': cta_text, 'cta_links': cta_links}


def load_articles(lang='en'):
    """Load the article drafts for one language; each item also carries the
    twin slug in the other language for the language switch."""
    src = ARTICLES if lang == 'en' else ARTICLES_RO
    twin = ARTICLES_RO if lang == 'en' else ARTICLES
    items = []
    for i, (slug, md_file, date) in enumerate(src):
        with open(os.path.join(ARTICLES_SRC, md_file), encoding='utf-8') as f:
            a = parse_article(f.read())
        a['slug'] = slug
        a['twin_slug'] = twin[i][0]
        a['date'] = date
        items.append(a)
    return items


def article_page_html(a, all_articles, lang='en'):
    s = STR[lang]
    seo_title = a['seo_title']
    if 'WorldInColours' not in seo_title:
        seo_title += ' | WorldInColours'
    if lang == 'en':
        url = en_url = 'https://worldincolours.com/articles/%s.html' % a['slug']
        ro_url = 'https://worldincolours.com/ro/articole/%s.html' % a['twin_slug']
        other_url = ro_url
        rel = '../'
    else:
        url = ro_url = 'https://worldincolours.com/ro/articole/%s.html' % a['slug']
        en_url = 'https://worldincolours.com/articles/%s.html' % a['twin_slug']
        other_url = en_url
        rel = '../../'
    home = '../'
    terms_url = home + ('terms.html' if lang == 'en' else 'termeni.html')
    privacy_url = home + ('privacy.html' if lang == 'en' else 'confidentialitate.html')
    json_ld = ('<script type="application/ld+json">\n'
               + json.dumps({"@context": "https://schema.org",
                             "@type": "Article",
                             "headline": a['title'],
                             "description": a['meta'],
                             "author": {"@type": "Organization", "name": "WorldInColours",
                                        "url": "https://worldincolours.com/"},
                             "publisher": {"@type": "Organization", "name": "WorldInColours",
                                           "url": "https://worldincolours.com/"},
                             "datePublished": a['date'],
                             "inLanguage": lang,
                             "mainEntityOfPage": url},
                            ensure_ascii=False, indent=2)
               + '\n</script>')
    shop = [u for _lbl, u in a['cta_links'] if '/b/' not in u]
    products = [(lbl, u) for lbl, u in a['cta_links'] if '/b/' in u]
    cta = ['<aside class="article-cta">']
    if a['cta_text']:
        cta.append('  <p>%s</p>' % _inline_md(a['cta_text']))
    if shop:
        cta.append('  <p><a class="btn" href="%s" target="_blank" rel="noopener">%s</a></p>' % (shop[0], s['browse_shop']))
    if products:
        links = ' &middot; '.join(
            '<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, _html.escape(lbl))
            for lbl, u in products)
        cta.append('  <p class="article-cta-products">%s</p>' % links)
    cta.append('</aside>')
    others = [x for x in all_articles if x['slug'] != a['slug']]
    more = ('<nav class="more-articles"><h2>%s</h2><ul>' % s['more_articles']
            + ''.join('<li><a href="%s.html">%s</a></li>' % (x['slug'], _html.escape(x['title']))
                      for x in others)
            + '</ul></nav>')
    page = '''<!DOCTYPE html>
<html lang="{LANG}">
<head>
{GA_HEAD}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SEO_TITLE}</title>
<meta name="description" content="{META}">
<meta name="color-scheme" content="light">
<link rel="icon" href="{REL}images/logo.jpg">
<link rel="preload" href="{REL}fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{REL}fonts/cormorant-garamond-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{REL}fonts/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{REL}style.css?v={CSS_VER}">
<link rel="canonical" href="{URL}">
{HREFLANG}
<meta property="og:type" content="article">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{SEO_TITLE}">
<meta property="og:description" content="{META}">
<meta property="og:locale" content="{OG_LOCALE}">
<meta property="og:image" content="https://worldincolours.com/images/banner.jpg">
{JSONLD}
</head>
<body>
<div class="announce">
  <p class="a-line1">{A1}</p>
  <p class="a-line2">{A2}</p>
  {LANG_SWITCH}
</div>
<header class="site-header">
  <a class="brand" href="{HOME}">
    <img src="{REL}images/logo.jpg" alt="WorldInColours logo" width="44" height="44">
    <span>WorldInColours</span>
  </a>
  <nav>
    <a href="{HOME}#{SEC_SHOP}" class="nav-italic">{NAV_SHOP}</a>
    <a href="{HOME}#{SEC_ABOUT}">{NAV_ABOUT}</a>
    <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">{NAV_PAYHIP}</a>
    <a href="https://www.pinterest.com/worldincoloursro/" target="_blank" rel="noopener" class="nav-italic">{NAV_PINTEREST}</a>
  </nav>
</header>

<main class="article">
  <p class="eyebrow">{EYEBROW}</p>
  <h1>{TITLE}</h1>
{BODY}
{CTA}
{MORE}
  <p class="article-back"><a href="{HOME}">{BACK}</a></p>
</main>

<footer class="site-footer">
  <img src="{REL}images/logo.jpg" alt="WorldInColours logo" width="56" height="56">
  <p class="footer-brand">WorldInColours</p>
  <p class="footer-tag">{FOOTER_TAG}</p>
  <p class="footer-links">
    <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">{NAV_PAYHIP}</a> ·
    <a href="https://www.pinterest.com/worldincoloursro/" target="_blank" rel="noopener">Pinterest</a> ·
    <a href="{HOME}#{SEC_ARTICLES}">{FOOTER_ARTICLES}</a> ·
    <a href="{TERMS_URL}">{FOOTER_TERMS}</a> ·
    <a href="{PRIVACY_URL}">{FOOTER_PRIVACY}</a>
  </p>
  <div class="footer-wave" aria-hidden="true"></div>
  <p class="copyright">{COPYRIGHT}</p>
</footer>
{COOKIE_BANNER}
</body>
</html>
'''
    return (page.replace('{LANG}', lang)
                .replace('{GA_HEAD}', ga_head_html())
                .replace('{COOKIE_BANNER}', cookie_banner_html(lang))
                .replace('{REL}', rel)
                .replace('{CSS_VER}', CSS_VER)
                .replace('{SEO_TITLE}', _html.escape(seo_title, quote=True))
                .replace('{META}', _html.escape(a['meta'], quote=True))
                .replace('{URL}', url)
                .replace('{HREFLANG}', hreflang_html(en_url, ro_url))
                .replace('{OG_LOCALE}', s['og_locale'])
                .replace('{JSONLD}', json_ld)
                .replace('{A1}', s['announce1'])
                .replace('{A2}', s['announce2'])
                .replace('{HOME}', home)
                .replace('{SEC_SHOP}', s['sec_shop'])
                .replace('{SEC_ABOUT}', s['sec_about'])
                .replace('{SEC_ARTICLES}', s['sec_articles'])
                .replace('{NAV_SHOP}', s['nav_shop'])
                .replace('{NAV_ABOUT}', s['nav_about'])
                .replace('{NAV_PAYHIP}', s['nav_payhip'])
                .replace('{NAV_PINTEREST}', s['nav_pinterest'])
                .replace('{LANG_SWITCH}', lang_switch_html(other_url, lang))
                .replace('{EYEBROW}', s['eyebrow_articles'])
                .replace('{TITLE}', _html.escape(a['title']))
                .replace('{BODY}', a['body_html'])
                .replace('{CTA}', '\n'.join(cta))
                .replace('{MORE}', more)
                .replace('{BACK}', s['back_shop'])
                .replace('{FOOTER_TAG}', s['footer_tag'])
                .replace('{FOOTER_ARTICLES}', s['footer_articles'])
                .replace('{FOOTER_TERMS}', s['footer_terms'])
                .replace('{FOOTER_PRIVACY}', s['footer_privacy'])
                .replace('{TERMS_URL}', terms_url)
                .replace('{PRIVACY_URL}', privacy_url)
                .replace('{COPYRIGHT}', s['copyright']))


def build_article_pages(articles_en, articles_ro):
    for lang, articles, sub in (('en', articles_en, 'articles'),
                                ('ro', articles_ro, os.path.join('ro', 'articole'))):
        out_dir = os.path.join(OUT, sub)
        os.makedirs(out_dir, exist_ok=True)
        for a in articles:
            fn = os.path.join(out_dir, a['slug'] + '.html')
            with open(fn, 'w', encoding='utf-8') as f:
                f.write(article_page_html(a, articles, lang))
            print('article:', lang, a['slug'] + '.html')


# ---- Product pages ----
def product_page_html(code, title, price, kind, related, img_w, img_h, details=(), lang='en'):
    s = STR[lang]
    slug = product_slug(code)
    if lang == 'en':
        display = product_display_name(title, kind)
        meta = product_meta(title, kind)
        intro = product_intro(title, kind)
        seo_title = product_seo_title(title)
        url = en_url = 'https://worldincolours.com/products/%s.html' % slug
        ro_url = 'https://worldincolours.com/ro/produse/%s.html' % slug
        other_url = ro_url
        rel = '../'
    else:
        display = ro_product_display_name(title, kind)
        meta = ro_product_meta(title, kind)
        intro = ro_product_intro(title, kind)
        seo_title = ro_product_seo_title(title)
        url = ro_url = 'https://worldincolours.com/ro/produse/%s.html' % slug
        en_url = 'https://worldincolours.com/products/%s.html' % slug
        other_url = en_url
        rel = '../../'
    home = '../'
    terms_url = home + ('terms.html' if lang == 'en' else 'termeni.html')
    privacy_url = home + ('privacy.html' if lang == 'en' else 'confidentialitate.html')
    kind_label = KIND_LABEL[kind] if lang == 'en' else KIND_LABEL_RO[kind]
    payhip = 'https://payhip.com/b/%s' % code
    img_url = 'https://worldincolours.com/images/%s.jpg' % code
    json_ld = ('<script type="application/ld+json">\n'
               + json.dumps({"@context": "https://schema.org",
                             "@type": "Product",
                             "name": display,
                             "image": img_url,
                             "description": meta,
                             "url": payhip,
                             "mainEntityOfPage": url,
                             "inLanguage": lang,
                             "offers": {"@type": "Offer",
                                        "priceCurrency": "USD",
                                        "price": "%.2f" % price,
                                        "availability": "https://schema.org/InStock"}},
                            ensure_ascii=False, indent=2)
               + '\n</script>')
    if kind == 'set3':
        files_line = s['wyg_files_set']
    else:
        files_line = s['wyg_files_single']
    wyg_items = [files_line,
                 s['wyg_formats'],
                 s['wyg_res'],
                 s['wyg_instant']]
    wyg = ('<h2>%s</h2>\n<ul>\n' % s['what_you_get']
           + ''.join('  <li>%s</li>\n' % _html.escape(x) for x in wyg_items)
           + '</ul>')
    rel_cards = []
    for r_code, r_title, r_price, _r_cat, r_kind, _r_img, _r_fb in related:
        r_slug = product_slug(r_code)
        r_title = r_title if lang == 'en' else RO_TITLES[r_code]
        if lang == 'en':
            r_name = _html.escape(product_display_name(r_title, r_kind))
            r_kind_label = KIND_LABEL[r_kind]
        else:
            r_name = _html.escape(ro_product_display_name(r_title, r_kind))
            r_kind_label = KIND_LABEL_RO[r_kind]
        r_iw, r_ih = Image.open(os.path.join(IMG, r_code + '.jpg')).size
        rel_cards.append(
            '      <article class="card">\n'
            '        <a class="card-link" href="{slug}.html"><img src="{rel}images/{code}.jpg" alt="{name}" loading="lazy" width="{iw}" height="{ih}"></a>\n'
            '        <div class="card-body">\n'
            '          <h3><a href="{slug}.html">{name}</a></h3>\n'
            '          <div class="card-meta"><span class="price">{price}</span><span class="kind">{kind_label}</span></div>\n'
            '        </div>\n'
            '      </article>'.format(slug=r_slug, code=r_code, name=r_name, iw=r_iw, ih=r_ih,
                                      rel=rel, price=price_str(r_price), kind_label=r_kind_label))
    related_html = ('<nav class="more-articles"><h2>' + s['you_may_like'] + '</h2>\n'
                    '<div class="grid related-grid">\n' + '\n'.join(rel_cards) + '\n</div></nav>')
    detail_figs = []
    for d_fn, d_cap, d_w, d_h in details:
        detail_figs.append(
            '    <figure class="detail-figure"><img src="{rel}images/{fn}" alt="{cap}" loading="lazy" width="{w}" height="{h}">'
            '<figcaption>{cap}</figcaption></figure>'.format(
                rel=rel, fn=d_fn, cap=_html.escape(d_cap), w=d_w, h=d_h))
    if detail_figs:
        grid_cls = 'detail-grid single' if len(detail_figs) == 1 else 'detail-grid'
        detail_html = ('<section class="product-detail"><h2>Detail</h2>\n'
                       '<div class="{cls}">\n'.format(cls=grid_cls)
                       + '\n'.join(detail_figs) + '\n</div></section>')
    else:
        detail_html = ''
    # Swipeable photo gallery (29 Dec 2026, her ask 20:46 EET "Si fa la fel
    # si pe pagina de produs cu swipe"): singles get a 2-slide carousel —
    # cover mockup + lifestyle v2 photo. The old separate "In your home"
    # section is gone — its image moved into the gallery as slide 2 (it
    # still links to the Payhip page, like before). Sets keep the single
    # cover figure, unchanged.
    photo = 'Photo' if lang == 'en' else 'Fotografia'
    if kind == 'single':
        lf = 'lifestyle-%s-v2.jpg' % slug
        lw, lh = Image.open(os.path.join(IMG, lf)).size
        gallery_html = (
            '<div class="product-gallery">\n'
            '  <div class="carousel" data-slide="0">\n'
            '    <div class="carousel-track">\n'
            '      <figure class="product-cover"><img src="{rel}images/{code}.jpg" alt="{display}" width="{iw}" height="{ih}"></figure>\n'
            '      <figure class="product-cover"><a href="{payhip}" target="_blank" rel="noopener">'
            '<img src="{rel}images/{fn}" alt="{alt}" loading="lazy" width="{w}" height="{h}"></a></figure>\n'
            '    </div>\n'
            '  </div>\n'
            '  <div class="carousel-dots"><button type="button" class="dot is-active" data-slide="0" aria-label="{photo} 1"></button>'
            '<button type="button" class="dot" data-slide="1" aria-label="{photo} 2"></button></div>\n'
            '</div>').format(
                rel=rel, code=code, display=_html.escape(display), iw=img_w, ih=img_h,
                payhip=payhip, fn=lf, alt=_html.escape(display + s['lifestyle_alt']),
                w=lw, h=lh, photo=photo)
    else:
        gallery_html = (
            '<figure class="product-cover"><img src="{rel}images/{code}.jpg" alt="{display}" width="{iw}" height="{ih}"></figure>'
            ).format(rel=rel, code=code, display=_html.escape(display), iw=img_w, ih=img_h)
    page = '''<!DOCTYPE html>
<html lang="{LANG}">
<head>
{GA_HEAD}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SEO_TITLE}</title>
<meta name="description" content="{META}">
<meta name="color-scheme" content="light">
<link rel="icon" href="{REL}images/logo.jpg">
<link rel="preload" href="{REL}fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{REL}fonts/cormorant-garamond-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{REL}fonts/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{REL}style.css?v={CSS_VER}">
<link rel="canonical" href="{URL}">
{HREFLANG}
<meta property="og:type" content="product">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{SEO_TITLE}">
<meta property="og:description" content="{META}">
<meta property="og:locale" content="{OG_LOCALE}">
<meta property="og:image" content="{IMG_URL}">
{JSONLD}
</head>
<body>
<div class="announce">
  <p class="a-line1">{A1}</p>
  <p class="a-line2">{A2}</p>
  {LANG_SWITCH}
</div>
<header class="site-header">
  <a class="brand" href="{HOME}">
    <img src="{REL}images/logo.jpg" alt="WorldInColours logo" width="44" height="44">
    <span>WorldInColours</span>
  </a>
  <nav>
    <a href="{HOME}#{SEC_SHOP}" class="nav-italic">{NAV_SHOP}</a>
    <a href="{HOME}#{SEC_ABOUT}">{NAV_ABOUT}</a>
    <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">{NAV_PAYHIP}</a>
    <a href="https://www.pinterest.com/worldincoloursro/" target="_blank" rel="noopener" class="nav-italic">{NAV_PINTEREST}</a>
  </nav>
</header>

<main class="article product">
  <p class="eyebrow">{KIND_LABEL}</p>
  <h1>{DISPLAY}</h1>
  {GALLERY}
  <p class="product-price"><span class="price">{PRICE}</span><span class="kind">{KIND_LABEL}</span></p>
  <p class="product-buy"><a class="buy" href="{PAYHIP}" target="_blank" rel="noopener">{BUY_PAYHIP}</a></p>
  <p>{INTRO}</p>
{WYG}
{DETAIL}
  <p class="article-note"><em>{AI_NOTE}</em></p>
{RELATED}
  <p class="article-back"><a href="{HOME}">{BACK}</a></p>
</main>

<footer class="site-footer">
  <img src="{REL}images/logo.jpg" alt="WorldInColours logo" width="56" height="56">
  <p class="footer-brand">WorldInColours</p>
  <p class="footer-tag">{FOOTER_TAG}</p>
  <p class="footer-links">
    <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">{NAV_PAYHIP}</a> ·
    <a href="https://www.pinterest.com/worldincoloursro/" target="_blank" rel="noopener">Pinterest</a> ·
    <a href="{HOME}#{SEC_ARTICLES}">{FOOTER_ARTICLES}</a> ·
    <a href="{TERMS_URL}">{FOOTER_TERMS}</a> ·
    <a href="{PRIVACY_URL}">{FOOTER_PRIVACY}</a>
  </p>
  <div class="footer-wave" aria-hidden="true"></div>
  <p class="copyright">{COPYRIGHT}</p>
</footer>
<script src="{REL}script.js?v={CSS_VER}"></script>
{COOKIE_BANNER}
</body>
</html>
'''
    return (page.replace('{LANG}', lang)
                .replace('{GA_HEAD}', ga_head_html())
                .replace('{COOKIE_BANNER}', cookie_banner_html(lang))
                .replace('{REL}', rel)
                .replace('{CSS_VER}', CSS_VER)
                .replace('{SEO_TITLE}', _html.escape(seo_title, quote=True))
                .replace('{META}', _html.escape(meta, quote=True))
                .replace('{URL}', url)
                .replace('{HREFLANG}', hreflang_html(en_url, ro_url))
                .replace('{OG_LOCALE}', s['og_locale'])
                .replace('{IMG_URL}', img_url)
                .replace('{JSONLD}', json_ld)
                .replace('{A1}', s['announce1'])
                .replace('{A2}', s['announce2'])
                .replace('{HOME}', home)
                .replace('{SEC_SHOP}', s['sec_shop'])
                .replace('{SEC_ABOUT}', s['sec_about'])
                .replace('{SEC_ARTICLES}', s['sec_articles'])
                .replace('{NAV_SHOP}', s['nav_shop'])
                .replace('{NAV_ABOUT}', s['nav_about'])
                .replace('{NAV_PAYHIP}', s['nav_payhip'])
                .replace('{NAV_PINTEREST}', s['nav_pinterest'])
                .replace('{LANG_SWITCH}', lang_switch_html(other_url, lang))
                .replace('{KIND_LABEL}', kind_label)
                .replace('{DISPLAY}', _html.escape(display))
                .replace('{PRICE}', price_str(price))
                .replace('{PAYHIP}', payhip)
                .replace('{BUY_PAYHIP}', s['buy_payhip'])
                .replace('{INTRO}', _html.escape(intro))
                .replace('{WYG}', wyg)
                # {GALLERY} is the cover figure for sets, and the 2-slide
                # carousel for singles (cover + lifestyle v2).
                .replace('{GALLERY}', gallery_html)
                .replace('{DETAIL}', detail_html)
                .replace('{AI_NOTE}', s['ai_note'])
                .replace('{RELATED}', related_html)
                .replace('{BACK}', s['back_shop'])
                .replace('{FOOTER_TAG}', s['footer_tag'])
                .replace('{FOOTER_ARTICLES}', s['footer_articles'])
                .replace('{FOOTER_TERMS}', s['footer_terms'])
                .replace('{FOOTER_PRIVACY}', s['footer_privacy'])
                .replace('{TERMS_URL}', terms_url)
                .replace('{PRIVACY_URL}', privacy_url)
                .replace('{COPYRIGHT}', s['copyright']))


# Explicit "You may also like" products for lone products that do not belong
# to a full group of 4 (set + 3 singles). The bouquet is a peony print, so
# it links to the Magnolia–Peony–Orchid set's singles; the daffodil bouquet
# links to Magnolia, Peony and Yellow Tulip (spring flowers). These lists
# REPLACE the group-derived related row entirely (see build_product_pages)
# — otherwise the two lone singles would show each other plus 3 extras.
# Future lone products (e.g. Nativity / Christmas Village when they come
# back) get an entry here.
RELATED_EXTRA = {
    'fPiqB': ['5MWd8', 'm6hsU', 'DrRm3'],
    'XGZmM': ['5MWd8', 'm6hsU', 'k9qxV'],
}


def build_product_pages():
    """One page per product, in both languages; products are in groups of 4
    (set + 3 singles), so 'You may also like' is the other 3 of the group."""
    for lang, sub in (('en', 'products'), ('ro', os.path.join('ro', 'produse'))):
        out_dir = os.path.join(OUT, sub)
        os.makedirs(out_dir, exist_ok=True)
        for i, (code, title, price, cat, kind, img_rel, fb) in enumerate(PRODUCTS):
            if code in RELATED_EXTRA:
                # Lone product: the explicit list IS the related row (3 cards),
                # not the group slice (which would add the other lone single).
                related = [next(p for p in PRODUCTS if p[0] == extra)
                           for extra in RELATED_EXTRA[code]]
            else:
                group = PRODUCTS[(i // 4) * 4:(i // 4) * 4 + 4]
                related = [p for p in group if p[0] != code]
            details = []
            d_list = DETAILS.get(code, [])
            for j, (d_src, d_cap) in enumerate(d_list):
                d_name = '%s-detail' % code if len(d_list) == 1 else '%s-detail-%d' % (code, j + 1)
                d_fn = web_image_named(d_src, d_name)
                if d_fn:
                    d_w, d_h = Image.open(os.path.join(IMG, d_fn)).size
                    details.append((d_fn, d_cap, d_w, d_h))
            iw, ih = Image.open(os.path.join(IMG, code + '.jpg')).size
            fn = os.path.join(out_dir, product_slug(code) + '.html')
            ro_title = RO_TITLES[code]
            with open(fn, 'w', encoding='utf-8') as f:
                f.write(product_page_html(code, title if lang == 'en' else ro_title,
                                          price, kind, related, iw, ih, details, lang))
            print('product:', lang, product_slug(code) + '.html')


def build_sitemap(articles_en, articles_ro):
    """Regenerate sitemap.xml: homepage + 50 product pages + articles +
    terms + privacy, in both languages (122 URLs)."""
    today = '2026-12-29'
    urls = [('https://worldincolours.com/', today, 'weekly', '1.0')]
    for code, _t, _p, _c, _k, _i, _f in PRODUCTS:
        urls.append(('https://worldincolours.com/products/%s.html' % product_slug(code),
                     today, 'weekly', '0.8'))
    for a in articles_en:
        urls.append(('https://worldincolours.com/articles/%s.html' % a['slug'],
                     a['date'], 'monthly', '0.6'))
    urls.append(('https://worldincolours.com/terms.html', '2026-12-28', 'monthly', '0.3'))
    urls.append(('https://worldincolours.com/privacy.html', '2026-12-28', 'monthly', '0.3'))
    urls.append(('https://worldincolours.com/ro/', today, 'weekly', '1.0'))
    for code, _t, _p, _c, _k, _i, _f in PRODUCTS:
        urls.append(('https://worldincolours.com/ro/produse/%s.html' % product_slug(code),
                     today, 'weekly', '0.8'))
    for a in articles_ro:
        urls.append(('https://worldincolours.com/ro/articole/%s.html' % a['slug'],
                     a['date'], 'monthly', '0.6'))
    urls.append(('https://worldincolours.com/ro/termeni.html', today, 'monthly', '0.3'))
    urls.append(('https://worldincolours.com/ro/confidentialitate.html', today, 'monthly', '0.3'))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, prio in urls:
        lines.append('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n'
                     '    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n  </url>'
                     % (loc, lastmod, freq, prio))
    lines.append('</urlset>')
    with open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('sitemap.xml written:', len(urls), 'urls')


def build_homepage(lang, articles):
    """Generate the homepage (index.html) for one language, with the
    articles section showing the 2 most recent articles first and a
    'See more' button that expands in place to reveal the other 6."""
    s = STR[lang]
    rel = '' if lang == 'en' else '../'
    prod_sub = 'products' if lang == 'en' else 'produse'
    art_sub = 'articles' if lang == 'en' else 'articole'
    if lang == 'en':
        url = 'https://worldincolours.com/'
        other_url = 'ro/'
    else:
        url = 'https://worldincolours.com/ro/'
        other_url = '../'
    hero_alt = ('World in Colours — botanical watercolour banner'
                if lang == 'en' else 'World in Colours — banner cu acuarelă botanică')

    def _card_html(p):
        code, title, price, cat, kind, img_rel, fb = p
        title = title if lang == 'en' else RO_TITLES[code]
        esc = title.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
        iw, ih = Image.open(os.path.join(IMG, code + '.jpg')).size
        kind_label = KIND_LABEL[kind] if lang == 'en' else KIND_LABEL_RO[kind]
        photo = 'Photo' if lang == 'en' else 'Fotografia'
        if kind == 'single':
            # Swipeable card (29 Dec 2026, her ask "Da, fă cardurile
            # swipeable pe homepage"): 2 slides — cover mockup + lifestyle
            # v2 photo. The 2nd image is lazy so the 38 extra ~500 KB
            # photos don't weigh down the initial page load. Sets keep
            # the single-image card (their lifestyle photo already sits
            # beside them as the 4th card in the group).
            slug = product_slug(code)
            lf = 'lifestyle-%s-v2.jpg' % slug
            lw, lh = Image.open(os.path.join(IMG, lf)).size
            media = (
                '        <div class="card-media">\n'
                '          <div class="carousel" data-slide="0">\n'
                '            <div class="carousel-track">\n'
                '              <a class="card-link" href="{prod}/{slug}.html"><img src="{rel}images/{code}.jpg" alt="{esc}" loading="lazy" width="{iw}" height="{ih}"></a>\n'
                '              <a class="card-link" href="{prod}/{slug}.html"><img src="{rel}images/{fn}" alt="{esc}{life_alt}" loading="lazy" width="{lw}" height="{lh}"></a>\n'
                '            </div>\n'
                '          </div>\n'
                '          <div class="carousel-dots"><button type="button" class="dot is-active" data-slide="0" aria-label="{photo} 1"></button><button type="button" class="dot" data-slide="1" aria-label="{photo} 2"></button></div>\n'
                '        </div>\n').format(
                    prod=prod_sub, slug=slug, rel=rel, code=code, esc=esc,
                    iw=iw, ih=ih, fn=lf, life_alt=s['lifestyle_alt'],
                    lw=lw, lh=lh, photo=photo)
        else:
            media = (
                '        <a class="card-link" href="{prod}/{slug}.html"><img src="{rel}images/{code}.jpg" alt="{esc}" loading="lazy" width="{iw}" height="{ih}"></a>\n'
                ).format(prod=prod_sub, slug=product_slug(code), rel=rel,
                         code=code, esc=esc, iw=iw, ih=ih)
        return (
            '      <article class="card" data-cat="{cat}">\n'
            + media +
            '        <div class="card-body">\n'
            '          <h3><a href="{prod}/{slug}.html">{esc}</a></h3>\n'
            '          <div class="card-meta"><span class="price">{price}</span><span class="kind">{kind_label}</span></div>\n'
            '          <a class="buy" href="{prod}/{slug}.html">{view}</a>\n'
            '        </div>\n'
            '      </article>').format(cat=cat, esc=esc,
                                      prod=prod_sub,
                                      slug=product_slug(code),
                                      price=price_str(price),
                                      kind_label=kind_label,
                                      view=s['view_print'])

    def _lifestyle_card_html(p, img_file):
        """A card showing the set's (or bouquet's) lifestyle photo, with the
        same title / price / kind label / data-cat / product-page link as
        the product's own card — it is a second view of the same product,
        not a new product."""
        code, title, price, cat, kind, img_rel, fb = p
        title = title if lang == 'en' else RO_TITLES[code]
        esc = title.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
        iw, ih = Image.open(os.path.join(IMG, img_file)).size
        kind_label = KIND_LABEL[kind] if lang == 'en' else KIND_LABEL_RO[kind]
        return (
            '      <article class="card" data-cat="{cat}">\n'
            '        <a class="card-link" href="{prod}/{slug}.html"><img src="{rel}images/{img}" alt="{esc}" loading="lazy" width="{iw}" height="{ih}"></a>\n'
            '        <div class="card-body">\n'
            '          <h3><a href="{prod}/{slug}.html">{esc}</a></h3>\n'
            '          <div class="card-meta"><span class="price">{price}</span><span class="kind">{kind_label}</span></div>\n'
            '          <a class="buy" href="{prod}/{slug}.html">{view}</a>\n'
            '        </div>\n'
            '      </article>'.format(cat=cat, img=img_file, esc=esc, iw=iw, ih=ih,
                                      prod=prod_sub, rel=rel,
                                      slug=product_slug(code),
                                      price=price_str(price),
                                      kind_label=kind_label,
                                      view=s['view_print']))

    # Shop layout (29 Dec 2026, her ask 20:09 EET: the same 2+1
    # arrangement on mobile too — 2 columns on the phone as well):
    # each set on its own full-width row, then ONE singles row with
    # 4 cards — the set's 3 singles + the set's portrait lifestyle
    # photo (all 3 prints in a room) — which fills the gap beside the
    # 3rd single. No more centred 3rd card. Each lone single gets its
    # lifestyle v2 photo beside it. PRODUCTS is ordered as set + 3
    # singles, repeated 12 times, then the two lone singles.
    groups = []
    card_cats = []  # data-cat of every card rendered (filters count cards)
    i = 0
    while i < len(PRODUCTS):
        p = PRODUCTS[i]
        if p[4] == 'set3':
            assert i + 3 < len(PRODUCTS) and all(
                PRODUCTS[i + j][4] == 'single' for j in (1, 2, 3)), \
                'set %s not followed by exactly 3 singles' % p[0]
            singles = PRODUCTS[i + 1:i + 4]
            life_file = 'lifestyle-%s-portret.jpg' % product_slug(p[0])
            groups.append(
                '    <section class="set-group">\n'
                '      <div class="set-row">\n' + _card_html(p) + '\n      </div>\n'
                '      <div class="singles-row">\n'
                + '\n'.join(_card_html(q) for q in singles)
                + '\n' + _lifestyle_card_html(p, life_file)
                + '\n      </div>\n'
                '    </section>')
            card_cats += [p[3]] + [q[3] for q in singles] + [p[3]]
            i += 4
        else:
            # Lone single with no set (Blush Peony Bouquet, Yellow Daffodil
            # Bouquet): one singles row with the single + its lifestyle v2
            # photo beside it (filename derived from the slug).
            groups.append(
                '    <section class="set-group">\n'
                '      <div class="singles-row">\n' + _card_html(p)
                + '\n' + _lifestyle_card_html(p, 'lifestyle-%s-v2.jpg' % product_slug(p[0]))
                + '\n      </div>\n'
                '    </section>')
            card_cats += [p[3], p[3]]
            i += 1
    # 50 products + 12 set lifestyle cards + 2 lone-single lifestyle cards
    # = 64 cards. Flower singles is 31, not 30: 27 group singles + the
    # bouquet's product card + its lifestyle card + the daffodil's product
    # card + its lifestyle card (each lone single contributes 2 cards).
    assert len(card_cats) == 64, 'card count is %d, expected 64' % len(card_cats)
    assert card_cats.count('sets') == 18, 'sets cards: %d' % card_cats.count('sets')
    assert card_cats.count('singles') == 31, 'singles cards: %d' % card_cats.count('singles')
    assert card_cats.count('tropical-sets') == 6, 'tropical-sets cards: %d' % card_cats.count('tropical-sets')
    assert card_cats.count('tropical-singles') == 9, 'tropical-singles cards: %d' % card_cats.count('tropical-singles')
    cards = groups
    cats = CATEGORIES if lang == 'en' else CATEGORIES_RO
    filters = '\n'.join(
        '        <button class="filter{active}" data-filter="{key}">{label} <span class="count">{n}</span></button>'.format(
            active=' active' if key == 'all' else '', key=key, label=label,
            n=len(card_cats) if key == 'all' else card_cats.count(key))
        for key, label in cats
        if key == 'all' or any(p[3] == key for p in PRODUCTS))

    import json as _json
    _items = []
    for _i, (_code, _title, _price, _cat, _kind, _img, _fb) in enumerate(PRODUCTS):
        _title = _title if lang == 'en' else RO_TITLES[_code]
        _items.append({"@type": "ListItem", "position": _i + 1, "item": {
            "@type": "Product",
            "name": _title,
            "image": "https://worldincolours.com/images/%s.jpg" % _code,
            "url": "https://payhip.com/b/%s" % _code,
            "offers": {"@type": "Offer", "priceCurrency": "USD",
                       "price": "%.2f" % _price,
                       "availability": "https://schema.org/InStock"}}})
    json_ld = ('<script type="application/ld+json">\n'
               + _json.dumps({"@context": "https://schema.org",
                              "@type": "ItemList",
                              "itemListElement": _items},
                             ensure_ascii=False, indent=2)
               + '\n</script>')

    # Photo marquee band: the 38 single lifestyle photos, duplicated once
    # for a seamless loop (the second copy is hidden from assistive tech).
    marquee_items = []
    for code, title, price, cat, kind, img_rel, fb in PRODUCTS:
        if kind != 'single':
            continue
        name = title if lang == 'en' else RO_TITLES[code]
        esc = name.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
        marquee_items.append(
            '      <a class="photo-band-item" href="{prod}/{slug}.html">'
            '<img src="{rel}images/banda/lifestyle-{slug}-v2-thumb.jpg" '
            'alt="{esc}" loading="lazy" width="300" height="400"></a>'.format(
                prod=prod_sub, slug=product_slug(code), rel=rel, esc=esc))
    _items_html = '\n'.join(marquee_items)
    photo_band = ('<div class="photo-band">\n'
                  '  <div class="photo-band-track">\n'
                  '    <div class="photo-band-group">\n' + _items_html + '\n    </div>\n'
                  '    <div class="photo-band-group" aria-hidden="true">\n' + _items_html + '\n    </div>\n'
                  '  </div>\n'
                  '</div>')

    # Articles section: newest first; the 2 most recent visible, the other 6
    # behind a "See more" button that expands in place (no separate page).
    ordered = list(reversed(articles))

    def _article_card(a):
        return ('    <article class="article-card">\n'
                '      <h3><a href="%s/%s.html">%s</a></h3>\n'
                '      <p>%s</p>\n'
                '    </article>\n' % (art_sub, a['slug'], _html.escape(a['title']),
                                      _html.escape(a['meta'])))

    articles_section = (
        '<section id="%s" class="articles">\n' % s['sec_articles']
        + '  <h2>%s</h2>\n' % s['articles_h2']
        + '  <p class="articles-intro">%s</p>\n' % s['articles_intro']
        + '  <div class="article-list">\n'
        + ''.join(_article_card(a) for a in ordered[:2])
        + '  </div>\n'
        + '  <div class="article-list article-list-more" id="more-articles-list" hidden>\n'
        + ''.join(_article_card(a) for a in ordered[2:])
        + '  </div>\n'
        + '  <button class="btn articles-toggle" type="button" data-more="%s" data-less="%s" aria-expanded="false" aria-controls="more-articles-list">%s</button>\n'
          % (s['see_more'], s['see_less'], s['see_more'])
        + '</section>')

    terms_url = 'terms.html' if lang == 'en' else 'termeni.html'
    privacy_url = 'privacy.html' if lang == 'en' else 'confidentialitate.html'
    html = '''<!DOCTYPE html>
<html lang="{LANG}">
<head>
{GA_HEAD}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SEO_TITLE}</title>
<meta name="description" content="{META}">
<meta name="color-scheme" content="light">
<link rel="icon" href="{REL}images/logo.jpg">
<link rel="preload" href="{REL}fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{REL}fonts/cormorant-garamond-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{REL}fonts/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{REL}style.css?v={CSS_VER}">
<link rel="canonical" href="{URL}">
{HREFLANG}
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{SEO_TITLE}">
<meta property="og:description" content="{META}">
<meta property="og:locale" content="{OG_LOCALE}">
<meta property="og:image" content="https://worldincolours.com/images/banner.jpg">
{JSONLD}
</head>
<body>
<div class="announce">
  <p class="a-line1">{A1}</p>
  <p class="a-line2">{A2}</p>
  {LANG_SWITCH}
</div>
<header class="site-header">
  <a class="brand" href="#">
    <img src="{REL}images/logo.jpg" alt="WorldInColours logo" width="44" height="44">
    <span>WorldInColours</span>
  </a>
  <nav>
    <a href="#{SEC_SHOP}" class="nav-italic">{NAV_SHOP}</a>
    <a href="#{SEC_ABOUT}">{NAV_ABOUT}</a>
    <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">{NAV_PAYHIP}</a>
    <a href="https://www.pinterest.com/worldincoloursro/" target="_blank" rel="noopener" class="nav-italic">{NAV_PINTEREST}</a>
  </nav>
</header>

<section class="hero">
  <img class="hero-banner" src="{REL}images/banner.jpg" alt="{HERO_ALT}" width="1400" height="420">
  <div class="hero-text">
    <h1>{HERO_H1}</h1>
    <p>{HERO_P}</p>
    <p class="hero-cta"><a class="btn" href="#{SEC_SHOP}">{HERO_CTA}</a> <span class="hero-note">{HERO_NOTE}</span></p>
  </div>
</section>
{PHOTO_BAND}

<main id="{SEC_SHOP}">
  <h2 class="shop-title">{SHOP_TITLE}</h2>
  <div class="filters" role="group" aria-label="Filter products by category">
{FILTERS}
  </div>
  <p class="result-count" id="result-count" data-all="{COUNT_ALL}" data-some="{COUNT_SOME}">{COUNT_TEXT}</p>
  <div class="shop-groups">
{CARDS}
  </div>
</main>

<div class="motif-band" aria-hidden="true"></div>

{ARTICLES_SECTION}

<section id="{SEC_ABOUT}" class="about">
  <h2>{ABOUT_H2}</h2>
  <p>{ABOUT_P}</p>
  <div class="features">
    <div class="feature">
      <h3>{FEAT1_H}</h3>
      <p>{FEAT1_P}</p>
    </div>
    <div class="feature">
      <h3>{FEAT2_H}</h3>
      <p>{FEAT2_P}</p>
    </div>
    <div class="feature">
      <h3>{FEAT3_H}</h3>
      <p>{FEAT3_P}</p>
    </div>
  </div>
  <p class="about-note">{ABOUT_NOTE}</p>
</section>

<footer class="site-footer">
  <img src="{REL}images/logo.jpg" alt="WorldInColours logo" width="56" height="56">
  <p class="footer-brand">WorldInColours</p>
  <p class="footer-tag">{FOOTER_TAG}</p>
  <p class="footer-links">
    <a href="https://payhip.com/WorldInColours" target="_blank" rel="noopener">{NAV_PAYHIP}</a> ·
    <a href="https://www.pinterest.com/worldincoloursro/" target="_blank" rel="noopener">Pinterest</a> ·
    <a href="#{SEC_ARTICLES}">{FOOTER_ARTICLES}</a> ·
    <a href="{TERMS_URL}">{FOOTER_TERMS}</a> ·
    <a href="{PRIVACY_URL}">{FOOTER_PRIVACY}</a>
  </p>
  <div class="footer-wave" aria-hidden="true"></div>
  <p class="copyright">{COPYRIGHT}</p>
</footer>
<script src="{REL}script.js?v={CSS_VER}"></script>
{COOKIE_BANNER}
</body>
</html>
'''
    en_url = 'https://worldincolours.com/'
    ro_url = 'https://worldincolours.com/ro/'
    html = (html.replace('{LANG}', lang)
                .replace('{GA_HEAD}', ga_head_html())
                .replace('{COOKIE_BANNER}', cookie_banner_html(lang))
                .replace('{REL}', rel)
                .replace('{CSS_VER}', CSS_VER)
                .replace('{SEO_TITLE}', s['site_title'])
                .replace('{META}', s['site_meta'])
                .replace('{URL}', url)
                .replace('{HREFLANG}', hreflang_html(en_url, ro_url))
                .replace('{OG_LOCALE}', s['og_locale'])
                .replace('{JSONLD}', json_ld)
                .replace('{A1}', s['announce1'])
                .replace('{A2}', s['announce2'])
                .replace('{SEC_SHOP}', s['sec_shop'])
                .replace('{SEC_ABOUT}', s['sec_about'])
                .replace('{SEC_ARTICLES}', s['sec_articles'])
                .replace('{NAV_SHOP}', s['nav_shop'])
                .replace('{NAV_ABOUT}', s['nav_about'])
                .replace('{NAV_PAYHIP}', s['nav_payhip'])
                .replace('{NAV_PINTEREST}', s['nav_pinterest'])
                .replace('{LANG_SWITCH}', lang_switch_html(other_url, lang))
                .replace('{HERO_ALT}', hero_alt)
                .replace('{HERO_H1}', s['hero_h1'])
                .replace('{HERO_P}', s['hero_p'])
                .replace('{HERO_CTA}', s['hero_cta'])
                .replace('{HERO_NOTE}', s['hero_note'])
                .replace('{SHOP_TITLE}', s['shop_title'])
                .replace('{FILTERS}', filters)
                .replace('{COUNT_ALL}', s['showing_all'])
                .replace('{COUNT_SOME}', s['showing_some'])
                .replace('{COUNT_TEXT}', s['showing_all'].replace('{n}', str(len(card_cats))))
                .replace('{CARDS}', '\n'.join(cards))
                .replace('{PHOTO_BAND}', photo_band)
                .replace('{ARTICLES_SECTION}', articles_section)
                .replace('{ABOUT_H2}', s['about_h2'])
                .replace('{ABOUT_P}', s['about_p'])
                .replace('{FEAT1_H}', s['feat1_h'])
                .replace('{FEAT1_P}', s['feat1_p'])
                .replace('{FEAT2_H}', s['feat2_h'])
                .replace('{FEAT2_P}', s['feat2_p'])
                .replace('{FEAT3_H}', s['feat3_h'])
                .replace('{FEAT3_P}', s['feat3_p'])
                .replace('{ABOUT_NOTE}', s['about_note'])
                .replace('{FOOTER_TAG}', s['footer_tag'])
                .replace('{FOOTER_ARTICLES}', s['footer_articles'])
                .replace('{FOOTER_TERMS}', s['footer_terms'])
                .replace('{FOOTER_PRIVACY}', s['footer_privacy'])
                .replace('{TERMS_URL}', terms_url)
                .replace('{PRIVACY_URL}', privacy_url)
                .replace('{COPYRIGHT}', s['copyright']))
    out_path = os.path.join(OUT, 'index.html' if lang == 'en'
                            else os.path.join('ro', 'index.html'))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('index.html written:', lang, len(html), 'bytes')


def main():
    assert len(PRODUCTS) == 50, 'product count is %d, expected 50' % len(PRODUCTS)
    codes = [p[0] for p in PRODUCTS]
    assert len(set(codes)) == 50, 'duplicate payhip codes!'
    assert set(SLUGS) == set(codes), 'SLUGS keys do not match product codes!'
    assert len(set(SLUGS.values())) == 50, 'duplicate product slugs!'

    missing = []
    used_fallback = []
    for code, title, price, cat, kind, img_rel, fb in PRODUCTS:
        fn = web_image(img_rel, code)
        if fn is None and fb:
            used_fallback.append(code)
            fn = web_image(fb, code)
        if fn is None:
            missing.append(code)
    # logo + banner
    logo = Image.open(os.path.join(BASE, 'identitate-magazin/icon-magazin-worldincolours-500x500.png')).convert('RGB')
    logo.save(os.path.join(IMG, 'logo.jpg'), 'JPEG', quality=88, optimize=True)
    banner = Image.open(os.path.join(BASE, 'identitate-magazin/banner-magazin-worldincolours-3360x840.jpg')).convert('RGB')
    # crop dreapta (păstrează textul "World in Colours" + florile din stânga): 3360x840 -> 2800x840, apoi 1400x420 — varianta 1250 tăia prea mult din flori (28 Dec 02:18 EET)
    banner = banner.crop((560, 0, 3360, 840))
    banner.thumbnail((1400, 1400), Image.LANCZOS)
    banner.save(os.path.join(IMG, 'banner.jpg'), 'JPEG', quality=80, optimize=True)

    print('products:', len(PRODUCTS))
    print('missing images (no cover, no fallback):', missing)
    print('used artwork fallback:', used_fallback)

    articles_en = load_articles('en')
    articles_ro = load_articles('ro')
    build_homepage('en', articles_en)
    build_homepage('ro', articles_ro)
    build_article_pages(articles_en, articles_ro)
    build_product_pages()
    build_sitemap(articles_en, articles_ro)


if __name__ == '__main__':
    main()

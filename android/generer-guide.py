#!/usr/bin/env python3
"""Génère laserfit-eps.pdf, le guide professeur de LaserFit.
Usage : python3 generer-guide.py   (reportlab requis, polices Arial de macOS)

La version affichée est lue dans app/src/main/assets/index.html ("Version X.Y" sous le titre) : relancer le
script à chaque version. Le texte reprend l'aide intégrée de l'app (modale « Aide ») : à mettre à jour ici
quand elle change. Le PDF contient le mot de passe initial du panneau prof : il est ignoré par git, à ne
jamais publier dans un dépôt public.
Convention EPS : aucun tiret cadratin dans les documents générés."""
import os
import re
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle)

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, 'laserfit-eps.pdf')
with open(os.path.join(ICI, 'app', 'src', 'main', 'assets', 'index.html'), encoding='utf-8') as f:
    VERSION = re.search(r'<p class="version-app">Version ([0-9.]+)</p>', f.read()).group(1)

POL = '/System/Library/Fonts/Supplemental/'
pdfmetrics.registerFont(TTFont('F', POL + 'Arial.ttf'))
pdfmetrics.registerFont(TTFont('FB', POL + 'Arial Bold.ttf'))
pdfmetrics.registerFont(TTFont('FI', POL + 'Arial Italic.ttf'))
pdfmetrics.registerFont(TTFont('FM', POL + 'Courier New Bold.ttf'))
pdfmetrics.registerFontFamily('F', normal='F', bold='FB', italic='FI', boldItalic='FB')

ORANGE = colors.HexColor('#F57C00')
ORANGE_BG = colors.HexColor('#FFF8E7')
TEAL = colors.HexColor('#2A9D95')
ROUGE = colors.HexColor('#C62828')
GRIS = colors.HexColor('#555555')

corps = ParagraphStyle('corps', fontName='F', fontSize=9.3, leading=12.6, spaceAfter=4, textColor=colors.HexColor('#333333'))
puce = ParagraphStyle('puce', parent=corps, leftIndent=14, bulletIndent=3, spaceAfter=3)
puce2 = ParagraphStyle('puce2', parent=corps, leftIndent=30, bulletIndent=19, spaceAfter=3)
titre = ParagraphStyle('titre', fontName='FB', fontSize=24, leading=28, textColor=colors.HexColor('#222222'), alignment=1)
sous = ParagraphStyle('sous', fontName='F', fontSize=10.5, leading=14, textColor=GRIS, spaceAfter=4, alignment=1)
h2 = ParagraphStyle('h2', fontName='FB', fontSize=13, leading=16, textColor=ORANGE, spaceBefore=7, spaceAfter=3, keepWithNext=1)
note = ParagraphStyle('note', parent=corps, fontSize=9, leading=12, textColor=colors.HexColor('#444444'))
pied = ParagraphStyle('pied', parent=corps, alignment=1, textColor=GRIS)


def P(t, st=corps):
    return Paragraph(t, st)


def B(t):
    return Paragraph(t, puce, bulletText='•')


def B2(t):
    return Paragraph(t, puce2, bulletText='–')


def encadre(paragraphes, fond=ORANGE_BG):
    t = Table([[paragraphes]], colWidths=[170 * mm])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), fond), ('BOX', (0, 0), (-1, -1), 1.2, ORANGE),
                           ('LEFTPADDING', (0, 0), (-1, -1), 10), ('TOPPADDING', (0, 0), (-1, -1), 6),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
    return t


def en_tete(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setFillColor(ORANGE)
    canvas.rect(0, h - 5 * mm, w, 5 * mm, stroke=0, fill=1)
    canvas.rect(0, 0, w, 5 * mm, stroke=0, fill=1)
    canvas.setFont('F', 8)
    canvas.setFillColor(GRIS)
    canvas.drawRightString(w - 20 * mm, 10 * mm,
                           "Guide professeur - LaserFit - version %s - page %d" % (VERSION, doc.page))
    canvas.restoreState()


def lien_apk():
    return encadre([
        Paragraph("<b>Téléchargement de l'APK (Android)</b>", corps),
        Paragraph('<font name="FM" size="8.5">https://github.com/msjeps/epslaserfit/releases/latest/download/LaserFit.apk</font>', corps),
        Paragraph("À ouvrir dans le navigateur de la tablette, connectée au <b>Wi-Fi, avant le cours</b> (jamais "
                  "d'internet pendant le cours). Le nom du fichier est toujours <b>LaserFit.apk</b> : le lien "
                  "donne toujours la dernière version.", corps)], fond=colors.white)


def mot_de_passe():
    t = Table([[Paragraph('<b>Mot de passe initial :</b>', corps),
                Paragraph('<font name="FM" size="12">ADMINPROF</font>', ParagraphStyle('d', parent=corps, alignment=2))]],
              colWidths=[100 * mm, 70 * mm])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.white), ('BOX', (0, 0), (-1, -1), 1.2, ORANGE),
                           ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                           ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                           ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
    return t


def contenu():
    s = []
    s.append(P("Guide professeur", titre))
    s.append(P("LaserFit : application de fitness et de tir laser en biathlon EPS (version %s)" % VERSION, sous))
    ligne = Table([['']], colWidths=[170 * mm], rowHeights=[2])
    ligne.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), 1.5, TEAL)]))
    s += [ligne, Spacer(1, 4)]

    s.append(P('Présentation', h2))
    s.append(P("LaserFit est une application pour les cours d'EPS (collège/lycée/AS) : des exercices de fitness au "
               "format <b>Tabata</b> (effort/récupération) alternés avec du <b>tir laser</b>, en mode <b>solo</b> ou en "
               "mode <b>équipe</b> (relais), avec barèmes de points, badges, classement et exports. Elle est pensée "
               "pour un usage sur tablette en gymnase ou au stade."))
    s.append(P("L'application fonctionne <b>entièrement hors connexion</b> : aucun accès internet n'est nécessaire "
               "pendant le cours."))

    s.append(P('Lancement', h2))
    s.append(P("LaserFit est une application web (PWA), accessible sur outils-eps.fr sans passer par un store "
               "d'applications, et une APK pour les tablettes Android. Les données restent uniquement sur l'appareil "
               "utilisé :"))
    s.append(B("<b>Sur tablette ou smartphone Android</b> : ouvrez le lien avec Chrome, puis le menu (les trois points "
               "verticaux en haut à droite), puis « Ajouter à l'écran d'accueil » (ou « Installer l'application ») : "
               "l'icône apparaît directement, sans passer par le Play Store."))
    s.append(B("<b>Sur iPhone/iPad</b> : ouvrez le lien avec Safari (obligatoire), appuyez sur le bouton Partager, "
               "puis « Sur l'écran d'accueil »."))
    s.append(B("<b>Sur ordinateur (PC/Mac)</b> : accessible depuis n'importe quel navigateur, pour préparer la "
               "configuration ou faire un test rapide."))
    s.append(B("<b>Sur Android, installation de l'APK</b> (recommandée pour les tablettes de la classe) : téléchargez "
               "le fichier avec le lien ci-dessous, puis ouvrez-le depuis les téléchargements (autorisez « Installer "
               "des applications inconnues » pour le navigateur si demandé, uniquement pour cette installation). Si "
               "Android affiche « Appli dangereuse bloquée », touchez le petit lien « Installer quand même » (pas le "
               "bouton OK). Une mise à jour s'installe par-dessus la version précédente : les réglages sont "
               "conservés. L'APK s'utilise en portrait, écran toujours allumé et plein écran."))
    s.append(Spacer(1, 3))
    s.append(lien_apk())
    s.append(Spacer(1, 5))
    s.append(P("Une fois lancée, l'application fonctionne sans connexion, écran maintenu allumé pendant la séance. La "
               "version affichée sous le titre de l'application permet de vérifier que toutes les tablettes sont à "
               "jour."))

    s.append(P('Modes de jeu', h2))
    s.append(B("<b>Solo</b> : un élève réalise un circuit d'exercices de fitness alternés avec des tirs de précision "
               "laser ; un observateur/coach compte les répétitions et valide les tirs. Un élève dispensé peut "
               "observer jusqu'à <b>5 pratiquants</b> successifs sans reconfigurer la séance."))
    s.append(B("<b>Équipe (relais)</b> : chaque coureur enchaîne exercices et tirs, puis passe au suivant. Deux "
               "organisations au choix à l'écran de configuration :"))
    s.append(B2("<b>Une équipe par tablette</b> (conseillé) : jusqu'à 8 tablettes en simultané, départ donné à la voix. "
                "À la fin, la tablette affiche en grand le total, le nombre de passages et la moyenne de l'équipe."))
    s.append(B2("<b>Plusieurs équipes sur une tablette</b> : 2 à 4 équipes qui passent à tour de rôle (pas de "
                "simultanéité)."))

    s.append(P("Déroulement d'une séance", h2))
    s.append(B("<b>Exercices</b> : 14 exercices proposés (jumping jacks, 1/2 burpees, 1/2 squats, pompes inclinées, "
               "planches militaires, step ups, etc.), avec démonstration animée. Les barèmes de points s'adaptent "
               "automatiquement à la durée choisie."))
    s.append(B("<b>Séance partielle</b> : à l'écran de configuration, mettez « Nombre d'exercices » à <b>0</b> pour "
               "une séance de <b>tirs uniquement</b> (élève dispensé d'exercice), ou « Nombre de sessions de tirs » à "
               "<b>0</b> pour une séance d'<b>exercices uniquement</b>."))
    s.append(B("<b>Tirs laser</b> : séries à 3, 5 ou 8 m ; le coach valide chaque tir réussi, les points par tir sont "
               "réglables par le professeur."))
    s.append(B("<b>Chronomètre Tabata</b> : compteurs de répétitions et de tirs, bips sonores et vibrations de début "
               "et de fin d'exercice."))
    s.append(B("<b>Résultats</b> : score total, détail par exercice, badges de performance, graphique de progression "
               "des tirs et classement de la classe (enregistré sur la tablette)."))
    s.append(B("<b>Bouton Retour</b> : sur tablette (APK), une confirmation est demandée avant de quitter une séance "
               "en cours."))
    s.append(P("<b>Sauvegarde automatique</b> : toute la séance est enregistrée en continu. Après une fermeture "
               "accidentelle, un appel ou une mise en veille, l'application propose de <b>reprendre la séance</b> : "
               "l'atelier en cours repart de zéro, les ateliers terminés et les observations archivées sont "
               "conservés. « Nouvelle séance » efface la sauvegarde."))

    s.append(P('Mode équipes : gestion par l\'enseignant', h2))
    s.append(P("Le bouton « <b>Gestion du mode équipes</b> » (écran d'accueil de la tablette enseignant) permet "
               "d'organiser un classement entre tablettes :"))
    s.append(B("Choisissez le nombre d'équipes (2 à 8) et la <b>couleur</b> de chacune (une couleur différente par "
               "tablette)."))
    s.append(B("Sur chaque tablette d'élèves : mode équipe, « Une équipe par tablette », puis la couleur attribuée "
               "(à ne plus changer, elle identifie l'équipe). Seul le nom de l'équipe peut être modifié."))
    s.append(B("En fin de relais, scannez le <b>QR code</b> affiché sur chaque tablette avec la caméra de la tablette "
               "enseignant (bouton « Scanner »), ou saisissez le total et les passages à la main."))
    s.append(B("Choisissez le calcul du classement : <b>total des points</b> ou <b>moyenne par passage</b> (plus "
               "équitable si les équipes n'ont pas le même nombre de passages, un élève pouvant passer deux fois "
               "quand les effectifs diffèrent)."))

    s.append(P('Récupération des résultats', h2))
    s.append(B("<b>Export CSV</b> (compatible Excel, séparateur « ; ») : téléchargé directement dans les "
               "Téléchargements de la tablette. Nom du fichier : "
               "<font name='FM' size='8.5'>laserfit_classe_AAAA-MM-JJ_HH-MM.csv</font>."))
    s.append(B("<b>QR code</b> : à scanner avec le téléphone du professeur pour récupérer les résultats sans câble ni "
               "clé USB. L'application <b>Scan EPS</b> (outils-eps.fr/scan-eps) permet de rassembler les scores dans "
               "un même tableau récapitulatif."))
    s.append(B("<b>Confidentialité</b> : aucune donnée d'élève ne quitte la tablette. La caméra n'est utilisée que "
               "pour lire un QR d'équipe : rien n'est enregistré ni envoyé."))

    s.append(P('Accès professeur : configuration avancée', h2))
    s.append(P("Un accès protégé par mot de passe (Réglages &gt; Configuration avancée) permet d'adapter l'application "
               "à la classe et au niveau des élèves :"))
    s.append(B("<b>Barèmes</b> : chaque exercice a sa fiche (qui se déplie d'un appui sur son nom, une seule ouverte à "
               "la fois) avec ses paliers de points."))
    s.append(B("<b>Menu des exercices</b> : décochez « Afficher dans le menu » pour masquer un exercice du choix, sans "
               "le supprimer."))
    s.append(B("<b>Nouvel exercice</b> : ajout d'un exercice personnalisé (nom, description facultative, paliers de "
               "points), supprimable depuis sa fiche."))
    s.append(B("<b>Points de tir</b> modifiables pour chaque distance (3, 5, 8 m)."))
    s.append(B("<b>Mot de passe</b> personnalisé (6 caractères minimum) et « Réinitialiser aux valeurs par défaut » "
               "pour remettre les barèmes d'origine."))
    s.append(B("Ces réglages sont <b>propres à chaque tablette</b> : à refaire sur chacune si vous les modifiez."))
    s.append(Spacer(1, 4))
    s.append(mot_de_passe())
    s.append(Spacer(1, 4))
    s.append(P("<b>À faire avant la première séance : changez ce mot de passe sur chaque tablette.</b> Le mot de "
               "passe initial est le même sur toutes les tablettes et il n'est pas secret : il se retrouve dans le "
               "code de l'application. Il évite surtout que les barèmes soient modifiés par mégarde ou par curiosité "
               "pendant une séance ; il ne protège aucune donnée d'élève. Ne le communiquez pas aux élèves. Un "
               "avertissement s'affiche dans le panneau tant que le mot de passe initial est actif.", note))
    s.append(P("<b>Erreurs et oubli</b> : après 5 mots de passe incorrects, l'accès au panneau est <b>verrouillé 15 "
               "minutes</b> (le mot de passe que vous avez choisi n'est jamais effacé par les erreurs). Un mot de "
               "passe personnalisé n'est pas récupérable : en cas d'oubli, il faut effacer les données de "
               "l'application (Android : Paramètres &gt; Applications &gt; LaserFit &gt; Stockage). Cela rétablit le mot "
               "de passe initial <b>et efface aussi les réglages, barèmes et classement de cette tablette</b>.", note))

    s.append(P("LaserFit, application développée par <b>Nathalie Prenois</b>, professeure EPS (Antibes), "
               "<b>https://outils-eps.fr</b>", pied))
    return s


def main():
    doc = BaseDocTemplate(SORTIE, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=14 * mm,
                          bottomMargin=16 * mm, title='Guide professeur LaserFit', author='Nathalie Prenois')
    cadre = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
    doc.addPageTemplates([PageTemplate(id='p', frames=[cadre], onPage=en_tete)])
    doc.build(contenu())
    print('OK : %s (version %s)' % (SORTIE, VERSION))


if __name__ == '__main__':
    main()

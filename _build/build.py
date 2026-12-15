#!/usr/bin/env python3
"""Génère toutes les pages du site à partir de _build/template.html.
Usage : python3 _build/build.py   (depuis la racine du dépôt)
Les textes SEO sont volontairement « evergreen » : aucune date, aucune info qui change."""
import json, os, re, datetime
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE='https://ideedefilm.com'
def P(path,name,title,desc,**kw):
    d={'path':path,'name':name,'title':title,'desc':desc}; d.update(kw); return d
PAGES={
 'accueil':P('/','Accueil','Idée de film : quoi regarder ce soir ? Films et séries',
  "Une idée de film pour ce soir ? Trouve quoi regarder selon tes envies : tendances, films à voir en famille, film au hasard, dispo sur Netflix, Prime Video, Disney+…",view='accueil'),
 'explorer':P('/explorer/','Explorer','Explorer des idées de films : populaires, mieux notés, par genre',
  "Explore des idées de films par genre, année, durée ou plateforme : les plus populaires, les mieux notés, les plus récents. Trouve ton prochain film en quelques clics.",view='explorer'),
 'evaluer':P('/evaluer/','Évaluer','Évaluer des films : trouve ton idée de film selon tes goûts',
  "Note les films que tu as vus (aimé, bof, pas aimé, coup de cœur) et reçois des idées de films choisies selon tes goûts. Tout reste enregistré dans ton navigateur.",view='evaluer'),
 'selection':P('/ma-selection/','Ma sélection','Ma sélection : tes coups de cœur et idées de films à voir',
  "Retrouve tes coups de cœur, tes films à regarder en premier et des idées de films recommandées d'après tes goûts, au même endroit.",view='selection',nav='selection',tab='later',
  h1='Ma sélection : tes idées de films',intro="Tes coups de cœur, les films à revoir et ceux que tu as consultés, puis des idées de films choisies pour toi. Tout reste enregistré dans ce navigateur."),
 'famille':P('/films-en-famille/','Films à voir en famille','Films à voir en famille : idées de films pour toute la famille',
  "Une idée de film pour la soirée en famille ? Films familiaux populaires et bien notés, animation et comédies pour petits et grands, avec où les regarder.",view='famille',nav='accueil'),
}
# --- sous-pages « Ma sélection » (données personnelles : indexables = non, utiles = oui)
SEL=[('heart','selection-heart','/ma-selection/coups-de-coeur/','Mes coups de cœur','Mes coups de cœur : les films que tu as adorés',"Retrouve les films que tu as adorés, ceux qui t'ont donné envie de chercher d'autres idées de films dans le même esprit."),
     ('up','selection-up','/ma-selection/films-aimes/','Films aimés','Films aimés : ta liste de films que tu as appréciés',"Ta liste de films aimés, enregistrée dans ton navigateur, pour retrouver une idée de film qui te correspond."),
     ('meh','selection-meh','/ma-selection/films-bof/','Films bof','Films bof : ceux qui ne t\'ont pas vraiment convaincu',"Les films qui t'ont laissé mitigé : ils aident à affiner tes idées de films recommandées."),
     ('down','selection-down','/ma-selection/films-pas-aimes/','Films pas aimés','Films pas aimés : ceux à éviter la prochaine fois',"Les films que tu n'as pas aimés, pour ne plus les voir réapparaître dans tes idées de films.")]
for tab,key,path,name,title,desc in SEL:
    PAGES[key]=P(path,name,title,desc,view='selection',nav='selection',tab=tab,h1=title.split(' : ')[0]+' : ta sélection',intro=desc,noindex=True)
# --- pages thématiques : une par rangée de l'accueil (contenu public = utile pour Google)
def about(h2,blocks):
    out='<h2>%s</h2>'%h2
    for h3,txt in blocks: out+='<h3>%s</h3><p>%s</p>'%(h3,txt)
    return out
THEMES=[
 ('tendances','/films-tendances/','Films tendances','Films tendances : idées de films dont tout le monde parle',
  "Les films et séries du moment : une idée de film tendance pour ce soir, mise à jour en continu.",'Films tendances : les idées de films du moment',
  "Les films dont tout le monde parle en ce moment, classés par popularité.",
  about('Une idée de film tendance, c\'est quoi ?',[('Des films plébiscités','Cette page réunit les films et séries que le public regarde le plus. Si tu cherches une idée de film dont on parle autour de toi, c\'est le bon point de départ.'),('Comment choisir ?','Ouvre une fiche pour voir la note, la durée, le résumé bande-annonce et où regarder le film. Ajoute-le à ta sélection pour le retrouver ensuite.')])),
 ('affiche','/films-a-l-affiche/','Films à l\'affiche','Films à l\'affiche : idées de films à voir au cinéma',
  "Les films à l'affiche au cinéma en France : une idée de film pour ta prochaine sortie en salle.",'Films à l\'affiche : une idée de film pour le cinéma',
  "Les films en salle en France en ce moment (ou, en mode séries, les nouveautés les plus populaires).",
  about('Trouver une idée de film pour le cinéma',[('Sortie en salle','Cette page liste les films actuellement à l\'affiche. Compare les notes et les résumés pour choisir ta séance.'),('Et après la salle ?','Les films qui te plaisent peuvent rejoindre ta sélection, en attendant de les retrouver en streaming.')])),
 ('mieux-notes','/films-les-mieux-notes/','Films les mieux notés','Films les mieux notés : les meilleures idées de films',
  "Les films les mieux notés par le public, parmi ceux qui ont beaucoup de votes : des idées de films sûres.",'Films les mieux notés : les meilleures idées de films',
  "Les meilleures notes TMDB, uniquement parmi les films ayant beaucoup de votes.",
  about('Des idées de films qui ont fait leurs preuves',[('Une note fiable','Pour éviter les notes trompeuses, seuls les films avec un grand nombre de votes sont affichés. Tu trouves ici des idées de films appréciées par un large public.'),('Classiques et incontournables','Beaucoup de films de cette liste sont des classiques à voir au moins une fois. Note-les ensuite pour affiner tes recommandations.')])),
 ('pepites','/pepites-cachees/','Pépites cachées','Pépites cachées : des idées de films très bien notés mais peu connus',
  "Des films très bien notés mais encore peu connus : une idée de film originale loin des grands succès.",'Pépites cachées : des idées de films à découvrir',
  "Très bien notés, mais encore peu connus du grand public.",
  about('Sortir des sentiers battus',[('Pourquoi des pépites ?','Les films les plus populaires ne sont pas toujours les meilleurs. Cette page met en avant des films très bien notés avec peu de votes, pour trouver une idée de film originale.'),('Comment les choisir ?','Lis le résumé, regarde la bande-annonce, puis mets de côté ceux qui te tentent dans ta sélection.')])),
 ('streaming','/films-en-streaming/','Films en streaming','Films en streaming : idées de films disponibles sur abonnement',
  "Des films inclus dans un abonnement de streaming en France : une idée de film à regarder tout de suite.",'Films en streaming : une idée de film à regarder tout de suite',
  "Inclus dans un abonnement de streaming en France.",
  about('Une idée de film sans acheter ni louer',[('Inclus dans ton abonnement','Cette page affiche des films disponibles en streaming par abonnement. Chaque fiche indique sur quelle plateforme regarder.'),('Netflix, Prime Video, Disney+…','Utilise la page Explorer pour filtrer par plateforme précise et trouver une idée de film sur le service que tu as déjà.')])),
 ('au-hasard','/film-au-hasard/','Film au hasard','Film au hasard : une idée de film surprise à chaque visite',
  "Pas d'idée de film ? Découvre une sélection variée de films bien notés, renouvelée à chaque visite.",'Film au hasard : une idée de film surprise',
  "Une sélection variée de films bien notés, pour sortir de ses habitudes.",
  about('Laisse-toi surprendre',[('Pour les indécis','Quand on ne sait pas quoi regarder, le plus simple est de piocher. Cette page propose des films populaires et bien notés, de tous les genres.'),('Un coup de cœur ?','Si un film te plaît, ajoute-le à ta sélection ; sinon, recharge la page pour une nouvelle idée de film.')])),
]
for key,path,name,title,desc,h1,intro,ab in THEMES:
    PAGES['theme-'+key]=P(path,name,title,desc,view='theme',nav='accueil',theme=key,h1=h1,intro=intro,about=ab)

tpl=open(os.path.join(ROOT,'_build','template.html'),encoding='utf-8').read()
meta={}
for k,v in PAGES.items():
    m={x:v[x] for x in ('path','title','desc','view','nav','tab','h1','intro','theme','about','noindex') if x in v}
    meta[k]=m
# la page « selection » doit avoir tab/h1/intro (utilisés par route())
js=json.dumps(meta,ensure_ascii=False).replace('</','<\\/')
tpl=re.sub(r'/\*PAGE_META\*/.*?/\*END\*/', lambda m:'/*PAGE_META*/'+js+'/*END*/', tpl, flags=re.S)
# routes utiles au JS : les thèmes sont indexés par clé de page 'theme-xxx' ; ROW_PAGE donne la clé de PATHS
tpl=tpl.replace("const ROW_PAGE = { trend:'tendances', cinema:'affiche', top:'mieux-notes', gems:'pepites', disc:'au-hasard', stream:'streaming' };",
                "const ROW_PAGE = { trend:'theme-tendances', cinema:'theme-affiche', top:'theme-mieux-notes', gems:'theme-pepites', disc:'theme-au-hasard', stream:'theme-streaming' };")
VIEWKEYS=['accueil','explorer','evaluer','selection','famille','theme']
today=datetime.date.today().isoformat()
def esc(x): return x.replace('&','&amp;').replace('"','&quot;')
for key,p in PAGES.items():
    h=tpl; view=p['view']
    for k in VIEWKEYS:
        h=h.replace('%%H_'+k+'%%', '' if k==view else ' hidden')
    sel=PAGES['selection']
    h=h.replace('%%SEL_H1%%',esc(p.get('h1') if view=='selection' else sel['h1'])).replace('%%SEL_INTRO%%',esc(p.get('intro') if view=='selection' else sel['intro']))
    h=h.replace('%%TH_H1%%',esc(p.get('h1','') if view=='theme' else '')).replace('%%TH_INTRO%%',esc(p.get('intro','') if view=='theme' else '')).replace('%%TH_ABOUT%%',p.get('about','') if view=='theme' else '')
    # attribut data-k du bloc about (évite de ré-écrire inutilement)
    if view=='theme': h=h.replace('id="thAbout"','id="thAbout" data-k="%s"'%p['theme'])
    url=SITE+p['path']
    h=re.sub(r'<title>.*?</title>',lambda m:'<title>%s</title>'%esc(p['title']),h,count=1)
    h=re.sub(r'<meta name="description" content="[^"]*">',lambda m:'<meta name="description" content="%s">'%esc(p['desc']),h,count=1)
    h=re.sub(r'<link rel="canonical" href="[^"]*">',lambda m:'<link rel="canonical" href="%s">'%url,h,count=1)
    h=re.sub(r'<meta property="og:url" content="[^"]*">',lambda m:'<meta property="og:url" content="%s">'%url,h,count=1)
    h=re.sub(r'<meta property="og:title" content="[^"]*">',lambda m:'<meta property="og:title" content="%s">'%esc(p['title']),h,count=1)
    h=re.sub(r'<meta property="og:description" content="[^"]*">',lambda m:'<meta property="og:description" content="%s">'%esc(p['desc']),h,count=1)
    robots='noindex, follow' if p.get('noindex') else 'index, follow'
    if '<meta name="robots"' in h: h=re.sub(r'<meta name="robots" content="[^"]*">','<meta name="robots" content="%s">'%robots,h,count=1)
    else: h=h.replace('<link rel="canonical"','<meta name="robots" content="%s">\n<link rel="canonical"'%robots,1)
    app={"@context":"https://schema.org","@type":"WebApplication","name":"Idées de films","url":SITE+"/","description":PAGES['accueil']['desc'],"inLanguage":"fr-FR","applicationCategory":"EntertainmentApplication","operatingSystem":"Tous","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"EUR"}}
    crumbs=[{"@type":"ListItem","position":1,"name":"Idées de films","item":SITE+"/"}]
    if key.startswith('selection-'): crumbs+= [{"@type":"ListItem","position":2,"name":"Ma sélection","item":SITE+PAGES['selection']['path']},{"@type":"ListItem","position":3,"name":p['name'],"item":url}]
    elif key!='accueil': crumbs.append({"@type":"ListItem","position":2,"name":p['name'],"item":url})
    ld=[app] if key=='accueil' else [{"@context":"https://schema.org","@type":"WebPage","name":p['title'],"url":url,"description":p['desc'],"inLanguage":"fr-FR","isPartOf":{"@type":"WebSite","name":"Idées de films","url":SITE+"/"}}]
    ld.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":crumbs})
    block=''.join('<script type="application/ld+json">\n%s\n</script>\n'%json.dumps(x,ensure_ascii=False,indent=2).replace('</','<\\/') for x in ld)
    h=re.sub(r'<script type="application/ld\+json">.*?</script>\n',lambda m:block,h,count=1,flags=re.S)
    assert not re.findall(r'%%[A-Za-z_]+%%',h), (key, re.findall(r'%%[A-Za-z_]+%%',h))
    f=('index.html' if p['path']=='/' else p['path'].strip('/')+'/index.html')
    out=os.path.join(ROOT,f); os.makedirs(os.path.dirname(out),exist_ok=True)
    open(out,'w',encoding='utf-8').write(h)
    print('écrit',f,len(h))
sm=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for key,p in PAGES.items():
    if p.get('noindex'): continue
    pr='1.0' if key=='accueil' else ('0.8' if key in ('explorer','evaluer','selection','famille') else '0.7')
    sm.append('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>'%(SITE+p['path'],today,pr))
sm.append('</urlset>\n')
open(os.path.join(ROOT,'sitemap.xml'),'w',encoding='utf-8').write('\n'.join(sm))
print('sitemap ok')

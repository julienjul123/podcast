# SKILLS

Lié à [CLAUDE.md](CLAUDE.md). Ajouter ici toute nouvelle technique apprise (et son piège).

## collecter
Quand : étape 1, agent collecteur.
1. Les flux sont lus par GitHub (scripts/collecter_flux.py, branche `collecte`) : partir de ce relevé.
2. Approfondir les articles retenus avec WebSearch, puis ouvrir les adresses qu'il renvoie.
3. Compléter les rubriques pauvres et chercher de nouvelles sources.
4. Noter les résultats dans sources/candidats.md. Un nouveau flux fiable ajouté à flux-rss.md
   sera lu automatiquement ; un site qui refuse va dans la section « Écartés ».
Piège : certaines copies de flux datent de plusieurs semaines, toujours lire la date de l'article.
Piège (exécution automatique) : WebFetch demande une autorisation pour une adresse qui n'a pas été vue
dans une recherche (PROVENANCE_REQUIRED) et personne n'est là pour répondre. Ne pas retenter ni
contourner ; d'où la collecte par GitHub.
Scraping (autorisé par l'utilisateur) : le relevé complète les chapeaux maigres avec le début de la page,
extrait court car le dépôt est public. Ne jamais y publier d'article entier, ni lire un site écarté ou refusé.
Piège : la recherche remonte vite les courses de la saison précédente, toujours vérifier l'année.

## chercher-des-sources
Quand : à chaque lancement, agent collecteur puis agrégateur.
1. Chercher des sujets connexes aux centres d'intérêt (disciplines voisines, épreuves, technologies,
   expéditions, clubs, laboratoires), en variant d'un jour à l'autre.
2. Préférer la source spécialisée (fédération, organisateur, média de niche, laboratoire, blog d'expert)
   au média généraliste, à fiabilité égale. Un généraliste sert surtout à recouper.
3. Ajouter à sources/flux-rss.md les flux spécialisés trouvés (« À l'essai »), lus par GitHub au
   relevé suivant ; noter chaque essai dans sources/candidats.md.
4. Retirer un flux qui échoue ; un refus va dans « Écartés ».

## varier-les-sujets
Quand : agrégateur (choix) puis rédacteur, à chaque épisode. Lire sources/memoire-sujets.md.
1. Thème du jour : choisi selon l'actualité parmi électronique et maker, espace et astronomie, archéologie,
   santé et biologie, climat et montagne, ingénierie et transports, IA et logiciel libre. Exclure les
   thèmes des deux derniers épisodes. Il reçoit un vrai développement et des sources de niche.
2. Le zoom ne reprend pas la famille des 3 derniers zooms.
3. `## Découverte` (avant « Bonnes nouvelles ») : un sujet inattendu mais proche des goûts, tiré d'un blog
   d'expert, d'un labo, d'une revue spécialisée ou d'un projet libre. Vérifié ou écarté.
4. Au moins 2 sources nouvelles ou peu utilisées par jour ; moins de 60 % de domaines déjà cités la veille
   (scripts/variete.py, chevauchement).
5. Sport : suivre la saison (scripts/variete.py, saison_sportive) ; réduire ce qui a eu une longue place
   la veille, sauf grosse actualité.
6. Mettre à jour sources/memoire-sujets.md (7 lignes maximum).

## liberte-editoriale
Quand : agrégateur (choix) puis rédacteur, à chaque épisode (centres-interet.md, Liberté éditoriale).
1. Choisir les sujets les plus forts dans les centres d'intérêt, quelle que soit leur rubrique ; la
   longueur suit l'importance et la rubrique habituelle peut sauter ou grossir.
2. Matière insuffisante : chercher d'autres sources avant d'écrire (chercher-des-sources), sans demander.
3. Ne pas dépasser le cadre : exclusions, vérification (recouper-verifier) et durée restent obligatoires.

## revoir-les-sources
Quand : étape 2, agent agregateur, à chaque lancement.
1. Juger chaque nouvelle source : fiable, spécialisée, datée, détaillée, à jour, sans politique ni football.
2. Trois jours réussis et utiles : promue dans sa rubrique. Utile mais jeune : reste « À l'essai ».
3. Peu fiable, publicitaire, muette depuis deux semaines ou en échec répété : retirée ; un refus va
   dans « Écartés ».
4. Noter la décision et la raison dans sources/candidats.md.

## lancer-un-workflow
Dans une session Claude, `gh workflow run` échoue (GraphQL indisponible). Utiliser l'API REST :
`gh api -X POST repos/julienjul123/podcast/actions/workflows/<fichier>.yml/dispatches -f ref=main`,
puis `gh api "repos/julienjul123/podcast/actions/workflows/<fichier>.yml/runs?per_page=1"`.
Piège : un commit marqué `[skip ci]` ne déclenche aucun workflow.

## recouper-verifier
Quand : étape 2, agent agregateur.
1. Regrouper les doublons par événement.
2. Chercher une 2e source indépendante (deux reprises de la même dépêche = une seule source).
3. Étiqueter : CONFIRMÉ, SOURCE UNIQUE, CONTESTÉ, ou écarter.
4. Vérifier dates, chiffres et noms sur la page source ; remonter à la source primaire.

## rediger-episode
Quand : étape 3, agent redacteur-en-chef.
Texte fait pour être entendu : phrases courtes, chiffres arrondis, pas de parenthèses ni de sigles
non expliqués. Titres `##` par rubrique, liste des liens sous `## Sources` (non lue à voix haute).

Le style : un journal radio d'information. Posé, précis, vivant par l'écriture et non par l'enthousiasme.
Pas de point d'exclamation, pas d'exclamations (« Énorme. », « Magnifique. »), pas de blagues appuyées.
- Ouverture par la date puis les gros titres : 3 ou 4 annonces courtes. Ne pas nommer le podcast.
- Pour que la voix ne sonne pas plate : paragraphes courts, phrases de longueurs variées, relances brèves.
- Écriture de journaliste : attaque nette, une idée par phrase, attribution précise. Ne pas répéter
  « selon une seule source » : utiliser le conditionnel ou « à confirmer », en variant.
- Lancer les rubriques sans formule scolaire ; pas de tournures identiques d'une rubrique à l'autre.
- Le fait ou le chiffre d'abord, l'explication ensuite. Verbes d'action, présent.
- Phrases nominales et question suivie de sa réponse permises, avec modération.
- Sujet important : des phrases plus longues, qui expliquent et relient les faits.
- Développer quand la compréhension l'exige : dire en une ou deux phrases ce qu'est une épreuve, un
  format de qualification, un terme technique ou pourquoi le résultat compte.
- « Ouverture » est un chapitre du MP3 mais le mot n'est pas prononcé (generer_mp3.py).
- On s'adresse à « vous » dans les conseils. Ne jamais gonfler ni inventer un fait.
- Modèle : episodes/2026-12-14.md.

## plan-de-l-episode
Quand : agrégateur (classement) puis rédacteur, à chaque épisode. Toujours cet ordre, par familles :
1. Ouverture : les gros titres, dans l'ordre où ils seront traités.
2. Sport (environ 40 % de l'épisode, selon la saison : sports d'hiver de novembre à mars, d'été ensuite) :
   ski (biathlon, alpin, fond), handball, autres sports marquants, courses auto, voile, glisse et montagne.
3. Le zoom (pause au milieu de l'épisode).
4. Tech : cyber et IA, numérique et ESN, bricolage et hacking.
5. Sciences : sciences, santé, environnement, espace.
6. Monde : actualité mondiale, économie, défense, aviation.
7. Près de chez vous : La météo, puis En Auvergne.
8. Découverte, bonnes nouvelles, L'agenda du jour, À demain.
- Un titre `##` court par rubrique. Ne pas faire d'allers-retours d'une famille à l'autre.
- À chaque changement de famille, une phrase de transition qui fait le lien (« Des pistes à l'atelier »,
  « On lève maintenant les yeux »), sobre, sans formule répétée d'un jour à l'autre.
- Dans une famille, le plus important d'abord. Une rubrique sans actu solide saute : pas de remplissage.

## zoom-et-agenda
Quand : agrégateur puis rédacteur, à chaque épisode.
- Zoom (`## Le zoom`, environ 450 mots) : le sujet le plus riche du jour, avec contexte, enjeux, points de vue
  et ce qu'il faut suivre. Il faut au moins 2 sources indépendantes. Ne pas le répéter ailleurs.
- Agenda (`## L'agenda du jour`, juste avant la fin) : rencontres et courses du jour, heure de Paris,
  chaîne. Vérifier la date et l'année. Heure ou chaîne non vérifiée : ne pas la donner.

## meteo-et-region
Quand : chaque épisode. La météo vient du relevé (section « Météo », Open-Meteo, modèles Météo-France).
- `## La météo` : la France en 3 ou 4 phrases par grandes zones, puis les Combrailles (températures,
  neige, vent). Donner le jour de l'épisode. Ne pas parler de vigilance météo.
- `## En Auvergne` : actus des Combrailles et du Puy-de-Dôme, même exigences de vérification.
- Citer « Open-Meteo, données Météo-France » dans les Sources.

## bulletin-neige
Quand : épisode de novembre à avril, si le relevé contient « ### Neige » (scripts/meteo.py).
- Rubrique `## Neige`, juste après la météo : Sancy et Lioran d'abord, puis Alpes et Pyrénées.
- La hauteur au sol vient d'un modèle : dire « environ » ou « estimation », jamais « sur les pistes ».
- Ouvertures de stations et pistes : à vérifier par recherche sur le site de la station ; sinon ne rien dire.
- Le vendredi, ajouter la tendance du week-end.
- Stations d'Auvergne : la date d'ouverture se vérifie sur les fiches sancy.com (Super-Besse, Mont-Dore, Chastreix)
  et sur lelioran.com. Une date affichée mais non reconfirmée n'est pas « annulée » : écrire « sous réserve d'enneigement ».

## tendances
Quand : collecte quotidienne. Lemmy donne les sujets qui montent ; un sujet
repéré là doit être confirmé par une source éditoriale avant d'entrer dans l'épisode.
Piège : Reddit a coupé ses flux RSS en novembre 2026 ; Hacker News et Lobsters refusent par robots.txt.
Ne pas les collecter ni contourner.

## relire
Quand : étape 4, agent relecteur, avant publication.
Comparer chaque nom, chiffre, date et résultat du script au dossier ; corriger ou supprimer ce qui ne
s'y trouve pas ; contrôler exclusions, durée et section Sources.
Piège : pour un score de club, vérifier qui reçoit avant d'écrire « à » telle ville (« contre » n'est pas « à »).
Longueur : les agents n'ont pas de terminal, le chef d'orchestre compte les mots hors `## Sources` avant de publier.

## mp3-et-flux
Quand : automatique à chaque push dans episodes/ (.github/workflows/podcast.yml). Compter 3 à 5 min.
- Voix : une seule, edge-tts `fr-FR-DeniseNeural`, débit +5 %, hauteur abaissée de 6 Hz (`GRAVE_EDGE`), avec une intonation qui varie d'un paragraphe à l'autre (`prosodie`). Secours : Piper (français). Normalisation
  ffmpeg à -16 LUFS.
- Piège : ne pas reprendre Qwen3-TTS avec ses voix intégrées (aucune n'est française) : accent anglais
  refusé par l'auditeur. Pour toute nouvelle voix, exiger une voix native française.
- Un chapitre MP3 par titre `##` (visibles dans AntennaPod) : garder des titres courts.
- scripts/publier_flux.py : garde une semaine (7 épisodes), supprime les plus anciens à chaque génération et écrit feed.xml.
- Tests : `python -m pytest -q`.
Piège : sur le serveur GitHub, un dépôt apt annexe peut répondre 403 ; ne pas faire échouer
l'installation de ffmpeg sur `apt-get update`.
Piège : l'installation de ffmpeg peut rester bloquée (dépôt de paquets lent). L'étape a une limite
de temps et un nouvel essai ; si un run dépasse 10 min, l'annuler et le relancer.
Piège : ne pas utiliser upload-artifact, le quota de stockage du compte GitHub est plein.
Piège : en local chez Claude, edge-tts est refusé par le réseau (403) ; et sherpa-onnx ne sait pas
lire la voix Piper, utiliser piper-tts.

## activer-le-flux (à faire une fois)
GitHub, Settings, Pages : Deploy from a branch, `gh-pages`, dossier racine.
Dépôt privé : Pages exige un abonnement GitHub payant ; sinon rendre le dépôt public.
Puis ajouter `https://julienjul123.github.io/podcast/feed.xml` dans AntennaPod.

## nettoyer-un-depot-avant-publication
Quand : un dépôt devient public et son historique contient des choses à retirer.
1. Sauvegarder (`git bundle create ... --all`), corriger les fichiers.
2. `git checkout --orphan propre`, un seul commit, `git branch -M main`, `git push -f`.
3. Vérifier les autres branches, les auteurs des commits et les messages.
Piège : GitHub garde les anciens commits accessibles par leur identifiant (et la liste des runs
Actions les affiche). Pour une purge complète : supprimer puis recréer le dépôt, ou demander au support.

## comparer-des-voix
Quand : chercher une meilleure voix. Modifier essais/texte.txt ou essais/essai_voix.py et pousser :
le workflow essai-voix.yml publie les extraits sur la branche `essais-voix`.

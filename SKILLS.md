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
Piège : la recherche remonte vite les courses de la saison précédente, toujours vérifier l'année.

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

Le style : une matinale de radio qui a de l'allure, pas un exposé.
- Ouvrir chaque sujet par le fait le plus fort ou une image, pas par « Passons à » ni « En économie ».
- Alterner phrases très courtes et phrases plus longues ; verbes d'action, présent.
- Des transitions qui rebondissent d'un sujet à l'autre, une pointe d'humour quand le sujet s'y prête
  (jamais sur un drame, un mort ou un blessé).
- Bannir « à noter », « il faut savoir que », « pour toi ça veut dire quoi » répété, les listes de résultats.
- Le punch vient du rythme et du choix, jamais d'un fait gonflé ou inventé.

Écrire comme un journal radio professionnel (modèle : episodes/2026-12-14.md) :
- Ouverture par les gros titres : 3 ou 4 annonces très courtes.
- Un lancement par sujet, qui claque : « Alerte rouge chez Microsoft ! », « BP tourne le dos à la mer du Nord. »
- Phrases nominales permises : « Côté dames, direction Beaver Creek. » ; question puis réponse : « La cause ? Inconnue. »
- Le chiffre ou le résultat d'abord, l'explication ensuite.
- Sujet important : on a le droit à des phrases plus longues, qui expliquent et relient les faits ;
  les formules courtes restent pour les lancements et les brèves.
- On s'adresse à « vous » dans les conseils, comme à l'antenne.

## zoom-et-agenda
Quand : agrégateur puis rédacteur, à chaque épisode.
- Zoom (`## Le zoom`, environ 450 mots) : le sujet le plus riche du jour, avec contexte, enjeux, points de vue
  et ce qu'il faut suivre. Il faut au moins 2 sources indépendantes. Ne pas le répéter ailleurs.
- Agenda (`## L'agenda du jour`, juste avant la fin) : rencontres et courses du jour, heure de Paris,
  chaîne. Vérifier la date et l'année. Heure ou chaîne non vérifiée : ne pas la donner.

## relire
Quand : étape 4, agent relecteur, avant publication.
Comparer chaque nom, chiffre, date et résultat du script au dossier ; corriger ou supprimer ce qui ne
s'y trouve pas ; contrôler exclusions, durée et section Sources.

## mp3-et-flux
Quand : automatique à chaque push dans episodes/ (.github/workflows/podcast.yml).
- scripts/generer_mp3.py : edge-tts (fr-FR-HenriNeural), secours Piper (fr_FR-siwis-medium,
  modèle téléchargé par le serveur GitHub, données CC-BY 4.0), normalisation ffmpeg à -16 LUFS.
- Un chapitre MP3 par titre `##` (visibles dans AntennaPod) : garder des titres courts.
- scripts/publier_flux.py : garde 14 épisodes et écrit feed.xml.
- Tests : `python -m pytest -q`.
Piège : sur le serveur GitHub, un dépôt apt annexe peut répondre 403 ; ne pas faire échouer
l'installation de ffmpeg sur `apt-get update`.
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

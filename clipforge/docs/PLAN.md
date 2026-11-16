# clipforge : plan

Outil personnel de montage automatique. V1 : enregistrement de stream + chat
→ moments forts → clips verticaux 9:16 sous-titrés. Pas de publication
automatique.

## Décisions prises

- Python géré par uv ; modèles de données Pydantic ; config TOML.
- Source : enregistrement OBS 60 ips, 4 pistes audio (1 micro, 2 bureau/jeu,
  3 Discord, 4 Spotify), correspondance modifiable dans le profil.
- Face cam incrustée dans l'image : recadrage selon une disposition nommée par
  jeu (`layouts` dans le profil), choisie à la création du projet.
- Langues : français et anglais mélangés.
- Moteur Claude par défaut : abonnement via Claude Code (`claude -p`) ;
  passage à l'API en changeant `claude.backend` dans le profil.
- Accroche : texte incrusté ET ouverture à froid, au choix par clip.
- Interface V1 : NiceGUI.
- Une timeline JSON par clip est la source de vérité ; le rendu ffmpeg et
  l'export vers Premiere/DaVinci en découlent.

## Export Premiere Pro / DaVinci Resolve

Prévu dès le modèle de timeline, livré en fin de V1 (étape 9) :

- timeline → OpenTimelineIO → FCP7 XML (Premiere) et FCPXML/OTIO (Resolve) ;
- ce qui passe : coupes, média source référencé à son emplacement d'origine,
  les 4 pistes audio séparées, sous-titres en SRT à côté ;
- ce qui passe partiellement : recadrage et position face cam/gameplay
  (à vérifier logiciel par logiciel) ;
- ce qui ne passe pas : le style mot par mot des sous-titres et les
  animations (propres à chaque logiciel), fournis en option sous forme de
  vidéo avec transparence à superposer.

## Étapes

| # | Étape | État |
|---|---|---|
| 0 | Squelette, profil, 4 dossiers de stockage, espace libre, disque absent | fait |
| 1 | Analyse de la source (ffprobe), projet, schéma de timeline | |
| 2 | Extraction micro + transcription faster-whisper (mots, confiance, cache) | |
| 3 | Moteur Claude (2 backends, cache, JSON validé, estimation de coût) | |
| 4 | Chat de la VOD et alignement | |
| 5 | Détection des moments forts → candidats | |
| 6 | Correction des sous-titres, dictionnaire de remplacements | |
| 7 | Rendu 9:16, sous-titres ASS, accroche, préréglage TikTok, NVENC | |
| 8 | Interface V1 | |
| 9 | Retours, nettoyage, déplacement, export/import du profil, export OTIO | |
| 10 | Mode VOD (séparation voix facultative), PyInstaller + Inno Setup | |

## À vérifier au moment de l'étape concernée

- Licence et état de TwitchDownloader (étape 4).
- Outil de séparation voix/jeu encore maintenu (étape 10).
- Specs actuelles TikTok / Shorts / Reels (étape 7).

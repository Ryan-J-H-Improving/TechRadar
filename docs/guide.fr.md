# Guide de TechRadar

[TechRadar](../README.md) / [简体中文](guide.md) · [English](guide.en.md) · [日本語](guide.ja.md) · [한국어](guide.ko.md) · [Español](guide.es.md) · **Français**

[Traitement des données](#traitement-des-données) · [Diagramme ER logique](#diagramme-er-logique)

TechRadar rassemble les nouveautés de sept sources publiques dans une page locale. La sélection du jour et la galerie de démonstrations fonctionnent sans compte, sans serveur à installer et sans clé API.

## Première utilisation

```bash
git clone https://github.com/Ryan-J-H-Improving/TechRadar.git
cd TechRadar
python radar.py
```

Utilisez Python 3.10 ou une version ultérieure. Lancez les commandes à la racine du dépôt. Sous macOS ou Linux, remplacez au besoin `python` par `python3`. Sous Windows, vous pouvez aussi décompresser le ZIP et double-cliquer sur `refresh.cmd`. Le script cherche d’abord le Python fourni avec Codex, puis celui du PATH.

La première collecte nécessite une connexion Internet. Ouvrez **`daily/index.html`** dans un navigateur et rechargez l’onglet après chaque mise à jour. Le tableau de bord est en chinois simplifié. Les titres et extraits restent dans leur langue d’origine, sauf si vous activez les résumés en chinois.

| Menu | Utilisation |
| --- | --- |
| 今日精选 · Sélection du jour | Cliquez sur un titre pour lire l’extrait, voir le détail du score et essayer un exercice. Appuyez sur `/` pour rechercher. |
| 项目发现 · Projets | Filtrez par type de média ou triez par étoiles ou date du dernier envoi de code. Cliquez sur la description pour la déplier. |
| 我的收藏 · Favoris | Enregistrez une fiche avec 收藏, puis exportez vos favoris en Markdown avec 导出收藏. |
| 未读精选 · À lire | Cliquez sur 标为已读 pour marquer une fiche comme lue. La galerie ne compte pas dans la progression du jour. |

## Comment la sélection est établie

TechRadar lit jusqu’à 80 entrées par flux RSS pour OpenAI, Google AI, Hugging Face Blog, GitHub Changelog et arXiv cs.AI. Il récupère aussi les 30 dépôts GitHub les plus récemment mis à jour portant le thème `ai-agent` et comptant plus de 50 étoiles, ainsi que les 30 modèles en tête des tendances de Hugging Face. L’ancienneté se calcule depuis le dernier envoi de code ou la création du modèle.

Une publication du jour obtient 30 points. Elle perd un point par jour et gagne 10 points pour chaque thème distinct qui vous intéresse. Une publication de deux jours correspondant à deux thèmes obtient **28 + 20 = 48 points**. Sans date, le score de fraîcheur est nul. Les entrées de plus de 30 jours sont écartées. Les dates sont comparées en UTC.

Les doublons sont repérés par le titre ou l’URL sans paramètres de requête. La sélection privilégie des sources différentes et retient au plus quatre éléments d’une même source. Les étoiles et les démos ne rapportent aucun point. Vérifiez les résultats préliminaires et les affirmations des auteurs dans la publication originale.

## Galerie de projets

Après la sélection, TechRadar recherche vidéos, GIF, images et liens de démonstration dans les README et les fiches de modèles. Pour la galerie, il écarte les dépôts déjà retenus et en examine au plus 16 autres, un par propriétaire. Il privilégie les aperçus intégrés, les contenus animés, les essais en ligne et la diversité des formats. Les étoiles départagent les ex æquo.

Le lecteur utilise la bibliothèque standard de Python et n’exécute pas le code des dépôts. L’ouverture de la galerie ou d’un aperçu peut contacter des hébergeurs externes. Une image peut représenter un schéma et un lien peut expirer. Consultez la source et la licence avant de réutiliser un contenu.

Si l’URL et la date du projet sont identiques, une actualisation ordinaire peut réutiliser le résultat pendant six heures. En cas d’échec, les médias précédents peuvent être affichés. La rubrique 采集与筛选 indique le nombre de documents examinés, réutilisés ou indisponibles.

| Commande | Résultat |
| --- | --- |
| `python radar.py --render-only` | Reconstruit la page HTML hors ligne à partir du JSON existant. |
| `python radar.py --demos-only` | Relit les documents des projets de cette édition sans modifier les archives. |
| `python radar.py --discover-only` | Renouvelle la galerie GitHub sans modifier la sélection. |

## Thèmes et résumés

```bash
python radar.py --topics 智能体 数据工程 部署推理 --keep 30
```

Les trois premières lignes du tableau correspondent aux thèmes par défaut. Gardez les intitulés chinois dans les commandes. Pour modifier durablement votre sélection, changez `DEFAULT` dans `radar.py`.

| Valeur à saisir | Thème |
| --- | --- |
| `智能体` | Agents |
| `数据工程` | Ingénierie des données |
| `模型评测` | Évaluation des modèles |
| `部署推理` | Déploiement et inférence |
| `多模态` | Systèmes multimodaux |

```bash
python radar.py --model MODEL_NAME
```

Pour résumer chaque fiche en une phrase en chinois, lancez Ollama en local et remplacez `MODEL_NAME` par le nom d’un modèle installé qui prend en charge le chinois. Les scripts Windows lisent aussi `TECHRADAR_MODEL`. Seuls les titres et extraits restant à résumer sont transmis à `127.0.0.1:11434`. Une entrée inchangée peut conserver son résumé précédent. En cas d’échec d’Ollama, le texte original reste disponible. Le fichier `local.json`, s’il existe, est prioritaire.

## Analyser une fiche

Dans **Assistant d’analyse**, choisissez le service et la langue. Le premier choix du navigateur sert de valeur par défaut. Les commandes et les consignes d’analyse existent en neuf langues. Pour les autres, le modèle de question en anglais demande une réponse dans la langue préférée. Ce réglage concerne uniquement l’analyse à la demande.

Par défaut, **Analyser** copie la question. Vous pouvez aussi préparer un brouillon dans Codex ou saisir une URL HTTPS de confiance contenant `{prompt}`. Le service reçoit le titre, le lien et les consignes. Ne placez aucun secret dans l’URL. L’envoi automatique dépend du service.

### Mode automatique sous Windows

Connectez-vous à l’application de bureau Codex. Vérifiez que `codex.exe` figure dans le PATH et accepte `exec --web-search live`. Après la première collecte, lancez les commandes suivantes.

```powershell
python interest.py --install
python radar.py --render-only
```

Ouvrez le fichier HTML local et autorisez le navigateur à lancer `techradar-explain`. La session en lecture seule consomme une partie de votre quota Codex. Si elle ne démarre pas, réessayez après environ 20 secondes. Pendant **Analyse en cours**, les demandes en double pour la même fiche sont bloquées. Vous pouvez fermer la page. La conversation s’ouvre après la fin de l’analyse et l’arrêt du processus en ligne de commande. En cas d’échec ou après le délai de 15 minutes, vous pouvez réessayer. Si la fenêtre ne s’ouvre pas, cliquez sur **Voir l’analyse**.

Avant de déplacer l’installation, lancez `python interest.py --uninstall` dans l’ancien dossier et régénérez la page. Conservez `analysis_i18n.json` à côté de `interest.py`.

## Traitement des données

Le vert indique la sélection du jour. Le bleu représente la galerie, alimentée par les mêmes dépôts GitHub. Seul un clic sur **Analyser** prépare la demande pour la fiche choisie. Par défaut, la question est copiée.

```mermaid
flowchart TD
    A["Interroger 7 sources en parallèle"] --> B["Noter et dédoublonner"]
    B -->|"Aucun résultat valide"| C["Conserver l’édition précédente"]
    B --> D["Jusqu’à 5 éléments retenus"]
    A -->|"Dépôts GitHub"| E["Exclure la sélection, un dépôt par propriétaire"]
    D --> E
    E --> F["Lire jusqu’à 16 README"]
    F --> G["Jusqu’à 6 projets avec démos"]
    D --> H["Joindre les démos et les résumés chinois facultatifs"]
    H --> I["Générer l’édition locale"]
    G --> I
    I -.->|"Sur demande"| J["Analyser un élément"]
    classDef picks fill:#def7f0,stroke:#0d8469,color:#093c34
    classDef shelf fill:#e2eeff,stroke:#527fbb,color:#153c6c
    classDef output fill:#103448,stroke:#103448,color:#ffffff
    class D,H picks
    class E,F,G shelf
    class I output
```

## Diagramme ER logique

Le schéma décrit un navigateur et une installation. `PK` désigne un identifiant logique et `FK` une référence. Les deux traits signifient « exactement un », le cercle indique une relation facultative et la fourche indique plusieurs éléments possibles. Les entrées et les médias sont intégrés à des tableaux JSON. Aucune base de données à installer.

```mermaid
erDiagram
    EDITION["Édition"] {
        date day
        string time
    }
    ENTRY["Entrée"] {
        string url FK
        string source
        string title
    }
    RESOURCE["Ressource"] {
        string url PK
    }
    MEDIA["Média"] {
        string kind
        string url
        boolean inline
    }
    READING["État de lecture"] {
        string url PK, FK
        object saved
        boolean read
    }
    LOCAL_KEY["Clé locale"] {
        string key PK
        string url FK
    }
    CHAT["Conversation"] {
        string key PK, FK
        string language PK
        string id
    }
    STATUS["Dernier état"] {
        string key PK, FK
        string phase
        string language
        array ready
    }
    EDITION ||--|{ ENTRY : "contient"
    RESOURCE ||--o{ ENTRY : "figure comme"
    ENTRY ||--o{ MEDIA : "comporte"
    RESOURCE ||--o| READING : "conserve"
    RESOURCE ||--o| LOCAL_KEY : "peut recevoir"
    LOCAL_KEY ||--o{ CHAT : "classe par langue"
    LOCAL_KEY ||--o| STATUS : "indique"
```

| Emplacement | Données et relations |
| --- | --- |
| `daily/latest.json` | Chaque édition comprend 1 à 5 éléments dans `rows` et 0 à 6 projets dans `projects`. Chaque entrée peut avoir 5 éléments dans `demos`. `url` pointe vers la source et `demos[].url` vers le média. |
| `localStorage` · `techradar.v1` | `saved[url]` conserve la fiche au moment de l’ajout aux favoris. `read[url]` indique séparément si elle a été lue. Ces états peuvent persister entre les éditions. |
| `.interest/items.json` | Avec l’assistant local, une clé aléatoire `key` renvoie au titre et à l’URL source. Une même URL conserve sa clé. |
| `.interest/<key>.json` · `<key>.status.js` | `sessions[langue]` contient l’identifiant de la conversation terminée. Le fichier d’état indique la phase, la langue, l’heure et les langues disponibles. Il ne contient ni texte ni identifiant de conversation. |

Un projet de la galerie d’hier peut entrer dans la sélection du jour. Le favori reste associé à son URL. On peut rouvrir une analyse en japonais et demander une conversation distincte en français.

## Fichiers, planification et dépannage

- Une actualisation complète remplace `daily/index.html` et `daily/latest.json` et écrit une note Markdown datée dans `daily/archive/`. La durée de conservation est de 30 jours par défaut. Avec `--keep 0`, toutes les notes sont conservées. Exportez les favoris avant de changer de navigateur ou de dossier.
- Dans PowerShell, `.\install-startup.ps1` programme `TechRadar-DailyEdge` à 8 h, heure locale. Une exécution manquée peut être rattrapée avant midi. Edge s’ouvre au plus une fois par matinée. Pour arrêter la tâche, désactivez-la dans le Planificateur de tâches.
- Sur GitHub, **Actions → Daily TechRadar → Run workflow** produit une édition sans modèle téléchargeable pendant sept jours. La planification est désactivée par défaut. Dans votre propre dépôt, décommentez les deux lignes de planification dans `.github/workflows/daily.yml` pour un lancement quotidien à 21 h 15 UTC.
- Dans 采集与筛选, 本期无更新 indique un flux valide mais vide. 获取失败 signale une erreur de téléchargement ou de lecture. Si certaines sources manquent, le programme peut reprendre des éléments sélectionnés datant de trois jours au plus. Si aucune source ne fournit de résultat utilisable, l’édition précédente est conservée.
- Gardez `daily/`, `.interest/`, `local.json` et vos identifiants privés. Le HTML généré peut contenir des clés permettant de démarrer une analyse locale. Les fichiers produits par un workflow public peuvent être accessibles à des tiers. Lancez `python -m unittest -v` pour tester hors ligne.

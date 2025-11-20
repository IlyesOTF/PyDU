import argparse
import sys
import os
import json
import webbrowser
from pathlib import Path

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Treemap PyDU</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    
    <style>
        //TROUVER UN FRAMEWORK CSS LEGER
        body {
            margin: 0;
            font-family: Arial, sans-serif;
        }
    </style>
</head>

<body>
    <script>
        // ZONE D'INJECTION DES DONNEES
        const data = __DONNEES_JSON__;
    </script>
</body>
</html>"""

# Algorithme de recherche (récursif)
def parcoursDir(path: Path):
    node = { "name": path.name, "value": 0 }
    try:
        if path.is_file():
            node["value"] = path.stat().st_size  

        elif path.is_dir():
            children = []
            total_size = 0

            for element in path.iterdir():
                child_node = parcoursDir(element)
                children.append(child_node)
                total_size += child_node["value"]
            node["children"] = children
            node["value"] = total_size

    except PermissionError:
        pass

    except Exception as e:
        print(f"Erreur : {e}", file=sys.stderr)

    return node

# Main
def main():
    parser = argparse.ArgumentParser(description="PyDU - Analyseur d'encombrement disque")
    parser.add_argument("path", nargs='?', default=".", help="Dossier à analyser")
    args = parser.parse_args()
    
    target_path = Path(args.path)
    if not target_path.exists():
        print("ERREUR : Chemin introuvable")
        return

    print(f"Analyse de {target_path.absolute()}...")

    tree_data = parcoursDir(target_path)
    
    json_str = json.dumps(tree_data, ensure_ascii=False)

    # Injection JSON dans le HTML
    final_html = HTML_TEMPLATE.replace("__DONNEES_JSON__", json_str)

    output_file = "rapport_pydu.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(final_html)

    print(f"Rapport généré : {output_file}")

    print("Ouverture du navigateur en cours...")
    webbrowser.open('file://' + os.path.realpath(output_file))

if __name__ == "__main__":
    main()
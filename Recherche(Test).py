import argparse
import sys
from pathlib import Path
import json

def convertiseur(size, index=0):
    units = ["o", "Ko", "Mo", "Go", "To"]
    if size < 1024 or index == len(units) - 1:
        return f"{size} {units[index]}"   
    else:
        return convertiseur(size / 1024, index + 1)


def parcoursDir(path: Path):
    
    node = {
        "name": path.name,
        "value": 0 
    }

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
        print(f"Permission refusée : {path}", file=sys.stderr)
        pass
    except Exception as e:
        print(f"Erreur sur {path}: {e}", file=sys.stderr)

    return node

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path")

    args = parser.parse_args()
    path = Path(args.path)

    if not path.exists():
        print(f"Le chemin '{path}' n'existe pas.")
        return
    
    tree_data = parcoursDir(path)

    print(json.dumps(tree_data, indent=4, ensure_ascii=False))
    
    #Création de notre fichier JSON, on met ce que renvoie notre fonction dans le dossier

    """ output_filename = f"{path.name}.json" #nom du fichier JSON
    
    try:
        with open(output_filename, "w", encoding="utf-8") as json_file:
            json.dump(tree_data, json_file, indent=4, ensure_ascii=False)
    except Exception as e :
        print(f"Il y a une erreur : {e}", file=sys.stderr) *//"""


if __name__ == "__main__":
    main()
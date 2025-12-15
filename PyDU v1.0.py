import argparse
import sys
import os
import json
import webbrowser
from pathlib import Path

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr" data-theme="dark">
<head>
    <meta charset="utf-8">
    <title>PyDU</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@1/css/pico.min.css">
    <script src="https://d3js.org/d3.v7.min.js"></script>
    
    <style>body,html{height:100%;margin:0;padding:0;overflow:hidden;background-color:#0f0f0f;display:flex;flex-direction:column}header{height:15%;min-height:80px;padding:0 20px;border-bottom:1px solid #333;background-color:#181818;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;box-sizing:border-box}h4{margin:0;font-size:1.2rem;margin-bottom:10px;padding-inline:20px}.path-crumb{color:#888;font-weight:bold;font-family:monospace}.controls{display:flex;width:100%;justify-content:space-between;flex-direction:row-reverse;align-items:center;padding-inline:20px}#chart{height:85%;width:100%;position:relative;background-color:#111}.node{position:absolute;box-sizing:border-box;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-family:sans-serif;font-size:11px;color:white;border-radius:6px;transition:transform 0.1s;box-shadow:0 4px 6px rgba(0,0,0,0.3)}.is-folder{border:2px solid #e0c060;background:rgba(255,255,255,0.05);cursor:pointer;z-index:5}.is-folder:hover{z-index:10;filter:brightness(1.2);border-color:#fff;transform:scale(0.99)}.is-folder::before{content:"📁";font-size:24px;display:block;margin-bottom:5px}.is-file{border:1px solid rgba(255,255,255,0.1);z-index:1}.is-file:hover{z-index:10;filter:brightness(1.1);border:1px solid white}.is-file::before{content:"📄";font-size:14px;opacity:0.6;margin-bottom:2px}#btn-back{padding:5px 20px;font-size:0.9rem;width:auto}.btn-hidden{color:#ccc;pointer-events:none;cursor:default}#copy-notification{position:fixed;top:20px;right:20px;background-color:#28a745;color:white;padding:15px 25px;border-radius:8px;box-shadow:0 4px 12px rgba(0,0,0,0.3);font-size:14px;opacity:0;transition:opacity 0.3s;z-index:1000;pointer-events:none}#copy-notification.show{opacity:1}.is-file{cursor:pointer}</style>
</head>
<body>
    <header>
        <h4><span id="path-display" class="path-crumb">Racine</span></h4>
        
        <div class="controls">
            <div style="display: flex; flex-direction: column; align-items: flex-start; gap: 3px;">
                <small id="info" style="color:#888;">Chargement...</small>
                <small id="count-info" style="color:#aaa; font-size: 0.85em;"></small>
            </div>
            <button id="btn-back" class="outline contrast">Retour</button>
        </div>
    </header>

    <div id="chart"></div>
    <div id="copy-notification">📋 Chemin copié !</div>

    <script>
        const rawData = __DONNEES_JSON__;
        const color = d3.scaleOrdinal(d3.schemeTableau10);
        let historyStack = [];

        // Outil de formatage
        function formatBytes(bytes) {
            if (bytes === 0) return '0 o';
            const k = 1024;
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + ['o', 'Ko', 'Mo', 'Go', 'To'][i];
        }

        function draw(source) {
            // CALCUL EXACT DE LA TAILLE DISPO
            const chartDiv = document.getElementById('chart');
            const width = chartDiv.clientWidth;
            const height = chartDiv.clientHeight;

            // MaJ UI
            //document.getElementById('btn-back').style.visibility = (historyStack.length > 0) ? 'visible' : 'hidden';
            document.getElementById('btn-back').className = (historyStack.length > 0) ? 'btn-visible' : 'btn-hidden';
            document.getElementById('path-display').innerText = source.name === "." ? "Racine du disque" : source.name;
            
            // Reset graphique
            d3.select("#chart").html(""); 

            // 1. Hiérarchie D3
            const root = d3.hierarchy(source)
                .sum(d => (d.children && d.children.length > 0) ? 0 : d.value)
                .sort((a, b) => b.value - a.value);

            // Compter les fichiers et dossiers
            let fileCount = 0;
            let folderCount = 0;
            if (root.children) {
                root.children.forEach(child => {
                    if (child.data.children) {
                        folderCount++;
                    } else {
                        fileCount++;
                    }
                });
            }

            d3.select("#info").text("Taille totale affichée : " + formatBytes(root.value));
            d3.select("#count-info").text(`📁 ${folderCount} dossier${folderCount > 1 ? 's' : ''} • 📄 ${fileCount} fichier${fileCount > 1 ? 's' : ''}`);

            // 2. Calcul Treemap
            d3.treemap()
                .size([width, height])
                .padding(4) // Espace entre les blocs
                .round(true)(root);

            // 3. Dessin des blocs (DIVs absolus)
            const nodes = d3.select("#chart").selectAll(".node")
                .data(root.children || [])
                .enter().append("div")
                .attr("class", d => "node " + ((d.data.children) ? "is-folder" : "is-file"))
                // Positionnement pixel-perfect
                .style("left", d => d.x0 + "px")
                .style("top", d => d.y0 + "px")
                .style("width", d => Math.max(0, d.x1 - d.x0) + "px")
                .style("height", d => Math.max(0, d.y1 - d.y0) + "px")
                // Couleurs
                .style("background-color", d => d.data.children ? "#2a2a2a" : color(d.data.name))
                .attr("title", d => d.data.name + "\\n" + formatBytes(d.value));

            // 4. Texte intelligent
            nodes.each(function(d) {
                // On affiche le texte uniquement si assez d'espace (>50px large, >40px haut)
                if ((d.x1 - d.x0) > 50 && (d.y1 - d.y0) > 40) {
                    const container = d3.select(this);
                    
                    container.append("div")
                        .text(d.data.name)
                        .style("font-weight","bold")
                        .style("width","90%")
                        .style("overflow","hidden")
                        .style("text-overflow","ellipsis")
                        .style("white-space","nowrap");
                    
                    container.append("div")
                        .text(formatBytes(d.value))
                        .style("opacity","0.7")
                        .style("font-size","10px");
                }
            });

            // 5. Clic pour zoomer sur les dossiers
            nodes.filter(".is-folder").on("click", function(e, d) {
                historyStack.push(source);
                draw(d.data);
            });

            // 6. Clic pour copier le chemin (fichiers)
            nodes.filter(".is-file").on("click", function(e, d) {
                const filePath = d.data.path;
                
                // Copie dans le presse-papier
                navigator.clipboard.writeText(filePath).then(() => {
                    // Afficher la notification
                    const notification = document.getElementById('copy-notification');
                    notification.classList.add('show');
                    
                    // Masquer notif apres 2 secondes
                    setTimeout(() => {
                        notification.classList.remove('show');
                    }, 2000);
                }).catch(err => {
                    console.error('Erreur lors de la copie :', err);
                    alert('Impossible de copier le chemin : ' + filePath);
                });
            });
        }

        // Bouton retour
        document.getElementById('btn-back').addEventListener('click', () => {
            if (historyStack.length > 0) draw(historyStack.pop());
        });

        // Initialisation
        if(rawData) {
            draw(rawData);
            // Redessiner si la fenêtre change de taille
            window.addEventListener('resize', () => {
                // Petit délai pour laisser le temps au navigateur de recalculer les 15%
                setTimeout(() => draw(historyStack.length > 0 ? historyStack[historyStack.length-1] : rawData), 100);
            });
        } else {
            document.body.innerHTML = "<h2 style='color:white;text-align:center;margin-top:20%;'>Erreur : Pas de données JSON injectées.</h2>";
        }
    </script>
</body>
</html>
"""


def parcoursDir(path: Path) -> dict:
    node = {
        "name": path.name,
        "value": 0,
        "path": str(path.resolve())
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
        pass

    except Exception as e:
        print(f"Erreur : {e}", file=sys.stderr)

    return node


def main():
    parser = argparse.ArgumentParser(description="PyDU - Analyseur d'encombrement disque")
    parser.add_argument("path", nargs="?", default=".", help="Dossier à analyser")
    args = parser.parse_args()

    target_path = Path(args.path)

    if not target_path.exists():
        print("ERREUR : Chemin introuvable", file=sys.stderr)
        return

    print(f"Analyse de {target_path.resolve()}...")

    tree_data = parcoursDir(target_path)

    json_str = json.dumps(tree_data, ensure_ascii=False)

    final_html = HTML_TEMPLATE.replace("__DONNEES_JSON__", json_str)

    output_file = "rapport_pydu.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(final_html)

    print(f"Rapport final : {output_file}")
    print("Navigateur ouvert")

    webbrowser.open("file://" + os.path.realpath(output_file))


if __name__ == "__main__":
    main()
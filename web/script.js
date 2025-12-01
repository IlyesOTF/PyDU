const rawData = __DONNEES_JSON__;

const color = d3.scaleOrdinal(d3.schemeTableau10);
let historyStack = [];

// Outil de conversion
function formatBytes(bytes) {
    if (bytes === 0) return '0 o';
    const k = 1024;
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + ['o', 'Ko', 'Mo', 'Go', 'To'][i];
}

function draw(source) {
    // Calcul taille dispo
    const chartDiv = document.getElementById('chart');
    if (!chartDiv) return;

    const width = chartDiv.clientWidth;
    const height = chartDiv.clientHeight;

    // MaJ UI
    const btnBack = document.getElementById('btn-back');
    btnBack.className = (historyStack.length > 0) ? 'btn-visible outline contrast' : 'btn-hidden outline contrast';
    
    document.getElementById('path-display').innerText = source.name === "." ? "Racine du disque" : source.name;
    
    // Reset graphique
    d3.select("#chart").html(""); 

    // 1. Hiérarchie D3
    const root = d3.hierarchy(source)
        .sum(d => (d.children && d.children.length > 0) ? 0 : d.value)
        .sort((a, b) => b.value - a.value);

    d3.select("#info").text("Taille totale affichée : " + formatBytes(root.value));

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
        // Positionnement exact
        .style("left", d => d.x0 + "px")
        .style("top", d => d.y0 + "px")
        .style("width", d => Math.max(0, d.x1 - d.x0) + "px")
        .style("height", d => Math.max(0, d.y1 - d.y0) + "px")
        // Couleurs
        .style("background-color", d => d.data.children ? "#2a2a2a" : color(d.data.name))
        .attr("title", d => d.data.name + "\n" + formatBytes(d.value));

    // 4. Ajout Texte intelligent
    nodes.each(function(d) {
        // Affiche le texte uniquement si assez de place (>50px large et >40px long)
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

    // 5. Clic pour zoomer
    nodes.filter(".is-folder").on("click", function(e, d) {
        historyStack.push(source);
        draw(d.data);
    });
}

// Bouton retour
document.getElementById('btn-back').addEventListener('click', () => {
    if (historyStack.length > 0) draw(historyStack.pop());
});

// Initialisation
try {
    if(typeof rawData !== 'undefined' && rawData) {
        draw(rawData);
        // Redessiner si la fenêtre change de taille
        window.addEventListener('resize', () => {
            setTimeout(() => draw(historyStack.length > 0 ? historyStack[historyStack.length-1] : rawData), 100);
        });
    } else {
        throw new Error("No Data");
    }
} catch (e) {
    document.body.innerHTML = "<h2 style='color:white;text-align:center;margin-top:20%;'>Erreur : Données JSON non trouvées ou placeholder non remplacé.</h2>";
    console.error(e);
}
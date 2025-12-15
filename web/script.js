const rawData = __DONNEES_JSON__;
const color = d3.scaleOrdinal(d3.schemeTableau10);
let historyStack = [];

function formatBytes(bytes) {
    if (bytes === 0) return '0 o';
    const k = 1024;
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + ['o', 'Ko', 'Mo', 'Go', 'To'][i];
}

function draw(source) {
    const chartDiv = document.getElementById('chart');
    const width = chartDiv.clientWidth;
    const height = chartDiv.clientHeight;

    document.getElementById('btn-back').className = (historyStack.length > 0) ? 'btn-visible' : 'btn-hidden';
    document.getElementById('path-display').innerText = source.name === "." ? "Racine du disque" : source.name;
    
    d3.select("#chart").html(""); 

    const root = d3.hierarchy(source)
        .sum(d => (d.children && d.children.length > 0) ? 0 : d.value)
        .sort((a, b) => b.value - a.value);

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

    d3.treemap()
        .size([width, height])
        .padding(4) 
        .round(true)(root);

    const nodes = d3.select("#chart").selectAll(".node")
        .data(root.children || [])
        .enter().append("div")
        .attr("class", d => "node " + ((d.data.children) ? "is-folder" : "is-file"))
        .style("left", d => d.x0 + "px")
        .style("top", d => d.y0 + "px")
        .style("width", d => Math.max(0, d.x1 - d.x0) + "px")
        .style("height", d => Math.max(0, d.y1 - d.y0) + "px")
        .style("background-color", d => d.data.children ? "#2a2a2a" : color(d.data.name))
        .attr("title", d => d.data.name + "\\n" + formatBytes(d.value));

    nodes.each(function(d) {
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

    nodes.filter(".is-folder").on("click", function(e, d) {
        historyStack.push(source);
        draw(d.data);
    });

    nodes.filter(".is-file").on("click", function(e, d) {
        const filePath = d.data.path;
        
        navigator.clipboard.writeText(filePath).then(() => {
            const notification = document.getElementById('copy-notification');
            notification.classList.add('show');
            
            setTimeout(() => {
                notification.classList.remove('show');
            }, 2000);
        }).catch(err => {
            console.error('Erreur lors de la copie :', err);
            alert('Impossible de copier le chemin : ' + filePath);
        });
    });
}

document.getElementById('btn-back').addEventListener('click', () => {
    if (historyStack.length > 0) draw(historyStack.pop());
});

if(rawData) {
    draw(rawData);
    window.addEventListener('resize', () => {
        setTimeout(() => draw(historyStack.length > 0 ? historyStack[historyStack.length-1] : rawData), 100);
    });
} else {
    document.body.innerHTML = "<h2 style='color:white;text-align:center;margin-top:20%;'>Erreur : Pas de données JSON injectées.</h2>";
}
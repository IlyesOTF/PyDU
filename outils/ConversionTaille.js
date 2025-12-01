//On utilise cette fonction en JS pour convertir notre taille de fichier/dossier

function formatBytes(bytes) {
    if (bytes === 0) return '0 o';
    const k = 1024;
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + ['o', 'Ko', 'Mo', 'Go', 'To'][i];
}
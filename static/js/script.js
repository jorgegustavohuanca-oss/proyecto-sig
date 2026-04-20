// Inicialización del mapa centrado en La Paz (Coordenadas del PDF)
const mapa = L.map("mapa").setView([-16.4897, -68.1193], 13);

// Capa base de OpenStreetMap
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap contributors"
}).addTo(mapa);

// Arreglo para almacenar coordenadas capturadas en memoria
let coordenadasCapturadas = [];

// Escucha de clicks en el mapa
mapa.on("click", function(e) {
    const lat = e.latlng.lat;
    const lng = e.latlng.lng;

    // Crear marcador y popup (Como el ejemplo del PDF)
    L.marker([lat, lng])
        .addTo(mapa)
        .bindPopup(`Latitud: ${lat.toFixed(6)}<br>Longitud: ${lng.toFixed(6)}`)
        .openPopup();

    // Guardar en la lista interna
    coordenadasCapturadas.push({ lat, lng });

    // Actualizar la lista en el HTML (Punto A)
    actualizarLista();
});

function actualizarLista() {
    const lista = document.getElementById("lista-coordenadas");
    lista.innerHTML = ""; // Limpiar lista
    
    coordenadasCapturadas.forEach((c, index) => {
        const li = document.createElement("li");
        li.textContent = `Punto ${index + 1}: ${c.lat.toFixed(4)}, ${c.lng.toFixed(4)}`;
        lista.appendChild(li);
    });
}

// Evento para guardar en la base de datos vía Flask (Punto B)
document.getElementById("btn-guardar").addEventListener("click", async () => {
    if (coordenadasCapturadas.length === 0) {
        alert("Primero haz click en el mapa para capturar puntos.");
        return;
    }

    try {
        const response = await fetch('/guardar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(coordenadasCapturadas)
        });
        
        const result = await response.json();
        if (response.ok) {
            alert(result.message);
        } else {
            alert("Error: " + result.error);
        }
    } catch (err) {
        console.error(err);
        alert("Error de conexión con el servidor.");
    }
});
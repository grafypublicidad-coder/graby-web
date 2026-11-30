# Graby web

Sitio de Graby (graby.online). Página estática: `index.html` y la carpeta `img`.
Se publica en Netlify automáticamente con cada cambio en la rama `main`.

## Vista previa al compartir productos
Cada producto tiene su enlace para compartir: `https://graby.online/p/<id>/` (imagen en `img/og/<id>.jpg`).
Después de agregar un producto o cambiar un precio en `ITEMS` de `index.html`, correr `python3 _tools/compartir.py` (necesita Pillow) y subir los cambios.

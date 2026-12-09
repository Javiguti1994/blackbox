# BLACKBOX

`index.html` es la experiencia completa (un único archivo autónomo, tipografías e imágenes incrustadas).

Para regenerarla: en `fuente/`, `npm install`, `pip install numpy scipy pillow`, `python3 gen.py` y `python3 build.py`; copia `fuente/dist/index.html` a la raíz.
Los textos, fechas, planes y el número de WhatsApp se editan en el objeto `CONFIG` al principio del script.

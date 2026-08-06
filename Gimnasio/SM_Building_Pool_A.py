# -*- coding: utf-8 -*-
"""PISCINA CUBIERTA - envolvente arquitectonica.

Se genera a partir de gimnasio_planos.py: el modelo se construye leyendo el registro
metrico de las mismas laminas que producen los planos, no copiando medidas.

    blender --background --python SM_Building_Pool_A.py
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "_PlanosLib")))

import modelar

if __name__ == "__main__":
    modelar.edificio("Gimnasio")

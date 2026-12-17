# GTD Bench

Piloto reproducible para evaluar cálculos de geometrotermodinámica con modelos locales. Cuatro controles públicos en un único mensaje en inglés. Las respuestas se califican por resultado final. Este diseño mide también seguimiento del formato y administración del presupuesto. No permite estimar capacidad general de investigación.

## Uso local

Se requiere Python 3.11 o posterior y Ollama en 127.0.0.1 con los modelos ya instalados. Para reproducir con Quark, el modelo de los autores se obtiene con `ollama pull firstprinciples/quark-q8`. La descarga es opcional y queda fuera del repositorio.

```sh
python -m unittest -v
python bench.py gpt-oss:20b qwen3-vl:4b qwen3-vl:4b-instruct firstprinciples/quark-q8:latest --tokens 2048
python bench.py gpt-oss:20b qwen3-vl:4b qwen3-vl:4b-instruct firstprinciples/quark-q8:latest --tokens 8192
python audit.py
```

El ejecutor recorre los modelos en serie, omite alias del mismo manifiesto y reanuda por huella del mensaje, modelo, versión de Ollama y opciones. Guarda sólo la respuesta final y metadatos en runs/. El auditor vuelve a calcular las puntuaciones y produce CSV. La automatización de GitHub ejecuta pruebas unitarias sin modelos ni credenciales. La inferencia se reserva al equipo local. Nunca ejecutar en la GPU privada código de una contribución externa sin revisarlo.

## Diseño y límites

La semilla inicial es 17. Para estudiar variabilidad se puede usar `--seeds 17 23 41`. Cada modelo conserva su plantilla y parámetros de muestreo predeterminados. Los presupuestos son máximos de generación, incluido el razonamiento, con ventanas de 4096 y 9216 tokens respectivamente. Los distintos tokenizadores y el hardware impiden interpretar esos límites como igual costo de cómputo. Una misma semilla no garantiza determinismo. [Quark](https://huggingface.co/FirstPrinciplesLabs/quark) está orientado a presupuestos mucho más largos. Los pases cortos sólo miden utilidad bajo esas restricciones.

Una respuesta JSON válida contiene ocho números finitos, sin claves repetidas ni campos adicionales. La tolerancia absoluta es media unidad en el quinto decimal con margen de redondeo binario. Un problema exige todos sus campos correctos. Se informa por separado de truncamiento y formato inválido. Los diagnósticos físicos del auditor son complementarios a la puntuación. Una respuesta acertada puede proceder de una conjetura.

## Referencias analíticas del piloto

1. Con el factor de Euler constante 5, la métrica es diagonal con entradas −15/U² y −10/V². Su determinante en (3,2) vale 25/6. En coordenadas logarítmicas los coeficientes son constantes y R se anula.
2. La precisión postulada tiene entradas 9/U² y 4/V². Al invertir y dividir por los cuadrados de las medias, el cociente es 4/9. La hipótesis figura explícitamente en el ejercicio. Esta operación no establece que la métrica describa un baño real.
3. La derivada isoterma de la presión se anula cuando (3v−1)² = 3.6v³. Se seleccionan las raíces a ambos lados de 1 en v > 1/3. La raíz inferior a 1/3 es inadmisible. Los límites de estabilidad local difieren de los contactos de la tangente común a esta temperatura.
4. Al cancelar x−1 queda (x+1)/(x+2), con límite 2/3 y orden de polo cero. Es un control algebraico de cancelación, sin atribuir ese escalar a una métrica concreta.

Estos problemas y respuestas son material de calibración abierto. Para una evaluación ciega, reservar familias de problemas distintas, fechar las huellas de preguntas y referencias antes del ensayo y separar la generación de la evaluación. Informar resultados con y sin herramientas por separado. La revisión de derivaciones físicas requiere criterios adicionales.

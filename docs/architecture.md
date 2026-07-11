# 🏛️ Argos — Arquitectura y Funcionamiento

Este documento explica de forma clara y estructurada cómo funciona por dentro **Argos**, el agente investigador académico con modo debate.

---

## 1. Visión General
**Argos** es un agente de Inteligencia Artificial diseñado para investigar temas académicos complejos y ofrecer un reporte estructurado y fundamentado (con citas). Funciona de forma 100% local utilizando modelos abiertos a través de **Ollama** y se orquesta mediante un sistema de flujos y grafos utilizando **LangGraph**.

El núcleo del funcionamiento radica en un **grafo de estados**. Un "estado" inicial es generado a partir de la consulta del usuario, y este estado va viajando por distintos **nodos** (funciones de Python). Cada nodo procesa una parte de la tarea, actualiza la información en el estado y la pasa al siguiente paso.

---

## 2. Stack Tecnológico

El proyecto está diseñado sobre un stack local, gratuito y enfocado en la estructuración de datos:
*   **Lenguaje:** Python 3.11+
*   **Orquestación:** `langgraph` (maneja el flujo de ejecución y los ciclos).
*   **Modelos y Estructuración:** `langchain-core`, `langchain-ollama` y `pydantic` para estructurar de manera estricta las salidas del LLM (ej. asegurar que siempre devuelva el formato esperado de reporte).
*   **Motor LLM:** `ollama` (Llama 3 u otros), que se ejecuta en la máquina local.
*   **Herramientas de Búsqueda:** `httpx` para la API de Semantic Scholar y `duckduckgo-search` para búsqueda web general enfocada en dominios académicos. Opcionalmente Exa y Tavily.
*   **Procesamiento:** `pymupdf4llm` para leer el contenido de PDFs de forma local.

---

## 3. El Estado (El "Cerebro" Compartido)
El archivo `state.py` define el `AgentState` usando `Pydantic`. Imagínalo como una "libreta de apuntes" que el agente lleva consigo de una etapa a otra. 

El estado almacena:
*   **El mensaje del usuario:** Lo que el usuario preguntó.
*   **Modo de operación:** Si es un modo `investigacion` o `debate`.
*   **Sub-preguntas / Tesis:** Cómo se dividió la pregunta principal para poder buscarla.
*   **Fuentes candidatas y validadas:** Qué URLs se han encontrado y cuáles superaron el filtro de calidad.
*   **Evidencias y Gaps:** La información recopilada y lo que falta por saber.
*   **Nivel de confianza y el reporte final.**

---

## 4. El Grafo de Flujo (Nodos y Aristas)
El flujo de trabajo se ensambla en `graph.py` y se ve así:

```mermaid
graph TD
    START((INICIO)) --> classifier(Clasificador)
    classifier --> decomposer(Descomponedor)
    decomposer --> searcher(Buscador)
    searcher --> validator(Validador)
    validator -->|Retry (fuentes insuficientes)| searcher
    validator -->|Continue| writer(Escritor)
    writer --> reviewer(Revisor Crítico)
    reviewer -->|Rechaza (alucinaciones detectadas)| writer
    reviewer -->|Aprueba| END((FIN))
```

### 🔹 Nodo 0: Clasificador (`classifier.py`)
Recibe la entrada del usuario y determina la intención.
*   Si el usuario pregunta algo general o teórico ("¿Qué es...?", "¿Cómo funciona...?"), activa el **MODO INVESTIGACIÓN**.
*   Si el usuario plantea una postura polémica o pide opiniones ("¿Qué opinas de...", "Refuta esto..."), activa el **MODO DEBATE**.

### 🔹 Nodo 1: Descomponedor (`decomposer.py`)
Las preguntas complejas no se pueden buscar directamente en bases académicas. Este nodo divide la pregunta principal en 3 o 5 sub-preguntas más específicas (y las traduce al inglés si es un tema técnico, dado que hay más literatura en ese idioma). En modo debate, busca argumentos a favor y en contra.

### 🔹 Nodo 2: Buscador paralelo (`searcher.py`)
Toma las sub-preguntas y las dispara **en paralelo** hacia varias fuentes académicas gratuitas para recopilar `candidate_sources`.

1.  **Semantic Scholar** — papers reales, priorizando los más recientes y citados.
2.  **arXiv** — preprints de ciencias físicas, matemáticas, ciencia de la computación y áreas afines.
3.  **PubMed** — literatura biomédica y ciencias de la vida.
4.  **CrossRef** — metadatos DOI de artículos académicos publicados.
5.  **DuckDuckGo (lite)** — búsqueda web restringida con filtros como `site:edu`, `site:arxiv.org`, etc.
6.  **Exa / Tavily** (opcionales) — si se configuran las API keys correspondientes en `.env`.

Los errores individuales de una fuente no rompen la búsqueda: se usa `asyncio.gather(..., return_exceptions=True)`.

### 🔹 Nodo 3: Validador (`validator.py`)
Es el filtro de calidad académico. Toma todas las fuentes encontradas y evalúa rigurosamente si sirven:
*   Verifica si los dominios están en la "lista blanca" (whitelist como jstor.org, arxiv.org, pubmed).
*   Comprueba que haya un año de publicación y autor identificable (no blogs personales).

**Ciclo de Reintento (Retry Loop):** Si tras filtrar las fuentes quedan muy pocas (menos de 3 fuentes validadas), el grafo activa un *Edge Condicional* que **devuelve el flujo al nodo buscador** para intentar buscar más fuentes antes de redactar el texto. Si tras los intentos sigue sin suficientes fuentes, la variable `confidence_level` baja a "Media" o "Baja".

### 🔹 Nodo 4: Escritor (`writer.py`)
Aquí se procesa toda la evidencia validada. Utilizando un `response_model` (salida estructurada estricta), este nodo produce el texto final.

*   Aplica un tono en "segunda persona" (conversacional).
*   Inserta explícitamente las citas de las fuentes validadas en formato APA.
*   Estructura el documento final dividiéndolo según sea reporte de investigación o argumento de debate.
*   **Fail-safe anti-alucinación**: si `validated_sources` está vacío o `evidence_map` no contiene ni un solo hallazgo, el nodo **NO llama al LLM**. En su lugar devuelve un mensaje honesto explicando que no hay evidencia suficiente. Esto evita el error clásico de que el modelo redacte un reporte plausible pero sin respaldo real.

### 🔹 Nodo 5: Revisor Crítico (`reviewer.py`)
Última línea de defensa contra alucinaciones. Compara el borrador del escritor contra la evidencia real extraída y las fuentes validadas.

*   Si detecta citas a autores que no están en la whitelist de fuentes o afirmaciones sin respaldo, **rechaza** y devuelve al escritor con feedback específico.
*   El escritor incorpora el feedback en su siguiente iteración.
*   Con `MAX_REVIEW_RETRIES = 3`, si sigue habiendo problemas se aprueba con una nota anexa al reporte.

---

## 5. El Entry Point (`main.py`)
El punto de entrada al sistema donde el usuario interactúa. Es un ciclo asíncrono (`asyncio`) sencillo:
1.  Espera por el input del usuario en la consola (`🏛️ Argos >`).
2.  Crea un `initial_state` con el mensaje.
3.  Invoca al grafo: `await graph.ainvoke(initial_state)`
4.  El grafo ejecuta todo el proceso internamente de manera autónoma.
5.  Devuelve y extrae el `final_report` imprimiéndolo en pantalla.

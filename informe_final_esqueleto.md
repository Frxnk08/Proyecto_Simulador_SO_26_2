# Informe Final Integrador · Simulador SO-Sim (Caso DeliFIIS)

**Curso:** SW407 · Arquitectura de Computador y Sistemas Operativos (UNI – FIIS, 2026-II)  
**Docente:** Mg. Ing. José Carlos García La Riva  
**Equipo:** Grupo M — Franco Garcia, Leonel Cruzado, Frank Chuctaya y Alejandro Meza  

> **Nota para el equipo:** Este esqueleto conserva las secciones 1 a 8 de las plantillas anteriores más la sección 9 de integración global. Cada responsable debe completar su bloque con **datos ejecutados reales** y marcar como **NO VERIFICADO** todo lo que dependa de herramientas no instaladas (`kubectl`, `docker`, `VBoxManage`, `strace` fuera de Linux, macOS/Windows nativos en pruebas POSIX). **No generar documento Word todavía hasta acuerdo del grupo.**

---

## 1. Resumen Ejecutivo y Contexto del Caso (DeliFIIS)
- **Propósito del simulador:** Modelar los subsistemas principales de un sistema operativo aplicado al restaurante **DeliFIIS**, donde los pedidos `P1`–`P4` representan procesos con llegada, duración, prioridad y tamaño.
- **Naturaleza educativa:** Todas las unidades de tiempo (`t`, `s`, `ms`, `us`) y tamaños son abstractos.
- **Resultado global de verificación:** `[COMPLETAR al cerrar Semana 14 con salida de python comparacion_final.py]`

---

## 2. Arquitectura General y Diseño del Sistema
### 2.1 Mapa de módulos y flujo entre semanas
```mermaid
flowchart LR
    M1["M1: Procesos y Planificacion (C + Python)"] --> M2["M2: Sincronizacion (Hilos)"]
    M1 --> M3["M3: Memoria y Reemplazo"]
    M1 --> M4["M4: E/S y Sistema de Archivos"]
    M4 --> M5["M5: Seguridad y Virtualizacion"]
    M1 --> M6["M6: Sistemas Distribuidos"]
    M3 --> M6
    M5 --> M6
    M6 --> C["Semana 14: Casos de Estudio (casos/)"]
```
- `[COMPLETAR - Leonel / Equipo: describir brevemente cómo P1-P4 y la ficha P3 atraviesan los 6 módulos]`

---

## 3. Instrucciones de Ejecución y Entorno
- **Requisitos:** Python 3.10+ (biblioteca estándar), `gcc` en Linux/WSL para programas C (`mostrador.c`, `preparar_pedido.c`, `acceso_real.c`, `aislar.c`), `gpg` y `strace` opcionales.
- **Verificación integral desde la raíz:**
  ```bash
  python comparacion_final.py
  ```
- **Verificación por módulo:**
  - M1: `python modulo1/codigo_py/simulador_planificacion.py --verificar`
  - M2: `python modulo2/productor_consumidor.py` y `python modulo2/modulo_filosofos_comensales.py`
  - M3: `python modulo3/comparacion_reemplazo.py`
  - M4: `python modulo4/comparacion_modulo4.py`
  - M5: `python modulo5/comparacion_modulo5.py` y `python modulo5/comparacion_virtualizacion.py`
  - M6: `python modulo6/comparacion_modulo6.py`
  - Casos: `python casos/caso_*.py`

---

## 4. Módulo 1 y Módulo 2 · Procesos, Planificación y Sincronización
> **Responsable de redacción:** `[Franco]`

### 4.1 Planificación de procesos (`modulo1/`)
- **Valores de control y propios (`P1`–`P4`):**
  - FCFS espera promedio: `5.75` | SJF espera promedio: `5.25`
  - Round Robin (`q=4`) espera promedio: `9.25`, respuesta promedio: `4.00`
  - Prioridad espera promedio: `7.75`
- `[COMPLETAR - Franco: discusión de C (mostrador.c, fork/execl/waitpid) vs Python y recomendación operativa]`

### 4.2 Sincronización y concurrencia (`modulo2/`)
- `[COMPLETAR - Franco: contraste sin_sincronizacion vs productor_consumidor y filosofos_deadlock vs solucion sincronizada]`

---

## 5. Módulo 3 · Gestión de Memoria y Reemplazo de Páginas
> **Responsable de redacción:** `[Alejandro]`

- `[COMPLETAR - Alejandro: asignación contigua (First/Best/Worst Fit), paginación/segmentación, anomalía de Belady y comparación FIFO vs LRU vs Óptimo sobre la cadena de 22 referencias de P1-P4 (resultados 21/21)]`

---

## 6. Módulo 4 · Entrada/Salida y Sistemas de Archivos
> **Responsable de redacción:** `[Frank]`

- `[COMPLETAR - Frank: métodos de E/S (votación vs interrupciones vs DMA), doble búfer, discos/inodos/FAT/permisos y resultados de comparacion_modulo4.py]`

---

## 7. Módulo 5 · Seguridad, Protección y Virtualización
> **Responsable de redacción:** `[Leonel / Frank]`

### 7.1 Seguridad (`sec_*`, `acceso_real.c`) — `[Leonel]`
- `[COMPLETAR - Leonel: firewall (REGLAS_DELIFIIS), matriz de acceso vs inodo, PBKDF2 con sal vs SHA-256 sin sal, huella SHA-256 de fichas y cadena de custodia en sec_integracion.py]`

### 7.2 Virtualización (`virt_*`, `aislar.c`) — `[Frank]`
- `[COMPLETAR - Frank: cuotas de memoria (640/640/960/960 MB), hipervisores, aislamiento por namespaces/chroot y resumen de recomendacion_virtualizacion.md]`

---

## 8. Módulo 6 y Casos de Estudio · Sistemas Distribuidos y Comparación de SO
> **Responsables de redacción:** `[Leonel (Comunicación/RPC), Frank (Latidos/MapReduce/Casos A y D), Franco (Quórum/K8s/Casos B y C), Alejandro (Integración M6/Caso E)]`

### 8.1 Sistemas Distribuidos (`modulo6/`)
- **Comunicación y RPC (Leonel):** Canal determinístico con pérdidas `{2,5}`, reintentos, firewall (`3306` bloqueado), memoria aislada (`spawn`) y XML-RPC en nodo `Rimac` (`metricas` M1 + `leer_ficha` S11/S10/S9).
- **Latidos y MapReduce (Frank):** `[COMPLETAR - Frank]`
- **Quórum y Kubernetes (Franco):** `[COMPLETAR - Franco]`
- **Síntesis de arquitectura distribuida (Alejandro):** `[COMPLETAR - Alejandro: resumen de recomendacion_distribuidos.md]`

### 8.2 Casos de Estudio: Linux, Windows y macOS (`casos/`)
- **Parte A (`/proc` y `/sys`):** `[COMPLETAR - Frank]`
- **Parte B (Syscalls con `strace`):** `[COMPLETAR - Franco — indicar capturas reales en WSL o NO VERIFICADO si no aplica]`
- **Parte C (Procesos vs. hilos):** `[COMPLETAR - Franco]`
- **Parte D (Tabla Linux/Windows/macOS y fuentes oficiales):** `[COMPLETAR - Frank]`
- **Parte E (Matriz ponderada por puesto):** `[COMPLETAR - Alejandro — resumen de recomendacion_casos.md]`

---

## 9. Integración Global, Discusión Crítica y Conclusiones
> **Responsable de consolidación:** `[Leonel + todo el equipo]`

### 9.1 Tabla de verificación integral (datos de `comparacion_final.py`)
| Módulo / Componente | Verificaciones | Estado | Observaciones |
|---|---:|---|---|
| Módulo 1 (Planificación) | Verificación manual | `[COMPLETAR]` | `simulador_planificacion.py --verificar` |
| Módulo 2 (Sincronización) | Verificación manual | `[COMPLETAR]` | `productor_consumidor.py` / `modulo_filosofos_comensales.py` |
| Módulo 3 (Reemplazo) | `21/21` | `[COMPLETAR]` | `comparacion_reemplazo.py` |
| Módulo 4 (E/S y Archivos) | `[170/170 Win / 183/183 Linux]` | `[COMPLETAR]` | `comparacion_modulo4.py` |
| Módulo 5 (Seguridad) | `[75/75 Win / 78/78 Linux]` | `[COMPLETAR]` | `comparacion_modulo5.py` |
| Módulo 5 (Virtualización) | `[124/124 Win / 129/129 Linux]` | `[COMPLETAR]` | `comparacion_virtualizacion.py` |
| Módulo 6 (Distribuidos) | `[125/125]` | `[COMPLETAR]` | `comparacion_modulo6.py` |
| Semana 14 (`casos/`) | `[COMPLETAR]` | `[COMPLETAR]` | `caso_kernel`..`caso_matriz` |

### 9.2 Elementos no verificados y límites de la simulación
- `kubectl`, `docker` y `VBoxManage` no están instalados: sus comandos se generan como texto y quedan marcados **NO VERIFICADO**.
- Las mediciones reales de `/proc`, `strace`, `fork` y `aislar.c` requieren Linux/WSL; en Windows se verifica la lógica de análisis con datos de ejemplo y se marca **OMITIDO** en la parte real del kernel.
- Las notas de la matriz ponderada de macOS y Windows son supuestos de diseño documentados.

### 9.3 Conclusiones generales del equipo
1. `[COMPLETAR - Conclusión 1: relación entre algoritmos clásicos (M1-M3) y sistemas reales (M4-Casos)]`
2. `[COMPLETAR - Conclusión 2: impacto de seguridad, aislamiento y replicación (M5-M6) en DeliFIIS]`
3. `[COMPLETAR - Conclusión 3: lecciones aprendidas de integración continua y verificación automatizada]`

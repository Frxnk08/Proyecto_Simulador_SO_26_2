# Guía de Sustentación Final · SO-Sim DeliFIIS (Grupo M)

> **Duración total:** 10 a 15 minutos (15 % de la nota final).  
> **Regla clave:** Cada integrante presenta sus módulos con una ejecución real y debe poder resumir los demás en una frase.  
> **Aclaración importante:** Las unidades de tiempo (`t`, `s`, `ms`) y tamaños son **abstractos** (simulación educativa). Lo que depende de herramientas no instaladas (`kubectl`, `docker`, `strace` fuera de WSL/Linux) se reporta como **NO VERIFICADO**.

---

## 1. Reparto sugerido del tiempo (12 minutos + 3 min de preguntas)

| Tiempo | Responsable | Qué expone y qué ejecuta en vivo |
|---|---|---|
| **0:00 – 3:00** | **Franco** | **M1 y M2 + Quórum/Kubernetes (M6) + Casos B y C (WSL).** Ejecuta `python3 modulo1/codigo_py/simulador_planificacion.py --verificar`, `python3 modulo2/productor_consumidor.py` y `python3 modulo6/dist_quorum.py`. |
| **3:00 – 6:00** | **Frank** | **M4 (E/S) + Virtualización (S12) + Casos A y D.** Ejecuta `python3 modulo4/comparacion_modulo4.py`, `python3 modulo5/comparacion_virtualizacion.py` y muestra `/proc` + tabla comparativa de SO. |
| **6:00 – 9:00** | **Alejandro** | **M3 (Memoria/Reemplazo) + M4 (Archivos) + M6 (Integración) + Caso E.** Ejecuta `python3 modulo3/comparacion_reemplazo.py` y `python3 modulo6/comparacion_modulo6.py`. |
| **9:00 – 12:00** | **Leonel** | **M5 (Seguridad) + M6 (Comunicación/RPC) + Cierre Integrador.** Ejecuta `python3 modulo6/dist_rpc.py`, `python3 modulo5/comparacion_modulo5.py` y cierra con `python3 comparacion_final.py`. |

---

## 2. Resumen de cada módulo en una frase (para dominio grupal)

- **M1 (Planificación):** Simula pedidos de DeliFIIS (`P1`–`P4`) como procesos y demuestra que **SJF** minimiza la espera promedio (`5.25`) mientras **Round Robin (q=4)** minimiza el tiempo de respuesta (`4.00`).
- **M2 (Sincronización):** Resuelve las condiciones de carrera y el interbloqueo (*deadlock*) en la cocina mediante semáforos/mutex (`productor_consumidor.py` y `modulo_filosofos_comensales.py`).
- **M3 (Memoria):** Compara asignación contigua, paginación y segmentación, y prueba reemplazo FIFO, LRU y Óptimo sobre la cadena de 22 referencias de `P1`–`P4`.
- **M4 (E/S y Archivos):** Demuestra por qué DMA supera a votación/interrupciones en bloques grandes, cómo el doble búfer solapa E/S con CPU y cómo un sistema de archivos con inodos y permisos protege las fichas de recetas.
- **M5 (Seguridad y Virtualización):** Protege las fichas con firewall, PBKDF2 con sal y SHA-256 en cadena de custodia, y aísla servicios por cuotas de memoria (`640/640/960/960 MB`), `namespaces` y `chroot`.
- **M6 (Sistemas Distribuidos):** Distribuye DeliFIIS en 5 sedes (`Rimac`, `Lince`, `SanMiguel`, `Comas`, `Ate`) usando XML-RPC, canales con pérdida/reintentos, latidos, MapReduce, quórum `(W=3, R=3)` y simulación de pods Kubernetes.
- **Semana 14 (`casos/`):** Conecta lo simulado en SO-Sim con sistemas reales (Linux `/proc`, `strace`, procesos vs. hilos, comparación Linux/Windows/macOS y matriz ponderada por puesto).

---

## 3. Preguntas probables por módulo (con respuesta corta)

### Módulo 1 · Procesos y Planificación
1. **¿Por qué elegir Round Robin en lugar de SJF si SJF tiene menor espera promedio (`5.25` vs `9.25`)?**  
   Porque Round Robin (`q=4`) logra el menor tiempo de respuesta promedio (`4.00`), atendiendo rápido pedidos cortos o iniciales sin dejar que un pedido largo (`P3` de duración `8`) bloquee a los demás.
2. **¿Cómo se relaciona el código en C con el simulador en Python?**  
   `mostrador.c` crea procesos reales con `fork()`, `execl()` y `waitpid()` y genera los pedidos en JSON que luego lee `simulador_planificacion.py`.
3. **¿Qué ventaja tiene Prioridad frente a FCFS en `P1`–`P4`?**  
   En `P1`–`P4` ambos mantienen espera promedio distinta (`7.75` vs `5.75`), porque Prioridad atiende antes a `P3` (prioridad 1) aunque sea más largo, penalizando a `P2`.

### Módulo 2 · Sincronización
1. **¿Qué falla ocurría en `sin_sincronizacion.py`?**  
   Múltiples hilos leían y modificaban el búfer compartido sin exclusión mutua, generando condiciones de carrera y pérdida o corrupción del conteo de pedidos.
2. **¿Cómo se evita el *deadlock* en los filósofos comensales?**  
   Rompiendo la espera circular (por ejemplo, limitando comensales simultáneos o imponiendo un orden asimétrico al tomar los tenedores) en `modulo_filosofos_comensales.py`.
3. **¿Por qué los hilos de Python comparten memoria a diferencia de los procesos de M1/M6?**  
   Porque los hilos viven dentro del mismo espacio de direcciones del proceso, mientras que procesos distintos (`fork`/`spawn`) tienen memoria aislada.

### Módulo 3 · Gestión de Memoria
1. **¿Qué diferencia hay entre fragmentación interna y externa en nuestras simulaciones?**  
   La asignación contigua (First/Best/Worst Fit) sufre fragmentación externa entre huecos libres; la paginación la elimina y solo deja fragmentación interna en la última página.
2. **¿Qué algoritmo de reemplazo tuvo menos fallos sobre la cadena de 22 referencias?**  
   Óptimo obtuvo menos fallos de página (`13, 12, 11, 11` según marcos) frente a LRU (`14, 14, 14, 13`) y FIFO, porque conoce las referencias futuras.
3. **¿Para qué sirve la anomalía de Belady en nuestras pruebas?**  
   Para verificar en el caso de control FIFO que aumentar los marcos de 3 a 4 puede incrementar los fallos de página (de 9 a 10), algo que no ocurre con LRU ni Óptimo.

### Módulo 4 · E/S y Sistemas de Archivos
1. **¿Cuándo conviene usar DMA frente a interrupciones o votación?**  
   En dispositivos rápidos o transferencias de múltiples bloques (disco y red en DeliFIIS), porque DMA solo interrumpe una vez por bloque (`38 us` en el perfil DeliFIIS) en lugar de ocupar la CPU en cada byte.
2. **¿Por qué pasar de 2 búferes a 3 o 4 búferes dio el mismo tiempo (`56 ms` en control)?**  
   Porque con doble búfer ya se logra solapar lectura y procesamiento; el cuello de botella queda fijado por el más lento entre dispositivo y CPU, no por falta de búferes extra.
3. **¿Qué ventaja tiene usar inodos frente a asignación contigua o FAT en `fs_integracion.py`?**  
   Permite archivos no contiguos sin fragmentación externa, acceso directo rápido por punteros y almacenar metadatos como dueño y permisos (`0o640`, `0o400`) en el propio inodo.

### Módulo 5 · Seguridad y Virtualización
1. **¿Por qué usamos PBKDF2 con sal en lugar de SHA-256 directo para contraseñas?**  
   Porque SHA-256 sin sal produce el mismo hash para dos usuarios con la misma clave (`ceviche123` en `ayudante` y `visitante`), mientras que PBKDF2 añade sal única e iteraciones para frenar fuerza bruta.
2. **¿En qué orden actúa la cadena de custodia de `abrir_ficha_segura`?**  
   Firewall (`sec_firewall`) $\rightarrow$ Autenticación (`sec_contrasenas`) $\rightarrow$ Permisos de inodo (`fs_integracion`) $\rightarrow$ Coherencia con matriz (`sec_acceso`) $\rightarrow$ Auditoría/Huella SHA-256 (`sec_cifrado`).
3. **¿Qué diferencia práctica mostramos entre contenedor (`namespaces`/`chroot`) y máquina virtual?**  
   Los contenedores comparten el kernel del anfitrión aislando PID/hostname y sistema de archivos con mínimo costo de memoria (`640/640/960/960 MB` en DeliFIIS), mientras una VM virtualiza hardware y SO completo.

### Módulo 6 · Sistemas Distribuidos
1. **¿Qué diferencia hay entre un `Fault` y un `ConnectionRefusedError` en XML-RPC?**  
   Un `Fault` (`ValueError`, `KeyError`) significa que el servidor respondió con un error de negocio y no debe reintentarse igual; `ConnectionRefusedError` indica que el nodo está caído o inalcanzable y requiere reintento o failover.
2. **¿Por qué elegimos quórum `(W=3, R=3)` con `N=5` para fichas y `(1, 1)` para avisos?**  
   Porque `R + W = 6 > 5` garantiza consistencia fuerte (0 lecturas viejas) para las fichas de recetas tolerando hasta 2 caídas, mientras que `(1, 1)` prioriza disponibilidad para avisos rápidos.
3. **¿Cómo se conectan M1, M3, S11 y S12 en el Módulo 6?**  
   El nodo `Rimac` sirve métricas de M1 y la cadena de custodia S11/S10/S9 por XML-RPC; MapReduce procesa la cadena de memoria de M3 obteniendo las duraciones de M1 (`5, 3, 8, 6`); y Kubernetes coloca pods usando las cuotas de memoria de S12 (`640/640/960/960 MB`).

### Semana 14 · Casos de Estudio (`casos/`)
1. **¿Por qué `/proc` no ocupa espacio en disco y qué significa que en Linux «todo es un archivo»?**  
   `/proc` es un sistema de archivos virtual en memoria que expone estructuras del kernel (procesos, interrupciones, cgroups) como archivos legibles mediante `open`/`read`.
2. **¿Por qué en las mediciones reales los hilos son mucho más rápidos que los procesos?**  
   Crear un proceso requiere duplicar tablas de páginas, descriptores y espacio de direcciones (`fork`/`exec`), mientras que un hilo reutiliza el espacio de memoria del proceso padre.
3. **¿Cómo cambia la recomendación de SO según el puesto en DeliFIIS?**  
   Para servidor de pedidos/contenedores gana **Linux** por rendimiento, costo y soporte nativo de `namespaces`/`cgroups`; para caja/administración puede ganar **Windows** según el peso dado a compatibilidad de oficina, y ese resultado se invierte si se prioriza el costo.

# Recomendación Arquitectónica de Sistemas Distribuidos — DeliFIIS

**Módulo:** Módulo 6 (Semana 13 — Sistemas Distribuidos)  
**Caso:** DeliFIIS (Nodos: `Rimac`, `Lince`, `SanMiguel`, `Comas`, `Ate`)  
**Autor:** Alejandro del Salvador Meza Angulo (Rol 4 — Integración)  

---

## 1. Arquitectura de Comunicación entre Locales

Para coordinar las cinco sedes de DeliFIIS sin memoria compartida, se recomienda una **arquitectura híbrida** que separa las consultas críticas de las notificaciones operativas:

* **Llamadas a Procedimiento Remoto (RPC síncrono) para consultas y lectura de fichas:** Cuando una sucursal (como `Ate`) requiere consultar el inventario, obtener métricas de planificación o leer una ficha de receta (`RUTA_FICHA_P3`) alojada en el nodo central `Rimac`, debe utilizar RPC sobre el puerto seguro `tcp/443`. Esto ofrece transparencia de acceso (el cliente invoca funciones remotas como si fueran locales) y permite recibir respuestas inmediatas o excepciones estructuradas (`Fault`) ante errores de negocio (como stock insuficiente o clave inexistente), evitando reintentos ciegos.
* **Mensajería Asíncrona con Confirmaciones (ACK) para flujo de pedidos y eventos:** Para enviar estados de pedidos entre cocina y caja, se recomienda el paso de mensajes asíncronos con reintentos acotados y deduplicación por identificador de pedido. Esto evita bloquear la operación de las cajas ante microcortes temporales de red, filtrando además todo tráfico no autorizado (como intentos directos a base de datos en `tcp/3306`) mediante reglas explícitas de firewall (`REGLAS_DELIFIIS`, política `DROP`).

---

## 2. Detección de Fallos mediante Latidos (*Heartbeats*)

Con un intervalo de emisión de latidos de $3\text{ unidades}$ sobre una ventana de $60\text{ unidades}$ donde `Lince` sufre una caída real tras $t=18$ y los nodos `Comas` y `Ate` experimentan pérdidas transitorias de paquetes, las simulaciones muestran:

* **`timeout = 6`:** Detecta la caída de `Lince` rápidamente en $t=25$, pero dispara **dos falsas alarmas** (`Comas` en $t=31$ y `Ate` en $t=43$).
* **`timeout = 9`:** Detecta a `Lince` en $t=28$, pero aún genera **una falsa alarma** en `Ate` ($t=46$).
* **`timeout = 12` (4 intervalos de latido):** Detecta únicamente la caída real de `Lince` en $t=31$ con **cero falsas alarmas**, permitiendo reasignar de forma segura su pedido (`P2`) hacia el nodo desocupado `Ate`.

**Decisión:** Se recomienda configurar **`timeout = 12`** (equivalente a 4 latidos perdidos). Se sacrifica una latencia adicional de detección de $6\text{ unidades}$ respecto a `timeout = 6` para eliminar por completo las migraciones innecesarias causadas por congestión temporal.

---

## 3. Replicación, Quórum y Compromiso CAP

Sobre el clúster de $N = 5$ réplicas de DeliFIIS, el diseño aplica el **Teorema CAP** diferenciando la criticidad de los datos ante una partición de red:

* **Fichas de recetas y precios oficiales — Quórum estricto `(W = 3, R = 3)`:** Dado que $W + R = 6 > N$, se garantiza consistencia fuerte ($0$ de $10$ lecturas viejas) y tolerancia a la caída simultánea de hasta $2$ nodos ($N - W = 2$, $N - R = 2$), complementado con verificación de integridad mediante huella SHA-256 (`sec_cifrado.huella`). **Sacrificio CAP:** Ante una partición severa donde queden menos de 3 nodos visibles, se sacrifica **Disponibilidad (A)** en favor de la **Consistencia (C)** para impedir que una sucursal cocine con una receta desactualizada o cobre precios erróneos.
* **Registro operativo de pedidos en mostrador — Quórum ligero `(W = 1, R = 1)`:** Prioriza la **Disponibilidad (A)** para que ninguna sucursal deje de atender clientes aunque quede aislada de la red, asumiendo **consistencia eventual** ($4$ de $5$ lecturas pueden observar versiones anteriores mientras convergen las réplicas).

---

## 4. Orquestación, Seguridad y Limitaciones del Modelo

* **Orquestación de contenedores:** Tras simular la caída de `Lince` quedando activos `Rimac` y `SanMiguel` ($4\,096\text{ MiB}$ cada uno), los 8 pods de los servicios `P1–P4` (con las cuotas de memoria de la Semana 12: $640\text{ MiB}$ y $960\text{ MiB}$) se reubican exitosamente en estado `Running` ($3\,200\text{ MiB}$ comprometidos por nodo).
* **Nota técnica sobre integración de Firewall (Semana 11):** Se deja constancia de que la función `sec_integracion.abrir_ficha_segura` del Módulo 5 evalúa por defecto las reglas de `CONTROL` (donde `tcp/80` figura como `ACCEPT`) si no recibe reglas explícitas. Por ello, en la capa distribuida del Módulo 6 se inyectan explícitamente `REGLAS_DELIFIIS` y `POLITICA_DELIFIIS` (`DROP`) para asegurar el bloqueo efectivo de puertos no autorizados.
* **Limitaciones y elementos no verificados:** Las herramientas externas `kubectl`, `docker` y `VBoxManage` no se encuentran instaladas en el entorno de pruebas; por lo tanto, todos los comandos y manifiestos generados constituyen texto validado sintácticamente y se rotulan como **`NO VERIFICADO`** frente a un clúster real. Asimismo, los tiempos de red y latidos corresponden a unidades abstractas de simulación educativa.
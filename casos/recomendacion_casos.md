# Recomendación técnica de selección de sistemas operativos (`casos/`)

**Caso:** DeliFIIS — Compra y asignación de equipos por puesto (Semana 14, Grupo M)  
**Fuentes de cálculo:** `casos/caso_comparacion.py` y `casos/caso_matriz.py`

> **Convención metodológica:** las calificaciones del `1` al `5` y los pesos por puesto son **supuestos de análisis multicriterio** (no representan mediciones experimentales de hardware); `CONTROL` conserva exactamente los valores de la práctica dirigida y `PROPIOS` recoge la extensión de 7 criterios del equipo **DeliFIIS**.

---

## 1. Supuestos base y criterios de evaluación

### 1.1 Escenario `CONTROL` (5 criterios de la práctica dirigida)
Criterios: *Rendimiento en servidor*, *Seguridad*, *Costo*, *Compatibilidad* y *Facilidad*.

| Sistema | Rendimiento en servidor | Seguridad | Costo | Compatibilidad | Facilidad |
|---|---:|---:|---:|---:|---:|
| **Linux** | 5 | 4 | 5 | 3 | 3 |
| **Windows** | 3 | 3 | 3 | 5 | 4 |
| **macOS** | 3 | 4 | 2 | 3 | 5 |

### 1.2 Escenario `PROPIOS` DeliFIIS (7 criterios)
Sobre los 5 criterios base se añaden *Contenedores (S12)* y *Herramientas creativas*, manteniendo coherencia con la virtualización ligera del Módulo 5 y las necesidades gráficas del puesto de diseño:

| Sistema | Rend. | Seg. | Costo | Compat. | Fac. | Contenedores (S12) | Herramientas creativas |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Linux** | 5 | 4 | 5 | 3 | 3 | 5 | 2 |
| **Windows** | 3 | 3 | 3 | 5 | 4 | 3 | 4 |
| **macOS** | 3 | 4 | 2 | 3 | 5 | 3 | 5 |

**Regla de desempate verificada en `caso_matriz.py`:** cuando dos sistemas igualan en puntaje ponderado redondeado a 2 decimales, prevalece el sistema con mayor nota en el criterio de mayor peso (en caso de pesos máximos iguales, se toma el primer criterio en el orden declarado; si persiste el empate, se sigue el orden `Linux`, `Windows`, `macOS`).

---

## 2. Resultados y recomendaciones por puesto

### 2.1 Resultados `CONTROL` (5 criterios)

| Puesto | Pesos | Linux | Windows | macOS | Recomendación |
|---|---|---:|---:|---:|---|
| **Servidor de pedidos** | `[0.25, 0.25, 0.20, 0.15, 0.15]` | **4.15** | 3.45 | 3.35 | **Linux** |
| **Caja y administración** | `[0.10, 0.15, 0.15, 0.35, 0.25]` | 3.65 | **3.95** | 3.50 | **Windows** |

### 2.2 Resultados `PROPIOS` DeliFIIS (7 criterios)

| Puesto | Pesos | Linux | Windows | macOS | Recomendación |
|---|---|---:|---:|---:|---|
| **Nodo de servicios DeliFIIS** | `[0.20, 0.20, 0.15, 0.10, 0.10, 0.25, 0.00]` | **4.40** | 3.30 | 3.25 | **Linux** |
| **Caja y administración** | `[0.05, 0.15, 0.15, 0.30, 0.25, 0.05, 0.05]` | 3.60 | **3.90** | 3.60 | **Windows** |
| **Diseño y marketing** | `[0.00, 0.10, 0.10, 0.20, 0.20, 0.00, 0.40]` | 2.90 | 4.00 | **4.20** | **macOS** |

### Justificación técnica de la recomendación final
1. **Servidor / Nodo de servicios DeliFIIS → Linux (`4.15` en CONTROL / `4.40` en PROPIOS):** concentra los mejores puntajes en rendimiento, costo sin licenciamiento de servidor y soporte nativo de `namespaces` y `cgroups` para aislar servicios (`modulo5/aislar.c`, `virt_aislamiento.py`) y ejecutar nodos distribuidos (`modulo6/`).
2. **Caja y administración → Windows (`3.95` en CONTROL / `3.90` en PROPIOS):** cuando el criterio dominante es la compatibilidad con software comercial de facturación/ERP y facilidad operativa (`0.35` + `0.25` en CONTROL; `0.30` + `0.25` en PROPIOS), Windows supera a Linux y macOS.
3. **Diseño y marketing → macOS (`4.20` en PROPIOS):** al asignar peso `0.40` a *Herramientas creativas* y `0.20` a *Facilidad*, macOS lidera sobre Windows (`4.00`) y Linux (`2.90`) respaldado por su ecosistema creativo y la integración hardware-software (p. ej. *Secure Enclave* documentado en `caso_comparacion.py`).

---

## 3. Análisis de sensibilidad

| Escenario evaluado | Cambio aplicado | Puntajes resultantes | Impacto en decisión |
|---|---|---|---|
| **Caja (cambio costo, 5 criterios)** | Sube *Costo* de `0.15` a `0.35` y baja *Compatibilidad* de `0.35` a `0.15` (`[0.10, 0.15, 0.35, 0.15, 0.25]`) | **Linux 4.05**, Windows 3.55, macOS 3.30 | **Se invierte a favor de Linux** (si el software de caja corre en navegador o es multiplataforma, el ahorro de licencias domina). |
| **Diseño (mayor compatibilidad, 7 criterios)** | Sube *Compatibilidad* de `0.20` a `0.40` y baja *Herramientas creativas* de `0.40` a `0.20` (`[0.00, 0.10, 0.10, 0.40, 0.20, 0.00, 0.20]`) | Linux 3.10, **Windows 4.20**, macOS 3.80 | **Se invierte a favor de Windows** (si el flujo de marketing depende de utilidades corporativas específicas de Windows, este supera a macOS). |

---

## 4. Limitaciones y alcance
- **Sensibilidad a supuestos subjetivos:** pequeñas variaciones (`0.20` puntos de peso) cambian al ganador en *Caja* y en *Diseño*; por ello la decisión no es absoluta sino condicionada a los requisitos reales de software y presupuesto.
- **Diferencia entre matrices `CONTROL` y `PROPIOS`:** los puntajes del escenario `CONTROL` (5 criterios) y `PROPIOS` (7 criterios) responden a escalas ponderadas distintas y no deben mezclarse sin declararlo explícitamente.
- **Dependencia de entorno para las partes empíricas:** los análisis de `caso_kernel.py`, `caso_syscalls.py` y `caso_rendimiento.py` validan su lógica offline en Windows, pero sus mediciones reales de `/proc`, `strace` y `os.fork()` requieren ejecutarse en Linux.

# Manual de Capacitación — Tecnología de Información

| Campo | Valor |
|---|---|
| Departamento | Tecnología de Información |
| Secciones | 12 |
| Última modificación | 2026-07-11 |

## Resumen ejecutivo

Ficha de capacitación de inducción y desarrollo para el departamento de Tecnología de Información (TI) de Corcovado Wilderness Lodge (The Costa Rica Collection), un eco-lodge remoto off-grid en la península de Osa con acceso principalmente marítimo. El manual cubre propósito y estructura del departamento, cultura de servicio y SLA internos, presentación y seguridad laboral, procedimientos operativos clave (soporte, Starlink, respaldos 3-2-1, administración de OPERA Cloud/Simphony, accesos, inventario), sostenibilidad (CST/Green IT), manejo de incidencias con impacto en el huésped, comunicación interdepartamental, prevención y respuesta a emergencias (DR/BCP), y evaluación/mejora continua. El manual no fija duración, modalidad formal, nota mínima ni obligatoriedad legal: esos elementos quedan para que RRHH los confirme.

## Objetivo

Capacitar al personal del departamento de Tecnología de Información (TI) de Corcovado Wilderness Lodge para sostener sin interrupción los sistemas de misión crítica (OPERA Cloud/PMS y Simphony/POS), mantener estable la conectividad Starlink, proteger y respaldar los datos de la operación y de los huéspedes, y ejecutar los planes de contingencia manual, garantizando la continuidad operativa y una experiencia de huésped impecable en un entorno remoto y de energía autónoma.

## Indicadores (KPIs)

| Meta | Indicador | Recomendado |
|---|---|---|
| Pendiente de definir por RRHH | Tiempo medio de resolución de incidentes | No |
| Pendiente de definir por RRHH | Resolución en primer contacto | No |
| Pendiente de definir por RRHH | Reincidencia de incidentes | No |
| Pendiente de definir por RRHH | Satisfacción del usuario interno | No |
| Pendiente de definir por RRHH | Cumplimiento de SLA internos por nivel de prioridad (P1/P2/P3) | No |
| Pendiente de definir por RRHH | % de personal que completa la capacitación de inducción de TI y los refrescos periódicos | Sí |
| Pendiente de definir por RRHH | % de campeones de TI en sitio entrenados y vigentes por turno | Sí |

## Pendiente de confirmar

- Duración de la capacitación (no indicada en el manual)
- Modalidad de impartición: presencial, virtual o mixta (no indicada)
- Quién imparte la capacitación (no designado; el manual menciona soporte/formación de fabricantes y partners certificados)
- Obligatoriedad legal o normativa: no se declara explícitamente; validar si aplica normativa de seguridad de la información, protección de datos (tarjetas/datos personales) o requisitos de la certificación CST
- Método formal de evaluación del participante y nota mínima de aprobación (el manual describe evaluación de desempeño por métricas y SLA, pero no una evaluación formal del training)
- Evidencia formal de finalización de la capacitación y su tiempo de retención
- Periodicidad exacta de recertificación / refrescos (el manual dice 'refrescos periódicos' y 'concienciación recurrente' sin plazos concretos, salvo simulacros de DR 'al menos una vez al año')
- Metas/umbrales de los KPIs e indicadores del departamento
- Prerrequisitos de ingreso o formación previa para cada rol (no especificados)
- Alcance de los módulos dirigidos a usuarios finales (recepción, A&B, back-office) frente a los del personal de TI

## Control de versiones

| Fecha | Cambios | Version | Aprobado por | Revisado por | Preparado por | Proxima revision |
|---|---|---|---|---|---|---|
| 2026-07-11 | Reformateado al estándar TRAIN-SMART desde el manual de contenido | V1.0 | — | — | Reformateo TRAIN-SMART (IA) — validar | — |

## Base obligatoriedad

—

## Contenidos

| N | Tema | Descripcion | Material ref |
|---|---|---|---|
| 1 | Bienvenida y propósito del departamento de TI | Rol de TI como columna vertebral de un eco-lodge remoto off-grid con acceso marítimo y energía autónoma. Propósito: sostener OPERA Cloud (PMS) y Simphony (POS) para que check-in, cargos a habitación y restaurante nunca se detengan; mantener conectividad Starlink (ancho de banda satelital limitado y compartido); proteger información (tarjetas, datos personales, Integrity, QuickBooks); asegurar continuidad ante cortes, tormentas o pérdida de enlace con contingencia manual. Cultura de anticipación, documentación clara y autonomía. | — |
| 2 | Estructura del equipo y descriptores de puesto | Equipo pequeño y multifuncional. Coordinador/Encargado de TI (administra OPERA y Simphony, proveedores, accesos, respaldos, continuidad, respuesta a incidentes, escalamiento). Técnico de soporte y redes N1/N2 (mesa de ayuda, incidentes de usuarios, red y enlaces Starlink, tareas de campo). Campeón de TI en sitio (rol compartido: procedimientos básicos guiados como reinicio de Starlink, verificación de UPS, contingencia manual). Principios: todos documentan (tickets, bitácora de red, cambios de configuración), todos conocen contingencia manual de PMS y POS; soporte remoto primero, traslado físico como último recurso. | Descriptores de puesto de TI (referidos en el manual) |
| 3 | Cultura de servicio y estándares del departamento (SLA internos) | Éxito medido por impacto en la operación y el huésped. SLA internos: Prioridad 1/crítico (check-in/out, cobros, POS, caída total de Starlink) respuesta inmediata y continua; Prioridad 2/alto (área o usuario clave sin detener operación) atención el mismo día; Prioridad 3/bajo (consultas y mejoras) según agenda con autoservicio. Prácticas: registro de incidentes en tickets con causa y solución, base de conocimiento/guías rápidas, priorizar áreas de cara al huésped, ventanas de mantenimiento fuera de pico. Métricas mensuales: tiempo medio de resolución, resolución en primer contacto, reincidencia, satisfacción del usuario interno. | Base de conocimiento y guías rápidas de autoservicio |
| 4 | Presentación personal, uniforme e higiene | Uniforme CWL limpio y funcional para trabajo de campo; calzado cerrado con agarre para superficies húmedas, senderos y muelle; gafete visible en zonas de huéspedes; aseo diario y manos limpias (equipos compartidos); protección solar, repelente y capa impermeable para exteriores. Consideraciones del entorno: discreción al ingresar a habitaciones, tocar antes de entrar, dejar el espacio ordenado, transportar herramientas sin dañar mobiliario, mantener orden y limpieza en el cuarto de equipos (polvo y humedad afectan el hardware). | — |
| 5 | Conducta profesional, asistencia y seguridad laboral | Conducta: confidencialidad absoluta de datos y credenciales, uso ético del acceso (solo lo que el rol requiere; abuso de privilegios = falta grave), trato respetuoso. Asistencia: planificar botes y horarios por el acceso marítimo, comunicar ausencias con anticipación, coordinar traspasos de turno con bitácora. Seguridad laboral: trabajo eléctrico seguro con UPS/racks/tomas, exteriores y alturas (APs, enlaces punto a punto) con EPP y sin tormentas eléctricas, precaución con baterías de UPS y sistema solar, atención a fauna y superficies resbaladizas, reporte inmediato de accidentes o condiciones inseguras. | — |
| 6 | Procedimientos operativos clave (runbooks) | Cada procedimiento con runbook actualizado. Soporte/mesa de ayuda: registrar ticket, clasificar prioridad, resolver o escalar, documentar; mantener base de conocimiento. Redes/Starlink: verificar enlace y router de failover, reinicios guiados, priorización (PMS, POS, VoIP y pasarela de pago sobre tráfico recreativo), monitoreo de consumo/latencia/disponibilidad, diagrama de red/VLANs/direccionamiento. Respaldo y continuidad: verificación diaria de backups (regla 3-2-1), contingencia manual de PMS/POS (check-in manual, comandas en papel, captura segura de tarjeta), revisión de UPS y apagado ordenado. Administración de sistemas: interfaces OPERA–Simphony, channel manager (SiteMinder/SynXis) y pasarela; night audit; parches en ventanas planificadas. Gestión de accesos: altas/cambios/bajas sin cuentas huérfanas. Inventario: stock de repuestos críticos (switch, AP, terminal POS, fuente, UPS). | Runbooks / guías paso a paso de cada procedimiento; diagrama de red, VLANs y direccionamiento |
| 7 | Sostenibilidad y prácticas ambientales (CST) | Compromiso con la Certificación para la Sostenibilidad Turística (CST) en un lodge off-grid. Green IT alineado a energía autónoma: equipos de bajo consumo y nube (OPERA Cloud, Simphony) para reducir hardware local; dimensionar UPS y baterías para sostener lo crítico y apagar lo no esencial de forma ordenada; eficiencia térmica del cuarto de equipos; gestión responsable de e-waste (acopio y disposición/reciclaje en tierra firme, extender vida útil); compra sostenible (consumo, durabilidad, soporte); reducción de papel y huella (check-in digital, reportes electrónicos, reuniones remotas). Equilibrio con la promesa de desconexión: tecnología confiable pero discreta. Registrar consumos, incidentes energéticos y disposición de e-waste para los indicadores CST. | Indicadores de la Certificación para la Sostenibilidad Turística (CST) |
| 8 | Sistemas y herramientas del departamento | OPERA Cloud (PMS): reservas, habitaciones, tarifas, impuestos, night audit; validar configuración, interfaces y cierre de día. Simphony (POS de A&B): puntos de venta integrados con OPERA para cargos a habitación; verificar interfaz PMS–POS extremo a extremo. Integrity y QuickBooks (contable): asegurar acceso, respaldo y protección. Inventory Management. SiteMinder/SynXis (channel manager y motor de reservas): monitorear interfaces activas. HubSpot (CRM). Conectividad: Starlink con failover, router gestionado, firewall, VLANs, access points exteriores. Continuidad: UPS, supresores, paneles solares y generador diésel. Buenas prácticas: operar PMS/POS como ecosistema integrado (OHIP/interfaces) y monitorear cada integración, contactos de escalamiento por fabricante, documentar licencias/certificados y su vigencia, cifrado WPA2/WPA3 y portal cautivo. Nunca colocar la red de pagos en el mismo segmento que el WiFi de huéspedes. | Documentación de configuración, licencias y certificados; contactos de escalamiento de fabricantes/partners |
| 9 | Manejo de situaciones con huéspedes y recuperación del servicio | Incidencias tecnológicas que impactan al huésped (WiFi lento, cobro que no procesa, check-in demorado). Principios: rapidez y calma comunicando a recepción/A&B qué pasa y cuánto tomará; empatía por el contexto (viajaron lejos para desconectarse); no improvisar frente al huésped, trabajo discreto sin tecnicismos. Recuperación del servicio: informar a recepción ante caída de Starlink para gestionar expectativas y priorizar operación crítica; activar captura segura de tarjeta ante fallo de cobro; ofrecer solución alterna (punto de conexión temporal) respetando la seguridad de red. Coordinación: comunicar a recepción/gerencia toda incidencia que afecte al huésped, registrar, documentar causa y prevenir reincidencia. | — |
| 10 | Comunicación y coordinación interdepartamental | TI como apoyo transversal. Interlocutores: Recepción (disponibilidad de OPERA, check-in/out, ventanas de mantenimiento, contingencia manual; primera área a avisar ante caídas); A&B (Simphony/POS, comandas, cargos a habitación, horarios de servicio); Contabilidad/Finanzas (Integrity y QuickBooks, cierres, reportes); Mantenimiento (energía solar/generador, UPS, cableado exterior, protección eléctrica; comparte rol de campeón de TI); Gerencia (escalamiento mayor, continuidad, presupuesto, proveedores); Reservas/Ventas (SiteMinder/SynXis, HubSpot). Buenas prácticas: avisar mantenimientos programados, informar de inmediato a áreas afectadas y gerencia en Prioridad 1 con estado y tiempo estimado, usar canales establecidos con registro escrito, comunicar pendientes en traspasos de turno. Soporte de fabricantes con accesos temporales y monitoreados. | — |
| 11 | Prevención de riesgos y respuesta a emergencias (DR/BCP) | Prevención: protección eléctrica en cascada (UPS con apagado ordenado, supresores, protección contra rayos en tramos exteriores y tormentas), ambiente controlado del cuarto de equipos (temperatura/humedad, acceso restringido), respaldos verificados (3-2-1) con restauraciones probadas, inventario de repuestos críticos, monitoreo proactivo de red/enlaces/energía con alertas. Plan de continuidad y recuperación (DR/BCP): orden de restauración PMS, POS y pagos primero; contingencia manual documentada y conocida por recepción y A&B; simulacros de DR al menos una vez al año y ejercicios de respuesta a incidentes. Respuesta a incidentes de seguridad: roles claros, contención, notificación y escalamiento; ante ransomware/intrusión aislar el segmento y activar respaldo inmutable. Emergencias del entorno: integrar TI al plan de emergencias del lodge ante tormentas, cortes o fallas de enlace. Documentar cada evento y su lección aprendida. | Plan de continuidad y recuperación (DR/BCP); plan de emergencias del lodge; procedimientos de contingencia manual |
| 12 | Evaluación, certificaciones y mejora continua | Evaluación del desempeño: revisión periódica basada en métricas (tiempo medio de resolución, resolución en primer contacto, reincidencia, satisfacción del usuario interno), cumplimiento de SLA internos, calidad de la documentación (tickets, runbooks, bitácoras) y retroalimentación de otras áreas. Capacitación y certificaciones: formación específica en OPERA Cloud y Simphony para TI y usuarios finales con refrescos periódicos; certificaciones técnicas en redes, ciberseguridad y nube más formación en hospitalidad; entrenamiento del campeón de TI en sitio (primeros auxilios de hardware, reinicio de Starlink, contingencia manual); concienciación de seguridad recurrente para todo el personal (phishing, manejo seguro de tarjetas, contraseñas). Mejora continua: mantener runbooks y SOPs actualizados, análisis de causa raíz de incidentes recurrentes, revisión tras cada simulacro de DR, actualización de la base de conocimiento de autoservicio. | Runbooks y SOPs del departamento; base de conocimiento de autoservicio |

## Dirigido a

- Coordinador / Encargado de TI de Corcovado Wilderness Lodge
- Técnico de soporte y redes (Nivel 1/2)
- Campeón de TI en sitio (rol compartido con personal capacitado de otras áreas, p. ej. mantenimiento o recepción)
- Usuarios finales de sistemas clave (recepción, A&B, back-office) para los módulos de OPERA Cloud/Simphony y concienciación de seguridad, según aplique

## Duracion

Pendiente de confirmar por RRHH (el manual no indica duración)

## Evaluacion

| Metodo | Nota minima | Criterio aprobacion |
|---|---|---|
| Revisión periódica del desempeño basada en las métricas del departamento: tiempo medio de resolución, resolución en primer contacto, reincidencia de incidentes y satisfacción del usuario interno | — | Pendiente de definir por RRHH (el manual no fija umbrales) |
| Evaluación del cumplimiento de los SLA internos (Prioridad 1/2/3) y de la calidad de la documentación (tickets, runbooks, bitácoras) | — | Pendiente de definir por RRHH |
| Retroalimentación de otras áreas sobre el servicio recibido | — | Pendiente de definir por RRHH |
| Ejercicios prácticos: participación en simulacros de DR (al menos una vez al año) y ejercicios de respuesta a incidentes | — | Pendiente de definir por RRHH |

## Evidencia

| Archivo | Evidencia | Retencion | Responsable |
|---|---|---|---|
| — | Tickets de mesa de ayuda con causa y solución documentadas | Pendiente de definir por RRHH | Departamento de TI |
| — | Runbooks y bitácoras (bitácora de red, cambios de configuración) actualizados | Pendiente de definir por RRHH | Departamento de TI |
| — | Registro de verificación diaria de respaldos (regla 3-2-1) y de restauraciones probadas | Pendiente de definir por RRHH | Departamento de TI |
| — | Registro de simulacros de DR y ejercicios de respuesta a incidentes, con lecciones aprendidas | Pendiente de definir por RRHH | Departamento de TI / Gerencia |
| — | Registros de consumos energéticos, incidentes energéticos y disposición de e-waste (soporte a indicadores CST) | Pendiente de definir por RRHH | Departamento de TI |

## Imparte

Pendiente de confirmar por RRHH (el manual no designa a quién imparte la capacitación; menciona soporte/formación de fabricantes y partners certificados como fuente de formación técnica)

## Materiales

| Tipo | Material | Referencia |
|---|---|---|
| Guía de procedimientos | Runbooks / guías paso a paso de cada procedimiento operativo de TI | Sección 'Procedimientos operativos clave' y 'Evaluación, certificaciones y mejora continua' |
| Base de conocimiento | Base de conocimiento y guías rápidas de autoservicio para recepción y A&B | Sección 'Cultura de servicio y estándares del departamento' |
| Documentación técnica | Diagrama de red, VLANs y direccionamiento | Sección 'Procedimientos operativos clave' |
| Procedimiento de contingencia | Procedimientos de contingencia manual de PMS y POS (check-in manual, comandas en papel, captura segura de tarjeta) | Secciones 'Procedimientos operativos clave' y 'Prevención de riesgos y respuesta a emergencias' |
| Plan de continuidad | Plan de continuidad y recuperación (DR/BCP) y plan de emergencias del lodge | Sección 'Prevención de riesgos y respuesta a emergencias' |
| SOP | SOPs del departamento de TI | Sección 'Evaluación, certificaciones y mejora continua' |
| Documentación técnica | Documentación de configuración, licencias y certificados de sistemas (OPERA Cloud, Simphony, SiteMinder/SynXis, etc.) | Sección 'Sistemas y herramientas del departamento' |
| Descriptor de puesto | Descriptores de puesto del departamento de TI | Sección 'Estructura del equipo y descriptores de puesto' |

## Modalidad

Pendiente de confirmar por RRHH (el manual no especifica modalidad presencial/virtual/mixta)

## Obligatoria

No

## Prerequisitos

—

## Vigencia


### Vigencia meses

Pendiente de definir por RRHH

### Condiciones recert

El manual establece 'refrescos periódicos' de la formación en OPERA Cloud y Simphony, concienciación de seguridad recurrente para todo el personal y simulacros de DR al menos una vez al año; la periodicidad exacta de recertificación queda pendiente de confirmar por RRHH.

### Requiere recertificacion

Sí

## Sección: Bienvenida y propósito del departamento

Bienvenido(a) al departamento de Tecnología de Información (TI) de Corcovado Wilderness Lodge, un eco-lodge remoto de alta gama de The Costa Rica Collection ubicado en la península de Osa. Aquí la tecnología no es un lujo: es la columna vertebral silenciosa que permite recibir huéspedes internacionales en uno de los rincones más aislados del país, con acceso principalmente marítimo y energía autónoma.

El propósito de TI en CWL es garantizar que los sistemas de misión crítica funcionen sin interrupción, que la conectividad Starlink se mantenga estable y que los datos de la operación y de nuestros huéspedes estén protegidos y respaldados.

- Sostener OPERA Cloud (PMS) y Simphony (POS) para que el check-in, los cargos a habitación y el restaurante nunca se detengan.
- Mantener la conectividad para huéspedes y operación, entendiendo que el ancho de banda satelital es un recurso limitado y compartido.
- Proteger la información: datos de tarjetas, datos personales de huéspedes y registros contables (Integrity, QuickBooks).
- Asegurar continuidad ante cortes de energía, tormentas o pérdida de enlace, con planes de contingencia manual claros.

Trabajamos en un entorno donde traer a un técnico externo puede tomar horas por bote. Por eso valoramos la anticipación, la documentación clara y la autonomía. Cada integrante de TI es, además de soporte, un guardián de la operación y de la experiencia del huésped. Tu trabajo hace posible que la selva y la desconexión se disfruten sin que la logística falle.

## Sección: Estructura del equipo y descriptores de puesto

El departamento de TI de CWL es pequeño y multifuncional, adaptado a un sitio remoto. Cada persona cubre varias responsabilidades y todos comparten la cultura de "primeros auxilios técnicos" en sitio.

- Coordinador / Encargado de TI: responsable general del departamento. Administra OPERA Cloud y Simphony, coordina con proveedores, gestiona accesos, supervisa respaldos y continuidad, y lidera la respuesta a incidentes. Es el punto de escalamiento y el contacto con la gerencia y con soporte de fabricantes.
- Técnico de soporte y redes (Nivel 1/2): atiende la mesa de ayuda interna, resuelve incidentes de usuarios (recepción, A&B, back-office), da mantenimiento a la red y a los enlaces Starlink, y ejecuta tareas de campo como reinicios de equipos, cableado y reemplazo de repuestos.
- Campeón de TI en sitio (rol compartido): en turnos donde no hay técnico presente, una persona capacitada de otra área (por ejemplo mantenimiento o recepción) ejecuta procedimientos básicos guiados: reinicio de Starlink, verificación de UPS, activación de contingencia manual y contacto con TI.

Descriptores clave:
- Todos documentan lo que hacen (tickets, bitácora de red, cambios de configuración).
- Todos conocen los procedimientos de contingencia manual de PMS y POS.
- El soporte remoto/telefónico con proveedores es la primera vía; el traslado físico de un técnico es el último recurso por la distancia.

La estructura puede ajustarse según temporada, pero el principio se mantiene: cobertura continua, roles claros y respaldo cruzado entre personas.

## Sección: Cultura de servicio y estándares del departamento

En TI de CWL medimos nuestro éxito por el impacto en la operación y en el huésped, no solo por resolver un problema técnico. Un enlace caído durante el check-in no es un ticket más: es una fila de huéspedes que acaban de cruzar en bote y esperan una bienvenida impecable.

Estándares de servicio (SLA internos):
- Prioridad 1 (crítico): afecta check-in/check-out, cobros, POS del restaurante o la caída total de Starlink. Respuesta inmediata (minutos) y atención continua hasta restablecer.
- Prioridad 2 (alto): afecta a un área o usuario clave sin detener la operación general. Atención el mismo día.
- Prioridad 3 (bajo): consultas "cómo hago X", solicitudes de mejora. Se resuelven según agenda, orientando al usuario al autoservicio.

Prácticas de la cultura:
- Registro de todos los incidentes en tickets, con causa y solución, para reducir reincidencias.
- Base de conocimiento y guías rápidas para que recepción y A&B resuelvan lo básico sin depender de TI.
- Priorizar siempre las áreas de cara al huésped: front desk, restaurante y WiFi de habitaciones.
- Comunicar ventanas de mantenimiento fuera de horas pico y avisar con anticipación.

Métricas que seguimos mensualmente:
- Tiempo medio de resolución.
- Resolución en primer contacto.
- Reincidencia de incidentes.
- Satisfacción del usuario interno.

Nuestra actitud: anticiparnos, explicar en lenguaje sencillo y dejar a cada colaborador más capaz que antes.

## Sección: Presentación personal, uniforme e higiene

Aunque TI trabaja en gran parte tras bambalinas, representamos a The Costa Rica Collection y a menudo interactuamos con huéspedes en áreas comunes, habitaciones y restaurante. La presentación debe ser pulcra, discreta y funcional para el entorno de selva.

- Uniforme: usar el uniforme asignado por CWL, limpio y en buen estado. Debe permitir movilidad para trabajo de campo (cuartos de equipos, exteriores, cableado) sin perder una imagen ordenada frente al huésped.
- Calzado: cerrado, con buen agarre y apropiado para superficies húmedas, senderos y muelle. La lluvia y la humedad son constantes; el calzado seguro es parte de la presentación y de la seguridad.
- Identificación: portar el gafete visible cuando se esté en zonas de huéspedes.
- Higiene: aseo diario, manos limpias (se manipulan terminales, teclados y equipos compartidos), cabello recogido si el trabajo lo requiere.
- Protección para exteriores: en trabajo bajo el sol o lluvia, usar protección solar, repelente y capa impermeable; la exposición a intemperie es frecuente por la ubicación.

Consideraciones del entorno:
- Al ingresar a habitaciones o áreas de huéspedes, mantener discreción, tocar antes de entrar y dejar el espacio ordenado.
- Evitar cargar herramientas de forma que puedan dañar mobiliario o ensuciar; usar bolsos o cajas apropiadas.
- En el cuarto de equipos, mantener orden y limpieza: el polvo y la humedad afectan directamente el hardware.

Una imagen cuidada refuerza la confianza del huésped incluso cuando solo nos ven de paso.

## Sección: Conducta profesional, asistencia y seguridad laboral

El profesionalismo en TI incluye confiabilidad, discreción y responsabilidad, especialmente por el acceso privilegiado que tenemos a sistemas y datos sensibles.

Conducta:
- Confidencialidad absoluta sobre datos de huéspedes, información contable y credenciales. No compartir contraseñas ni comentar información sensible fuera del trabajo.
- Uso ético de los accesos: solo entrar a sistemas y datos que el rol requiere. El abuso de privilegios es una falta grave.
- Trato respetuoso con todos los departamentos; explicar sin condescendencia y con paciencia.

Asistencia y puntualidad:
- Por el acceso marítimo, la logística de traslado es parte del compromiso: planificar botes y horarios para cumplir turnos.
- Comunicar con anticipación ausencias o retrasos, ya que la cobertura de TI es limitada y crítica.
- Coordinar traspasos de turno con bitácora clara de incidentes abiertos.

Seguridad laboral:
- Trabajo eléctrico: seguir procedimientos seguros con UPS, racks y tomas; nunca intervenir instalaciones eléctricas fuera de la propia competencia.
- Trabajo en exteriores y alturas (APs, enlaces punto a punto): usar equipo de protección, no trabajar durante tormentas eléctricas y verificar condiciones del terreno.
- Manejo de baterías y equipos: precaución con baterías de UPS y del sistema solar; reportar fugas o sobrecalentamiento.
- Fauna y entorno: atención a serpientes, insectos y superficies resbaladizas al desplazarse entre edificios.
- Reportar todo accidente o condición insegura de inmediato.

La seguridad propia es prioridad: en un sitio remoto, la atención médica también depende del traslado.

## Sección: Procedimientos operativos clave

Estos son los procedimientos que todo integrante de TI debe dominar y documentar. Cada uno debe tener su runbook (guía paso a paso) actualizado.

Soporte y mesa de ayuda:
- Recibir y registrar el ticket, clasificar prioridad, resolver o escalar, y documentar la solución.
- Mantener la base de conocimiento con guías de autoservicio para consultas frecuentes.

Redes y conectividad (Starlink):
- Verificar estado del enlace Starlink y del router de failover; reiniciar según guía cuando haya degradación.
- Gestionar cuotas y priorización: el PMS, POS, VoIP y pasarela de pago tienen prioridad sobre el tráfico recreativo de huéspedes.
- Monitorear consumo de datos, latencia y disponibilidad; atender alertas.
- Mantener actualizado el diagrama de red, VLANs y direccionamiento.

Respaldo y continuidad:
- Verificar diariamente que los respaldos se ejecuten (regla 3-2-1: tres copias, dos medios, una fuera de sitio).
- Conocer y activar la contingencia manual si cae el PMS/POS (check-in manual, comandas en papel, captura segura de tarjeta).
- Revisar UPS y protección eléctrica; asegurar apagado ordenado del equipo ante cortes prolongados.

Administración de sistemas:
- Validar que las interfaces OPERA–Simphony, channel manager (SiteMinder/SynXis) y pasarela de pago estén "arriba".
- Verificar el cierre de día (night audit) y su correcta ejecución.
- Aplicar parches y actualizaciones en ventanas planificadas.

Gestión de accesos:
- Altas, cambios y bajas de usuarios según ingreso, cambio de rol o egreso, sin dejar cuentas huérfanas.

Inventario:
- Mantener stock de repuestos críticos (switch, AP, terminal POS, fuente, UPS) por la dificultad logística.

## Sección: Sostenibilidad y prácticas ambientales (CST)

CWL opera bajo un fuerte compromiso de sostenibilidad y busca la Certificación para la Sostenibilidad Turística (CST). TI juega un papel directo: en un lodge off-grid, cada watt cuenta y cada equipo tiene una huella.

- Green IT alineado a la energía autónoma: preferir equipos de bajo consumo y aprovechar servicios en la nube (OPERA Cloud, Simphony) para reducir hardware local y su demanda energética.
- Dimensionar UPS y baterías para sostener los sistemas críticos durante cortes o baja generación solar, priorizando lo esencial y apagando de forma ordenada lo no crítico.
- Eficiencia térmica del cuarto de equipos: mantener refrigeración adecuada frente al calor y humedad tropical, con el menor consumo posible; el sobrecalentamiento acorta la vida útil y gasta energía.
- Gestión responsable de residuos electrónicos (e-waste): no desechar equipos en sitio; acopiar y coordinar su disposición o reciclaje adecuado en tierra firme, y extender la vida útil del equipo con mantenimiento.
- Compra sostenible: al reemplazar equipos, valorar consumo energético, durabilidad y soporte.
- Reducción de papel y huella: promover check-in digital, reportes electrónicos y reuniones remotas con proveedores en vez de traslados.

Equilibrio con la experiencia de naturaleza:
- Aunque damos buena conectividad, respetamos la promesa de "desconexión": la tecnología debe ser confiable pero discreta, sin invadir el disfrute del entorno.

Registrar consumos, incidentes energéticos y disposición de e-waste apoya directamente los indicadores de la certificación CST.

## Sección: Sistemas y herramientas del departamento

El ecosistema tecnológico de CWL integra varias plataformas que TI administra, monitorea o soporta. Conocer su función y sus interfaces es esencial.

- OPERA Cloud (PMS): sistema central de reservas, habitaciones, tarifas, impuestos y night audit. TI valida configuración, interfaces y cierre de día.
- Simphony (POS de A&B): puntos de venta del restaurante; se integra con OPERA para cargos a habitación. Verificar que la interfaz PMS–POS funcione de extremo a extremo.
- Integrity y QuickBooks (contable): sistemas financieros; TI asegura acceso, respaldo y protección de la información.
- Inventory Management: control de inventarios de la operación.
- SiteMinder / SynXis (channel manager y reservas): distribución en canales y motor de reservas; monitorear que cada interfaz esté activa.
- HubSpot (CRM): gestión de relación con clientes y prospectos.
- Conectividad Starlink con enlace de respaldo (failover), router gestionado, firewall, VLANs y access points exteriores.
- Infraestructura de continuidad: UPS, supresores de sobretensión, integración con paneles solares y generador diésel.

Buenas prácticas transversales:
- Operar PMS y POS como un ecosistema integrado (vía OHIP/interfaces) y monitorear que cada integración esté "arriba".
- Mantener contactos de escalamiento y soporte de cada fabricante/partner certificado.
- Documentar configuración, licencias y certificados; monitorear su vigencia.
- Cifrado WPA2/WPA3 en redes internas y portal cautivo para la red de huéspedes.

Nunca colocar la red de pagos en el mismo segmento que el WiFi de huéspedes.

## Sección: Manejo de situaciones con huéspedes y recuperación del servicio

Aunque TI rara vez atiende al huésped de forma directa, muchas incidencias tecnológicas impactan su experiencia: WiFi lento, un cobro que no procesa, un check-in demorado. Nuestra respuesta define si el problema se convierte en molestia o en un momento de servicio bien resuelto.

Principios:
- Rapidez y calma: ante un fallo que afecta al huésped, actuar de inmediato y comunicar a recepción o A&B qué está pasando y cuánto tomará.
- Empatía por el contexto: el huésped viajó lejos para desconectarse; una falla de WiFi puede ser menor para él o crítica si necesita comunicarse. Escuchar antes de asumir.
- Nunca improvisar frente al huésped: si se requiere trabajo visible, hacerlo discreto y explicar de forma sencilla, sin tecnicismos.

Recuperación del servicio:
- Si cae Starlink o el enlace, informar a recepción para gestionar expectativas con los huéspedes y priorizar la operación crítica.
- Si falla un cobro, activar el procedimiento de captura segura de tarjeta para no exponer datos ni detener el check-out.
- Ofrecer solución alterna: por ejemplo, habilitar un punto de conexión temporal para un huésped con necesidad urgente, respetando la seguridad de la red.

Coordinación:
- Toda incidencia que afecte al huésped se comunica a recepción/gerencia y se registra.
- Tras resolver, documentar la causa y prevenir la reincidencia.

La meta: que el huésped perciba una operación fluida, incluso cuando entre bastidores estemos gestionando la limitación de un sitio remoto.

## Sección: Comunicación y coordinación interdepartamental

TI es un departamento de apoyo transversal: casi toda la operación de CWL depende de sistemas que administramos. Por eso la comunicación clara y constante con las demás áreas es parte esencial del trabajo.

Con quién y para qué:
- Recepción: coordinar disponibilidad de OPERA, check-in/out, ventanas de mantenimiento y contingencia manual. Es la primera área a la que avisamos ante caídas.
- Alimentos y Bebidas: soporte a Simphony/POS, comandas y cargos a habitación; coordinar horarios de servicio para no intervenir en picos.
- Contabilidad/Finanzas: acceso y respaldo de Integrity y QuickBooks, cierres y reportes.
- Mantenimiento: coordinación clave por energía (solar/generador), UPS, cableado exterior y protección eléctrica; a menudo comparten el rol de campeón de TI.
- Gerencia: escalamiento de incidentes mayores, decisiones de continuidad, presupuesto y proveedores.
- Reservas/Ventas: soporte a SiteMinder/SynXis y HubSpot.

Buenas prácticas de comunicación:
- Avisar con anticipación cualquier mantenimiento programado y sus horarios.
- Ante incidentes prioridad 1, informar de inmediato a las áreas afectadas y a gerencia, con estado y tiempo estimado.
- Usar los canales establecidos y dejar registro escrito de acuerdos y cambios.
- En traspasos de turno, comunicar incidentes abiertos y pendientes.

Coordinación con proveedores externos:
- El soporte remoto del fabricante se gestiona con accesos temporales y monitoreados, informando al área afectada.

En un sitio remoto, la información oportuna evita que un problema pequeño escale por falta de coordinación.

## Sección: Prevención de riesgos y respuesta a emergencias

La ubicación remota, el clima tropical y la energía autónoma hacen que la prevención y la respuesta a emergencias sean centrales para TI. Un corte prolongado no se resuelve llamando a un técnico que llega en minutos.

Prevención:
- Protección eléctrica en cascada: UPS con apagado ordenado del equipo, supresores de sobretensión y protección contra rayos, especialmente en tramos exteriores y en época de tormentas.
- Ambiente controlado del cuarto de equipos: temperatura y humedad vigiladas; acceso físico restringido.
- Respaldos verificados (regla 3-2-1) y restauraciones probadas periódicamente: un backup no probado no es un backup.
- Inventario de repuestos críticos en sitio para reemplazo inmediato.
- Monitoreo proactivo de red, enlaces y energía con alertas.

Plan de continuidad y recuperación (DR/BCP):
- Orden de prioridad al restaurar: primero PMS, POS y pagos.
- Procedimientos de contingencia manual documentados y conocidos por recepción y A&B (check-in manual, comandas en papel, captura segura de tarjeta).
- Simulacros de DR al menos una vez al año y ejercicios de respuesta a incidentes.

Respuesta a incidentes de seguridad:
- Plan con roles claros, pasos de contención, notificación y escalamiento.
- Ante sospecha de ransomware o intrusión, aislar el segmento afectado y activar respaldo inmutable.

Emergencias del entorno:
- Coordinar con la operación general los protocolos ante tormentas, cortes de energía o fallas del enlace, integrando a TI en el plan de emergencias del lodge.

Documentar cada evento y su lección aprendida fortalece la resiliencia del sitio.

## Sección: Evaluación, certificaciones y mejora continua

El aprendizaje continuo es indispensable en TI, más aún en un entorno donde la autonomía es alta y el margen de error es bajo.

Evaluación del desempeño:
- Revisión periódica basada en las métricas del departamento: tiempo medio de resolución, resolución en primer contacto, reincidencia de incidentes y satisfacción del usuario interno.
- Evaluación del cumplimiento de SLAs internos y de la calidad de la documentación (tickets, runbooks, bitácoras).
- Retroalimentación de otras áreas sobre el servicio recibido.

Capacitación y certificaciones:
- Formación específica en OPERA Cloud y Simphony para el equipo de TI y para usuarios finales, con refrescos periódicos.
- Certificaciones técnicas en redes, ciberseguridad y nube, complementadas con formación en hospitalidad para entender el impacto en el huésped.
- Entrenamiento del campeón de TI en sitio: primeros auxilios de hardware, reinicio de Starlink y activación de contingencia manual.
- Concienciación de seguridad recurrente para todo el personal del lodge (phishing, manejo seguro de tarjetas, contraseñas, no dejar datos a la vista).

Mejora continua:
- Mantener runbooks y SOPs del departamento actualizados con cada cambio o lección aprendida.
- Analizar incidentes recurrentes para atacar la causa raíz, no solo el síntoma.
- Revisar tras cada simulacro de DR y ajustar los planes.
- Actualizar la base de conocimiento de autoservicio para descargar tareas repetitivas.

Cada mejora documentada hace al departamento menos dependiente de una sola persona y más resiliente, que es exactamente lo que un sitio remoto necesita.

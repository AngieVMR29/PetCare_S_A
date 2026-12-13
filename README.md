# PetCare

Plataforma web para la gestión de servicios para mascotas (MVP). Conecta a propietarios de mascotas con proveedores de veterinaria, peluquería, paseo y cuidado temporal.

Proyecto integrador de Análisis y diseño de sistemas, Ingeniería de Software, Corporación Universitaria Iberoamericana.

**Equipo:** Sergio David Cifuentes Ramos · Angie Vanessa Mendieta Reyes

## Tecnologías

- Python 3 y Django 6.1 (backend y plantillas)
- HTML y CSS sencillo, adaptable a celular
- SQLite (base de datos del MVP)

## Estructura

| Carpeta | Contenido |
|---|---|
| `accounts/` | Usuarios con rol (propietario, proveedor, administrador), registro e inicio de sesión |
| `catalog/` | Perfil del proveedor, servicios, búsqueda con filtros y perfil detallado |
| `bookings/` | Solicitudes de reserva, estados, historial y notificaciones |
| `config/` | Configuración del proyecto y rutas |
| `templates/`, `static/` | Pantallas y estilos |
| `docs/` | Material del documento (prototipo de pantallas) |

## Cómo ejecutarlo en local

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Luego abrir http://127.0.0.1:8000. El panel de administración está en `/admin/`.

Pruebas automáticas (13 pruebas: flujo completo del MVP, calificaciones, mejoras de la iteración, de la evaluación heurística y de la prueba con usuarios simulados):

```
python manage.py test
```

## Datos de prueba (pruebas de usuario)

Para cargar usuarios, servicios y una reserva de ejemplo (se puede repetir sin duplicar datos):

```
python manage.py seed_demo
```

| Rol | Correo (o usuario) | Contraseña |
|---|---|---|
| Administrador | `admin_demo` | `Prueba123*` |
| Propietario | `propietario@petcare.test` (`propietario_demo`) | `Prueba123*` |
| Proveedor | `proveedor@petcare.test` (`proveedor_demo`) | `Prueba123*` |

Incluye tres proveedores (Patitas Felices en Chapinero, Huellitas Spa en Suba y VetCasa en Kennedy) con 8 servicios, una solicitud pendiente del propietario para su perro Max, un servicio ya finalizado con su reseña un paseo finalizado de su perra Luna, listo para calificar, y un paseo confirmado para hoy de su perro Rocky, que el proveedor puede marcar como finalizado (pruebas de usabilidad).

Solo para entornos de prueba: no ejecutar en un sitio de producción.

## Estado del MVP

| Historia | Descripción | Estado |
|---|---|---|
| HU-01 | Registro con rol | Hecha |
| HU-02 | Inicio y cierre de sesión | Hecha |
| HU-03 | Perfil del proveedor y publicación de servicios | Hecha |
| HU-04 | Búsqueda por tipo | Hecha |
| HU-05 | Filtros por zona y precio | Hecha |
| HU-06 | Perfil detallado del proveedor | Hecha |
| HU-07 | Solicitud de reserva | Hecha |
| HU-08 | Aceptar o rechazar solicitudes | Hecha |
| HU-09 | Estado, historial y cancelación | Hecha |
| HU-10 | Notificaciones (en plataforma y por correo) | Hecha |
| HU-11 | Calificación y reseña (el proveedor marca el servicio como finalizado y el propietario lo califica) | Hecha (Sprint 4) |

Otros requisitos pendientes: recuperar contraseña (RF-03) y registro de mascotas (RF-14). La moderación de usuarios, servicios y reseñas (RF-16) se hace desde `/admin/`.

## Iteración del Sprint 4 (Actividad 3)

- HU-11: calificación de 1 a 5 y reseña; promedio visible en la búsqueda, el perfil y el panel del proveedor.
- Guía de estilos aplicada al CSS: contraste del estado Pendiente y de los campos, foco visible, categorías en cuadrícula, botones de filtro en su propia fila.
- Precios con formato colombiano ($45.000 COP) y contador de resultados.
- Registro con consentimiento explícito de datos (RNF-07), rol con botones de opción y ayuda de contraseña corta.
- Validaciones: rango de precio invertido y hora pasada para reservas del mismo día.
- Después de ingresar, cada rol llega a su pantalla principal.
- Configuración por variables de entorno para publicar (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`).

## Pendiente para publicar (PythonAnywhere)

- Definir las variables de entorno `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` y `DJANGO_ALLOWED_HOSTS`.
- Ejecutar `collectstatic` (ya está definido `STATIC_ROOT`).
- Configurar un servicio real de correo (hoy los correos salen por consola).
- Ejecutar `migrate` en el servidor, que crea una base de datos nueva y vacía.

## Notas

- Los correos de notificación se imprimen en la consola durante el desarrollo.
- `db.sqlite3` y `.venv/` no se suben al repositorio.

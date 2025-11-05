# 📦 Importamos librerías necesarias
from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
import time
from coneccion_db import obtener_conexion  # ✅ Importamos tu función de conexión externa
from dotenv import load_dotenv

load_dotenv()

# 🚀 Inicializamos la aplicación Flask
app = Flask(__name__)

# ==============================
# 🧰 CONFIGURACIÓN GENERAL
# ==============================

# Clave secreta (para sesiones y flash)
app.secret_key = os.getenv("Jaft1734.") 

# Configuración de conexión a MySQL (PythonAnywhere)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    "mysql+pymysql://Jaft1734:Jaft1734.@Jaft1734.mysql.pythonanywhere-services.com/Jaft1734$general_portafolio"
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializamos SQLAlchemy
db = SQLAlchemy(app)

# ==============================
# 📁 CONFIGURACIÓN DE CARPETAS
# ==============================

# Extensiones permitidas para subir archivos
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    """Verifica si el archivo tiene una extensión válida"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Carpeta para imágenes de proyectos
UPLOAD_PROJECTS_FOLDER = os.path.join('static', 'img', 'proyectos')
app.config['UPLOAD_FOLDER'] = UPLOAD_PROJECTS_FOLDER
os.makedirs(UPLOAD_PROJECTS_FOLDER, exist_ok=True)

# Carpeta para imágenes de perfil ("Acerca de mí")
UPLOAD_PROFILE_FOLDER = os.path.join('static', 'img', 'perfil')
app.config['UPLOAD_PROFILE_FOLDER'] = UPLOAD_PROFILE_FOLDER
os.makedirs(UPLOAD_PROFILE_FOLDER, exist_ok=True)


# ==============================
# 🔌 RUTA DE PRUEBA DE CONEXIÓN
# ==============================

@app.route('/prueba_conexion')
def prueba_conexion():
    """Verifica que la base de datos esté conectando correctamente."""
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES;")
        tablas = cursor.fetchall()
        cursor.close()
        conn.close()
        return f"✅ Conexión exitosa. Tablas: {tablas}"
    else:
        return "❌ Error al conectar a la base de datos"


# ==============================
# 📊 MODELOS DE LA BASE DE DATOS
# ==============================

class Proyecto(db.Model):
    __tablename__ = 'proyectos'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    imagen = db.Column(db.String(255))
    link = db.Column(db.String(255))

class Acerca(db.Model):
    __tablename__ = 'acerca'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100))
    descripcion = db.Column(db.Text)
    frase1 = db.Column(db.String(255))
    frase2 = db.Column(db.String(255))
    foto = db.Column(db.String(255))

class Contacto(db.Model):
    __tablename__ = 'contacto'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), nullable=False)
    telefono = db.Column(db.String(20))
    mensaje = db.Column(db.Text, nullable=False)

class Habilidad(db.Model):
    __tablename__ = 'habilidades'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    icono = db.Column(db.String(100), nullable=False)
    clase = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(20), nullable=True)


# ==============================
# 🌐 RUTAS PÚBLICAS
# ==============================

@app.route('/')
def inicio():
    habilidades = Habilidad.query.all()
    return render_template('index.html', habilidades=habilidades)

@app.route('/acerca')
def acerca():
    usuario = Acerca.query.first()
    return render_template('acerca.html', usuario=usuario)

@app.route('/contacto', methods=['GET', 'POST'])
def contacto():
    if request.method == 'POST':
        nuevo = Contacto(
            nombre=request.form['nombre'],
            correo=request.form['correo'],
            telefono=request.form['telefono'],
            mensaje=request.form['mensaje']
        )
        db.session.add(nuevo)
        db.session.commit()
        flash('✅ Mensaje enviado correctamente', 'success')
        return redirect(url_for('contacto'))
    return render_template('contacto.html')

@app.route('/proyectos')
def mostrar_proyectos():
    proyectos = Proyecto.query.all()
    return render_template('proyectos.html', proyectos=proyectos)

@app.route('/habilidades')
def mostrar_habilidades():
    habilidades = Habilidad.query.all()
    return render_template('habilidades.html', habilidades=habilidades)


# ==============================
# 🔐 LOGIN ADMINISTRADOR
# ==============================

@app.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        usuario = request.form['usuario']
        password = request.form['password']

        admin_user = "johan"
        admin_password = "Jaft1734."

        if usuario == admin_user and password == admin_password:
            session['admin'] = True
            session['usuario'] = usuario
            return redirect(url_for('panel_admin'))
        else:
            flash('❌ Usuario o contraseña incorrectos', 'error')
            return redirect(url_for('admin_login'))
    return render_template('login.html')


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect('/')


# ==============================
# 🧑‍💻 PANEL DE ADMINISTRACIÓN
# ==============================

@app.route('/admin')
def panel_admin():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    proyectos = Proyecto.query.all()
    acerca = Acerca.query.first()
    contactos = Contacto.query.order_by(Contacto.id.desc()).all()
    return render_template('admin.html',
                           proyectos=proyectos,
                           acerca=acerca,
                           contactos=contactos,
                           proyectos_count=Proyecto.query.count(),
                           contactos_count=Contacto.query.count(),
                           habilidades_count=Habilidad.query.count())





# ============================
# 🧱 ADMIN: PROYECTOS
# ============================

@app.route('/admin/proyectos')
def admin_proyectos():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    proyectos = Proyecto.query.all()
    return render_template('admin_proyectos.html', proyectos=proyectos)

@app.route('/admin/agregar_proyecto', methods=['POST'])
def agregar_proyecto():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    imagen_path = None 

    if 'imagen' in request.files:
        archivo = request.files['imagen']
        if archivo.filename != '' and allowed_file(archivo.filename):
            filename = secure_filename(archivo.filename)
            
            # --- Corrección de Robustez de la Carpeta (Opcional pero recomendable) ---
            # Asegura que la ruta de guardado esté completa y que la carpeta exista
            target_folder = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
            if not os.path.exists(target_folder):
                os.makedirs(target_folder)
            
            # Guarda en la ruta del servidor
            save_path = os.path.join(target_folder, filename)
            archivo.save(save_path)
            
            # Guarda la ruta relativa para la DB (ej: img/proyectos/nombre.jpg)
            imagen_path = os.path.join('img', 'proyectos', filename).replace('\\', '/')
        elif archivo.filename != '':
            flash('❌ Tipo de archivo no permitido. Solo imágenes (png, jpg, jpeg, gif)', 'error')
            return redirect(url_for('admin_proyectos'))

    nuevo = Proyecto(
        titulo=request.form['titulo'],
        descripcion=request.form['descripcion'],
        imagen=imagen_path,
        # 🟢 CORRECCIÓN: El campo del formulario es 'enlace', no 'link'.
        link=request.form['enlace']
    )
    db.session.add(nuevo)
    db.session.commit()

    flash('✅ Proyecto agregado correctamente', 'success')
    return redirect(url_for('admin_proyectos'))



@app.route('/admin/editar_proyecto/<int:id>')
def editar_proyecto(id):
    """Ruta GET: Carga el formulario con los datos del proyecto."""
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    
    proyecto = Proyecto.query.get_or_404(id) 
    
    # 🧼 Se elimina el comentario de corrección, ya que el código es correcto.
    return render_template('admin_editar_proyecto.html', proyecto=proyecto)


@app.route('/admin/guardar_edicion_proyecto/<int:id>', methods=['POST'])
def guardar_edicion_proyecto(id):
    """Ruta POST: Procesa el formulario de edición y gestiona la nueva imagen."""
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    proyecto = Proyecto.query.get_or_404(id)

    # 1. Actualiza los campos de texto
    proyecto.titulo = request.form['titulo']
    proyecto.descripcion = request.form['descripcion']
    proyecto.link = request.form['enlace'] # Usa 'enlace' del formulario para el campo 'link' de la DB

    # 2. Manejo de la nueva imagen (campo 'imagen_nueva' del formulario)
    file = request.files.get('imagen_nueva')
    
    if file and file.filename != '':
        if not allowed_file(file.filename):
            flash('❌ Tipo de archivo no permitido para la actualización.', 'error')
            return redirect(url_for('editar_proyecto', id=id))
            
        # A. Eliminar la imagen antigua del servidor (si existe)
        if proyecto.imagen:
            # Crea la ruta completa del archivo antiguo
            old_path = os.path.join(app.root_path, 'static', proyecto.imagen)
            if os.path.exists(old_path):
                os.remove(old_path)
                
        # B. Guardar la nueva imagen
        filename = secure_filename(file.filename)
        
        # --- Corrección de Robustez de la Carpeta (Opcional pero recomendable) ---
        target_folder = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
        if not os.path.exists(target_folder):
            os.makedirs(target_folder)
            
        save_path = os.path.join(target_folder, filename)
        file.save(save_path)
        
        # C. Actualiza la ruta en la base de datos
        proyecto.imagen = os.path.join('img', 'proyectos', filename).replace('\\', '/')
    
    # 3. Guarda los cambios en la base de datos
    db.session.commit()
    
    flash('✅ Proyecto actualizado exitosamente.', 'success')
    return redirect(url_for('admin_proyectos'))


@app.route('/admin/eliminar_proyecto/<int:id>', methods=['GET', 'POST'])
def eliminar_proyecto(id):
    """Elimina un proyecto de la DB y su imagen del servidor."""
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    proyecto = Proyecto.query.get_or_404(id)
    
    # 1. Eliminar la imagen del servidor (si existe)
    if proyecto.imagen:
        # Crea la ruta completa del archivo
        file_path = os.path.join(app.root_path, 'static', proyecto.imagen)
        if os.path.exists(file_path):
            os.remove(file_path)

    # 2. Eliminar el registro de la DB
    db.session.delete(proyecto)
    db.session.commit()
    
    flash('🗑️ Proyecto eliminado.', 'info')
    return redirect(url_for('admin_proyectos'))

# ============================
# ✍️ ADMIN: ACERCA DE MÍ
# ============================

# =============================================
# 🔹 RUTA PARA VER SECCIÓN "ACERCA DE MÍ"
# =============================================
@app.route('/admin/acerca', methods=['GET'])
def admin_acerca():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    acerca = Acerca.query.first()
    return render_template('admin_acerca.html', acerca=acerca)


# =============================================
# 🔹 RUTA PARA EDITAR Y GUARDAR "ACERCA DE MÍ" (CONSOLIDADA)
# =============================================
@app.route('/admin/acerca/editar', methods=['GET', 'POST'])
def admin_editar_acerca():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    # Intenta obtener el registro existente
    acerca = Acerca.query.first()

    if request.method == 'POST':
        # --- 1. Obtener y preparar datos del formulario ---
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        # Usamos .get para asegurar que si el campo está vacío, sea una cadena vacía, no un error
        frase1 = request.form.get('frase1', '')
        frase2 = request.form.get('frase2', '')
        
        # --- 2. Crear o actualizar el objeto Acerca ---
        if not acerca:
            acerca = Acerca()
            db.session.add(acerca)
            
        acerca.nombre = nombre
        acerca.descripcion = descripcion
        acerca.frase1 = frase1
        acerca.frase2 = frase2

        # --- 3. Manejo de la subida de la foto ---
        if 'foto' in request.files and request.files['foto'].filename != '':
            archivo = request.files['foto']
            filename_original = archivo.filename

            # **Aquí necesitas tener definidas las funciones 'allowed_file' y usar 'secure_filename'**
            
            # (Asumo que tienes la función allowed_file definida, si no, usa la lógica de extensión de tu código original)
            if not allowed_file(filename_original):
                flash('❌ Formato de imagen no permitido.', 'error')
                return redirect(url_for('admin_editar_acerca'))

            # Generar un nombre seguro y único
            # Usaremos el nombre que generaste, pero lo hacemos con 'secure_filename' para ser más robustos
            extension = filename_original.rsplit('.', 1)[1].lower()
            nombre_archivo_seguro = secure_filename(f"acerca_{int(time.time())}.{extension}")
            
            # Define la ruta relativa para la DB (ej: 'img/nombre.jpg')
            # Si usas una subcarpeta específica (como 'img/perfil'), defínela aquí.
            # Aquí asumimos que va directamente a /static/img/
            foto_path_db = os.path.join('img', nombre_archivo_seguro).replace('\\', '/')
            
            # Eliminar la foto antigua (¡CRÍTICO!)
            if acerca.foto and os.path.exists(os.path.join(app.root_path, 'static', acerca.foto)):
                os.remove(os.path.join(app.root_path, 'static', acerca.foto))
                
            # Guardar la nueva foto
            ruta_guardado = os.path.join(app.root_path, 'static', foto_path_db)
            archivo.save(ruta_guardado)
            
            # Actualizar la DB con la nueva ruta
            acerca.foto = foto_path_db
        
        # --- 4. Guardar en la DB y redirigir ---
        db.session.commit()
        flash('✅ Información de "Acerca de mí" actualizada correctamente.', 'success')
        return redirect(url_for('admin_acerca'))

    # Si es GET, simplemente muestra el formulario con los datos cargados
    return render_template('admin_editar_acerca.html', acerca=acerca)




# ============================
# 📬 ADMIN: CONTACTOS
# ============================

@app.route('/admin/contactos')
def admin_contactos():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    
    # 1. Realiza la consulta a la base de datos para obtener los mensajes
    # (Asumiendo que tu modelo se llama Contacto)
    mensajes = Contacto.query.order_by(Contacto.id.desc()).all() 
    
    # 2. 🛑 PUNTO CRÍTICO: Debes nombrar la variable como 'contactos'
    return render_template('admin_contactos.html', contactos=mensajes)



@app.route('/admin/eliminar_mensaje/<int:id>')
def eliminar_mensaje(id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    mensaje = Contacto.query.get(id)
    if mensaje:
        db.session.delete(mensaje)
        db.session.commit()
    flash('🗑️ Mensaje eliminado', 'info')
    return redirect(url_for('admin_contactos'))



# ============================
# ⚡ ADMIN: HABILIDADES
# ============================


# 🚨 ¡IMPORTANTE! Revisa tu archivo app.py y asegúrate de que ESTA sea la única definición.

@app.route('/admin_habilidades', methods=['GET', 'POST'])
def admin_habilidades():
    # 1. Seguridad
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    # 2. LÓGICA POST (AGREGAR HABILIDAD)
    if request.method == 'POST':
        # Asegúrate de que Habilidad y db estén definidos en tu archivo.
        nueva_habilidad = Habilidad(
            titulo=request.form.get('titulo'),
            descripcion=request.form.get('descripcion'),
            icono=request.form.get('icono'),
            clase=request.form.get('clase'),
            color=request.form.get('color')
        )
        
        db.session.add(nueva_habilidad)
        db.session.commit()
        flash('✅ Habilidad guardada con éxito.', 'success')
        
        return redirect(url_for('admin_habilidades'))

    # 3. LÓGICA GET (MOSTRAR LA PÁGINA Y LA LISTA)
    # El código para obtener las habilidades de la base de datos
    habilidades = Habilidad.query.all() 
    return render_template('admin_habilidades.html', habilidades=habilidades)


@app.route('/admin/habilidades/agregar', methods=['POST'])
def agregar_habilidad():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    nueva = Habilidad(
        titulo=request.form['titulo'],
        descripcion=request.form['descripcion'],
        icono=request.form['icono'],
        clase=request.form['clase'],
        color=request.form['color']  # 🟢 nuevo
    )
    db.session.add(nueva)
    db.session.commit()
    flash("✅ Habilidad agregada con éxito.")
    return redirect(url_for('admin_habilidades'))



@app.route('/admin/habilidades/eliminar/<int:id>')
def eliminar_habilidad(id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    habilidad = Habilidad.query.get_or_404(id)
    db.session.delete(habilidad)
    db.session.commit()
    flash("🗑️ Habilidad eliminada correctamente.")
    return redirect(url_for('admin_habilidades'))




# ASEGÚRATE de que esta función esté presente en app.py, NO comentada, y BIEN ESCRITA.

@app.route('/admin/habilidades/editar/<int:id>', methods=['GET', 'POST'])
def editar_habilidad(id):  # <-- EL NOMBRE DE LA FUNCIÓN DEBE COINCIDIR EXACTAMENTE
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    habilidad = Habilidad.query.get_or_404(id)

    if request.method == 'POST':
        # ... lógica de actualización aquí ...
        db.session.commit()
        flash("✅ Habilidad actualizada con éxito.", 'success')
        return redirect(url_for('admin_habilidades'))

    return render_template('editar_habilidad.html', habilidad=habilidad)

# ============================
# 🏁 EJECUCIÓN
# ============================

if __name__ == '__main__':
    app.run(debug=True)

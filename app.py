from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
# Configuracion de la base de datos SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///biblioteca.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Tabla intermedia: libro_genero para relación N-M entre Libro y Genero
libro_genero = db.Table('libro_genero',
    db.Column('libro_id', db.Integer, db.ForeignKey('libros.id'), primary_key=True),
    db.Column('genero_id', db.Integer, db.ForeignKey('generos.id'), primary_key=True)
)

# Tabla: Autor
class Autor(db.Model):
    __tablename__ = "autores"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    nacionalidad = db.Column(db.String(100))

    libros = db.relationship('Libro', back_populates='autor', cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Autor: {self.nombre} ({self.nacionalidad})>"

# Tabla: Libro
class Libro(db.Model):
    __tablename__ = "libros"
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    anio = db.Column(db.Integer)
    # Llave foranea 
    autor_id = db.Column(db.Integer, db.ForeignKey('autores.id'), nullable=False)

    # Relacion con Autor
    autor = db.relationship('Autor', back_populates='libros')
    # Relacion con Genero
    generos = db.relationship('Genero', secondary=libro_genero, back_populates='libros')

    def __repr__(self):
        return f"<Libro: '{self.titulo}' ({self.anio})>"

# Tabla: Genero
class Genero(db.Model):
    __tablename__ = "generos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)

    # Relacion con Libro
    libros = db.relationship('Libro', secondary=libro_genero, back_populates='generos')

    def __repr__(self):
        return f"<Genero: {self.nombre}>"


# =============================
# 3. FUNCIONES CRUD

def init_db():
    """Crea las tablas en la base de datos."""
    with app.app_context():
        db.create_all()
        print("\nBase de datos 'biblioteca.db' creada exitosamente")

def insertar_datos():
    """Insertamos 3 autores, 5 libros y 4 generos con sus asosiaciones."""
    with app.app_context():
        # Evitamos duplicados 
        if Autor.query.first():
            print("Los datos ya existen en la base de datos")
            return

        # 4 Generos
        g_filosofia = Genero(nombre="Filosofía")
        g_ficcion = Genero(nombre="Ficción")
        g_existencialismo = Genero(nombre="Existencialismo")
        g_psicologico = Genero(nombre="Psicológico")
        db.session.add_all([g_filosofia, g_ficcion, g_existencialismo, g_psicologico])

        # 3 Autores filosoficos
        a_dostoievski = Autor(nombre="Fiódor Dostoievski", nacionalidad="Rusa")
        a_camus = Autor(nombre="Albert Camus", nacionalidad="Francesa")
        a_kafka = Autor(nombre="Franz Kafka", nacionalidad="Austrohungara")
        db.session.add_all([a_dostoievski, a_camus, a_kafka])

        # 5 Libros con autores y generos
        l1 = Libro(titulo="Crimen y castigo", anio=1866, autor=a_dostoievski)
        l1.generos.extend([g_filosofia, g_psicologico, g_ficcion])

        l2 = Libro(titulo="Los hermanos Karamazov", anio=1880, autor=a_dostoievski)
        l2.generos.extend([g_filosofia, g_psicologico])

        l3 = Libro(titulo="El extranjero", anio=1942, autor=a_camus)
        l3.generos.extend([g_filosofia, g_existencialismo, g_ficcion])

        l4 = Libro(titulo="El mito de Sisifo", anio=1942, autor=a_camus)
        l4.generos.extend([g_filosofia, g_existencialismo])

        l5 = Libro(titulo="La metamorfosis", anio=1915, autor=a_kafka)
        l5.generos.extend([g_ficcion, g_existencialismo, g_psicologico])

        db.session.add_all([l1, l2, l3, l4, l5])
        db.session.commit()
        print("\nDatos insertados:")
        print("Autores: Dostoievski, Camus, Kafka")
        print("Géneros: Filosofía, Ficción, Existencialismo, Psicológico")
        print("Libros: 5 libros con sus géneros asignados")

def consultar_datos():
    """Lista autores con sus libros, y géneros con sus libros"""
    with app.app_context():
        
        print("\nAUTORES Y SUS LIBROS")
        for autor in Autor.query.all():
            print(f"\n Autor: {autor.nombre} [{autor.nacionalidad}]")
            if autor.libros:
                for libro in autor.libros:
                    generos_str = ", ".join([g.nombre for g in libro.generos])
                    print(f"    - {libro.titulo} ({libro.anio}) - Generos: {generos_str}")
            else:
                print("    (Sin libros)")

        print("  GÉNEROS Y SUS LIBROS")
        for gen in Genero.query.all():
            print(f"\nGenero: {gen.nombre}")
            if gen.libros:
                for libro in gen.libros:
                    print(f" - {libro.titulo} (de {libro.autor.nombre})")
            else:
                print("    (Sin libros)")
        print()

def actualizar_datos():
    """Actualiza el titulo de un libro."""
    with app.app_context():
        libro = Libro.query.filter_by(titulo="La metamorfosis").first()
        if libro:
            titulo_anterior = libro.titulo
            libro.titulo = "La metamorfosis (Die Verwandlung)"
            db.session.commit()
            print(f"\n Libro actualizado:")
            print(f"   Antes : '{titulo_anterior}'")
            print(f"   Ahora : '{libro.titulo}'")

def eliminar_datos():
    """Elimina un autor. Sus libros se eliminan en cascada automaticamente"""
    with app.app_context():
        autor = Autor.query.filter_by(nombre="Franz Kafka").first()
        if autor:
            nombre = autor.nombre
            libros_del_autor = [l.titulo for l in autor.libros]
            db.session.delete(autor)
            db.session.commit()
            print(f"\n Autor eliminado: '{nombre}'")
            print(f"   Libros eliminados en cascada: {libros_del_autor}")

# EJECUCION PRINCIPAL
if __name__ == "__main__":
    # 1 Crear base de datos
    init_db()
    # 2 Insertar datos de prueba
    insertar_datos()
    # 3 Consultar: Autores con libros, Géneros con libros
    print("\n--- CONSULTA INICIAL ---")
    consultar_datos()
    # 4 Actualizar el titulo de un libro
    actualizar_datos()
    # 5 Eliminar un autor (sus libros se eliminan en cascada)
    eliminar_datos()
    # 6 Consulta final para verificar los cambios
    print("\nCONSULTA FINAL (despues de actualizar y eliminar)")
    consultar_datos()

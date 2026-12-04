import os
from flask import Flask, flash, render_template, request, url_for, redirect, session
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import InputRequired, DataRequired, Email, Length, EqualTo
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mysqldb import MySQL
from dotenv import load_dotenv
from config_server import Config #Aquí importa las configuraciones y los archivos de config_sesrver

app= Flask(__name__)
app.config.from_object(Config) #Aqui las aplica

database = MySQL(app)

@app.route('/')
def index():

    inicio = database.connection.cursor()
    iSQL = "SELECT * FROM entradas LIMIT 50"
    inicio.execute(iSQL)
    total_entradas = inicio.fetchall()

    posts=[]

    if total_entradas:
        for campo in total_entradas:
            posts.append({
                "pTitulo": campo[1],
                "pCuerpo": campo[2],
                "pFecha": campo[3],
                "pAutor": campo[4]
            })
    else:
        post=None
    
    return render_template('home.html', indice=posts)

class Registro(FlaskForm):
    rNombre = StringField("Nombre", validators=[Length(min=3, max=50, message="Ingrese un nombre válido")])
    rApellidos = StringField("Apellido", validators=[Length(min=3, max=50, message="Ingrese un apellido válido")])
    rCorreo = StringField("Correo", validators=[InputRequired(), Email()])
    rPass = PasswordField("Contraseña", validators=[InputRequired(), Length(min=8)])
    rConfirm = PasswordField("Confirme la contraseña", validators=[EqualTo("rPass", message="Las contraseñas deben ser iguales")])
    rSubmit = SubmitField("Registrarse")

@app.route('/registro', methods=["GET", "POST"])
def registro():
    formR = Registro()

    if formR.validate_on_submit():
        inNombre = formR.rNombre.data
        inApellidos = formR.rApellidos.data
        inCorreo = formR.rCorreo.data
        inPass = formR.rPass.data
        inConfirm = formR.rConfirm.data

        values = f"Nombre: {inNombre} Apellidos: {inApellidos} Correo: {inCorreo} Pass: {inPass} Confirm: {inConfirm}"
        if inPass == inConfirm:
            password_hasheada = generate_password_hash(inPass)

            sqlCrearUsuario = "INSERT INTO usuarios(uNombre, uApellido, uCorreo, uPass) VALUES (%s, %s, %s, %s);"
            crearUsuario = database.connection.cursor()
            crearUsuario.execute(sqlCrearUsuario,(inNombre,inApellidos,inCorreo, password_hasheada))
            database.connection.commit()
            crearUsuario.close()
            return redirect("login")
    return render_template('registro.html', form=formR)

class Login(FlaskForm):
    lCorreo = StringField("Correo", validators=[InputRequired(), Email()])
    lPass = PasswordField("Contraseña", validators=[InputRequired(), Length(min=8)])
    lSubmit = SubmitField("Iniciar sesión")

@app.route('/login', methods=["GET","POST"])
def login():
    formL = Login()

    msj = 'no data'
    if formL.validate_on_submit():
            lUser = formL.lCorreo.data
            lContra = formL.lPass.data
    
            if lUser and lContra:
                lSQL = "SELECT uNombre, uApellido, uCorreo, uPass FROM usuarios WHERE uCorreo = %s"

                logCon = database.connection.cursor()
                logCon.execute(lSQL, (lUser,))
                resLogin = logCon.fetchone()
                if resLogin:
                    passDB = resLogin[3]
                    if check_password_hash(passDB, lContra):
                        session['nameUser']=resLogin[0]
                        session['emailUser']=resLogin[2]

                        flash("Bienvenido", "success")
                        return redirect(url_for('perfil'))
                    else:
                        flash("Usario o contraseña incorrecta", "warning")
            else:
                flash("Ingrese los datos completos", "warning")

            return render_template('login.html', msj=msj, logform=formL)
    return render_template('login.html', logform=formL)

@app.route('/perfil')
def perfil():
    if 'emailUser' not in session:
        return redirect(url_for('login'))

    consulta_perfil = database.connection.cursor()
    sqlConsulta = "SELECT * FROM usuarios where uCorreo = %s"
    consulta_perfil.execute(sqlConsulta, (session['emailUser'],))

    res_consulta = consulta_perfil.fetchone()

    Usuarios=[]

    if res_consulta:
        Usuarios.append({
                "uNombre" : res_consulta[1],
                "uApellidos" : res_consulta[2],
                "uCorreo" : res_consulta[3]
            })
    else:
        Usuarios = None

    consulta_perfil.close()
    return render_template('perfil.html', datos=Usuarios)

class Entrada(FlaskForm):
    pTitulo = StringField("Título", validators=[Length(max=50, message="Ingrese un título válido")])
    pCont = TextAreaField("Entrada de post", validators=[InputRequired(), Length(min=1, message="Este campo no puede estar vacío")])
    pSubmit = SubmitField("Crear entrada")

@app.route('/post', methods=["GET", "POST"])
def post():
    formp = Entrada()

    if 'emailUser' not in session:
        return redirect(url_for('login'))
    
    if formp.validate_on_submit():
        pTitle = formp.pTitulo.data
        pCuerpo = formp.pCont.data
        pAutor = session['emailUser']
    
        pSQL = "INSERT INTO entradas (eTitulo, eCont, eUser) VALUES (%s, %s, %s)"
        crear_entrada = database.connection.cursor()
        crear_entrada.execute(pSQL, (pTitle, pCuerpo, pAutor))
        database.connection.commit()
        crear_entrada.close()

        return redirect(url_for('index'))
    return render_template('post.html', postform=formp)

@app.route('/contacto')
def contacto():
    return render_template('contacto.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/admblog')
def admblog():
    return render_template('admblog.html')

if __name__=='__main__':
    app.run(host="0.0.0.0", port=8080, debug=True)

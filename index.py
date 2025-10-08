from flask import Flask, after_this_request, render_template, request
from werkzeug.utils import secure_filename
from num2words import num2words
import g15_engine
import os

app = Flask(__name__)

filename = None

imp_error = []
total_lst = []
total_dto_lst = []
total_menos_dto_lst = []
total_art_iva_lst = []
total_art_no_iva_lst = []
total_cant_iva_lst = []

app.config["UPLOAD_FOLDER"] = "static/upload"

@app.route('/')
def home():
    return render_template('/home.html')

@app.route('/upload', methods=['POST'])
def upload():
    def comparar(lectura, calculo, num_linea, parte, num):
        # Función para la comparación de valores.
        if lectura != calculo:
            error_txt("Error en la linea " + str(num_linea).ljust(4) + " Se realizo el siguiente cambio:   ".ljust(10) + str(lectura).ljust(10) + " >   " + str(calculo))
            correc(parte, num, num_linea - 1, calculo)
    def error_txt(texto):
    # Función para el almacenaje de lineas a imprimir en el archivo de error.
        imp_error.append(texto)
    def correc(parte, num, num_linea, nuevo_valor):
        # Función para la corrección de las cifras incorrectas.
        parte.pop(num)
        parte.insert(num, str(nuevo_valor) + ('\n' if num == len(parte) else ''))
        parte = '|'.join(parte)
        contenido.pop(num_linea)
        contenido.insert(num_linea, parte)
    def archivo_corregido():
        # Funcion para la creación del archivo corregido.
        root_2 = os.path.join("static", "download", f"FA{H1F_parte[3]} Corregido.txt")
        with open(root_2, "w", encoding="utf-8") as archivo:
            archivo.write("".join([str(item) for item in contenido]))

    txt_file = request.files['txt']
    print(txt_file)
    filename = secure_filename(txt_file.filename)
    if filename.endswith('.txt'):
        root = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        txt_file.save(root)
    else:
        return 'El archivo cargado no es valido.'
    with open(root, 'r', encoding=str(g15_engine.codec(root))) as file:
        contenido = file.readlines()
    os.remove(root)

    for num_linea, linea in enumerate(contenido, 1):
        if '[D1F_Detalle]' in linea:
            D1F_parte = linea.split('|')

            art_total = g15_engine.roundHD(D1F_parte[8], 2)
            art_dto = g15_engine.roundHD(D1F_parte[9], 2)

            total_lst.append(art_total)
            total_dto_lst.append(art_dto)

        if '[D2F_ImpTrasladosTraslado]' in linea:
            D2F_parte = linea.split('|')

            art_total_menos_dto = g15_engine.roundHD(D2F_parte[1], 2)
            art_iva_porcentaje = g15_engine.roundHD(D2F_parte[4], 2)
            art_iva_cant = g15_engine.roundHD(D2F_parte[5], 2)

            if str(art_iva_porcentaje) == "0.16":
                total_art_iva_lst.append(art_total_menos_dto)
            else:
                total_art_no_iva_lst.append(art_total_menos_dto)

            total_menos_dto_lst.append(art_total_menos_dto)
            total_cant_iva_lst.append(art_iva_cant)

        if '[I1F_Impuestos]' in linea:
            I1F_parte = linea.split('|')

            total_cant_iva = g15_engine.roundHD(I1F_parte[2], 2)

            comparar(total_cant_iva, sum(total_cant_iva_lst), num_linea, I1F_parte, 2)

        if '[I3F_Trasladado]|002|Tasa|0.00' in linea:
            I3F00_parte = linea.split('|')

            total_art_no_iva = g15_engine.roundHD(I3F00_parte[5], 2)

            comparar(total_art_no_iva, sum(total_art_no_iva_lst), num_linea, I3F00_parte, 5)

        if '[I3F_Trasladado]|002|Tasa|0.16' in linea:
            I3F16_parte = linea.split('|')

            total_cant_iva_2 = g15_engine.roundHD(I3F16_parte[4], 2)
            total_art_iva = g15_engine.roundHD(I3F16_parte[5], 2)

            comparar(total_cant_iva_2, sum(total_cant_iva_lst), num_linea, I3F16_parte, 4)
            comparar(total_art_iva, sum(total_art_iva_lst), num_linea, I3F16_parte, 5)

        if '[SC_Sumario]' in linea:
            SC_parte = linea.split('|')

            total = g15_engine.roundHD(SC_parte[1], 2)
            total_dto = g15_engine.roundHD(SC_parte[2], 2)
            total_cant_iva_3 = g15_engine.roundHD(SC_parte[7], 2)
            total_menos_dto_mas_iva = g15_engine.roundHD(SC_parte[9], 2)
            total_menos_dto = g15_engine.roundHD(SC_parte[10], 2)

            total_menos_dto_mas_iva_temp = (sum(total_lst) - sum(total_dto_lst)) + sum(total_cant_iva_lst)
            
            comparar(total, sum(total_lst), num_linea, SC_parte, 1)
            comparar(total_dto, sum(total_dto_lst), num_linea, SC_parte, 2)
            comparar(total_cant_iva_3, sum(total_cant_iva_lst), num_linea, SC_parte, 7)
            comparar(total_menos_dto_mas_iva, total_menos_dto_mas_iva_temp, num_linea, SC_parte, 9)
            comparar(total_menos_dto, sum(total_menos_dto_lst), num_linea, SC_parte, 10)

    for num_linea, linea in enumerate(contenido, 1):
        if '[H1F_Comprobante]' in linea:
            H1F_parte = linea.split('|')

            total_2 = g15_engine.roundHD(H1F_parte[7], 2)
            total_dto_2 = g15_engine.roundHD(H1F_parte[8], 2)
            total_menos_dto_mas_iva_2 = g15_engine.roundHD(H1F_parte[11], 2)

            total_menos_dto_mas_iva_temp = (sum(total_lst) - sum(total_dto_lst)) + sum(total_cant_iva_lst)

            comparar(total_2, sum(total_lst), num_linea, H1F_parte, 7)
            comparar(total_dto_2, sum(total_dto_lst), num_linea, H1F_parte, 8)
            comparar(total_menos_dto_mas_iva_2, total_menos_dto_mas_iva_temp, num_linea, H1F_parte, 11)

        elif '[H1C_Comprobante]' in linea:
            H1C_parte = linea.split('|')

            # Variables de la segunda linea de la factura
            total_menos_descuento_mas_iva_texto = str(H1C_parte[30])
            
            # Calculos para la comparacíon de texto escrito.
            num_temp = total_menos_dto_mas_iva_temp
            num_texto = int(num_temp)
            texto_2 = num2words(num_texto, lang='es', to='cardinal')
            decimal_texto = (num_temp - num_texto) * 100
            decimal_texto_2 = str(int(decimal_texto)) + "/100 M.N."
            texto_completo = texto_2.capitalize() + " con " + decimal_texto_2

            # Comparación entre Lecturas y Calculos
            comparar(total_menos_descuento_mas_iva_texto, texto_completo, num_linea, H1C_parte, 30)
    archivo_corregido()
    root_3 = os.path.join("static", "download", f"{filename[:-4]} Corregido.txt")
    return render_template("download.html", file_path=root_3)

if __name__ == '__main__':
    app.run(debug=True)
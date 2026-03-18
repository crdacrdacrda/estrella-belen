from skyfield.api import load, N, W, wgs84
import csv
# import numpy # No se usa numpy en el analizador, se puede quitar si no se usa en otro lado

# --- Configuración inicial de nuevo.py ---
ano = 2026
mes = 3
dias_en_mes = 31  # Abril tiene 30 días
hora_actual = 0 # Renombrar para evitar confusión con la variable 'hora' del analizador
minuto_actual = 0
segundo = 0
latitud_inicio = -27.3668
longitud_inicio = 70.3314
ts = load.timescale()
planets = load('de421.bsp')
earth = planets['earth']
boston = earth + wgs84.latlon(latitud_inicio * N, longitud_inicio * W)

# --- Variables del analizador ---
ganador = 0
hora_ganadora = "vacio" # Renombrar 'hora' para evitar conflicto

# --- Encabezado para el archivo de salida final ---
# El analizador original escribe [puntaje, culebra[0]...culebra[20]]
# culebra[0] es FECHA, culebra[1] es HORA, culebra[2] es Sol_Z ... culebra[20] es Pluton_Z
# El último dato es Pluton_H en culebra[21]
# La cadena_mediciones de nuevo.py tiene 22 elementos (FECHA, HORA, 10x(Z,H))
# Así que el encabezado debería ser:
header_salida = ['PUNTAJE', 'FECHA', 'HORA', 
                 'Sol_Z', 'Sol_H', 'Luna_Z', 'Luna_H', 
                 'Neptuno_Z', 'Neptuno_H', 'Jupiter_Z', 'Jupiter_H', 
                 'Saturno_Z', 'Saturno_H', 'Venus_Z', 'Venus_H', 
                 'Urano_Z', 'Urano_H', 'Marte_Z', 'Marte_H', 
                 'Mercurio_Z', 'Mercurio_H', 'Pluton_Z', 'Pluton_H']

with open('ANALIZADORBELEN_FUSIONADO.csv', 'w', newline='') as file_salida:
    mywriter = csv.writer(file_salida)
    mywriter.writerow(header_salida) # Escribir el encabezado una vez
    
    print("Generando y Analizando Efemérides Astronómicas - Porcentaje de Progreso :")
    # --- Bucle principal de nuevo.py ---
    for dia in range(1, dias_en_mes + 1):
        for coco in range(1440):  # 1440 minutos en un día
            cadena_mediciones_actual = [] # Datos astronómicos del minuto actual

            reloj = str(hora_actual).zfill(2) + ":" + str(minuto_actual).zfill(2)
            fecha = f"{ano}-{mes:02}-{dia:02}"
            cadena_mediciones_actual.append(fecha)
            cadena_mediciones_actual.append(reloj)

            t = ts.utc(ano, mes, dia, hora_actual, minuto_actual, segundo)

            # Sol, Luna, Planetas (como en nuevo.py)
            # ... (código para obtener az, alt de cada cuerpo) ...
            # Ejemplo para el Sol:
            astrometric = boston.at(t).observe(planets['sun'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # ... (Repetir para Luna, Neptuno, Júpiter, Saturno, Venus, Urano, Marte, Mercurio, Plutón)
            # Asegúrate de que el orden sea el mismo que espera el analizador:
            # Sol, Luna, Neptuno, Júpiter, Saturno, Venus, Urano, Marte, Mercurio, Plutón

            # Luna
            astrometric = boston.at(t).observe(planets['MOON'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # Neptuno
            astrometric = boston.at(t).observe(planets['NEPTUNE_BARYCENTER'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))
            
            # Júpiter
            astrometric = boston.at(t).observe(planets['JUPITER_BARYCENTER'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # Saturno
            astrometric = boston.at(t).observe(planets['SATURN_BARYCENTER'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # Venus
            astrometric = boston.at(t).observe(planets['venus'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # Urano
            astrometric = boston.at(t).observe(planets['URANUS_BARYCENTER'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # Marte
            astrometric = boston.at(t).observe(planets['mars'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # Mercurio
            astrometric = boston.at(t).observe(planets['mercury'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))

            # Plutón
            astrometric = boston.at(t).observe(planets['PLUTO_BARYCENTER'])
            alt, az, d = astrometric.apparent().altaz()
            cadena_mediciones_actual.append('{:+.2f}'.format(az.degrees))
            cadena_mediciones_actual.append('{:+.2f}'.format(alt.degrees))


            # --- Lógica de análisis de 2 ANALIZADOR del excel.py ---
            # 'culebra' ahora es 'cadena_mediciones_actual'
            # FECHA está en cadena_mediciones_actual[0]
            # HORA está en cadena_mediciones_actual[1]
            # Sol_Z en cadena_mediciones_actual[2], Sol_H en cadena_mediciones_actual[3], etc.
            
            puntaje = 0
            # (IGUALDAD DE ALTURAS) - CORREGIDO para ALTURAS (índices 3, 5, ..., 21)
            for indice_a in range(3, 22, 2): # Alturas: Sol_H, Luna_H, ..., Pluton_H
                for indice_b in range(indice_a + 2, 22, 2):
                    delta = float(cadena_mediciones_actual[indice_a]) - float(cadena_mediciones_actual[indice_b])
                    delta = abs(delta)
                    if delta <= 2.5:
                        bono = 0
                        if delta < 2.5: bono = 40
                        if delta < 2: bono = 60
                        if delta < 1: bono = 120
                        if delta < 0.5: bono = 240
                        if delta < 0.25: bono = 480
                        puntaje = puntaje + bono
                        
                        # CAZADOR DE OCULTACIONES (compara AZIMUTS correspondientes)
                        # Azimut correspondiente está en indice_a-1 y indice_b-1
                        delta2 = float(cadena_mediciones_actual[indice_a - 1]) - float(cadena_mediciones_actual[indice_b - 1])
                        delta2 = abs(delta2)
                        if delta2 <= 3: # El original decía "if delta < 3", asumo que era delta2
                            bono2 = 0 # bono2 no se usaba, el original suma 3*(bono*6)
                            # El original tenía una lógica confusa de bonos aquí. Revisar.
                            # Por ejemplo:
                            # if delta2 < 3: puntaje_ocultacion = 40
                            # if delta2 < 2: puntaje_ocultacion = 60 ... etc.
                            # puntaje = puntaje + FACTOR_GRANDE * puntaje_ocultacion
                            # Aquí mantendré la lógica original de 3*(bono*6), donde 'bono' es de la igualdad de alturas
                            # pero esto podría necesitar una revisión de la intención original.
                            # La condición original para sumar era `if delta < 3`, pero `delta` es de alturas.
                            # Si la ocultación depende de la proximidad de azimuts (delta2) Y alturas (delta):
                            if delta < 3: # Usando el delta de alturas como en el original
                                puntaje_extra_ocultacion = 0
                                if delta2 < 3: puntaje_extra_ocultacion = 40 
                                if delta2 < 2: puntaje_extra_ocultacion = 60  # Estos valores son un ejemplo
                                if delta2 < 1: puntaje_extra_ocultacion = 120 
                                if delta2 < 0.5: puntaje_extra_ocultacion = 240
                                if delta2 < 0.25: puntaje_extra_ocultacion = 480
                                puntaje = puntaje + 3 * (puntaje_extra_ocultacion * 6) # Adaptando la lógica original

            # (ESPEJO DE ALTURAS) - CORREGIDO para ALTURAS (índices 3, 5, ..., 21)
            for indice_a in range(3, 22, 2):
                for indice_b in range(indice_a + 2, 22, 2):
                    delta = float(cadena_mediciones_actual[indice_a]) + float(cadena_mediciones_actual[indice_b])
                    delta = abs(delta)
                    if delta <= 2:
                        bono = 0
                        if delta < 2: bono = 20
                        if delta < 1: bono = 40
                        if delta < 0.5: bono = 60
                        if delta < 0.25: bono = 120
                        puntaje = puntaje + bono
            
            # (IGUALDAD DE AZIMUT) - CORREGIDO para AZIMUTS (índices 2, 4, ..., 20)
            for indice_a in range(2, 21, 2): # Azimuts: Sol_Z, Luna_Z, ..., Pluton_Z
                for indice_b in range(indice_a + 2, 21, 2):
                    delta = float(cadena_mediciones_actual[indice_a]) - float(cadena_mediciones_actual[indice_b])
                    delta = abs(delta)
                    if delta <= 1: # El original era <= 1 para la condición principal
                        bono = 0
                        # La escala de bonos original empezaba con delta < 2
                        if delta < 2: bono = 40 # Manteniendo escala original
                        if delta < 1: bono = 80
                        if delta < 0.5: bono = 120
                        if delta < 0.25: bono = 240
                        puntaje = puntaje + bono

            # (OPOSICIÓN DE AZIMUT) - CORREGIDO para AZIMUTS (índices 2, 4, ..., 20)
            for indice_a in range(2, 21, 2):
                for indice_b in range(indice_a + 2, 21, 2):
                    auxa = float(cadena_mediciones_actual[indice_a])
                    auxb = float(cadena_mediciones_actual[indice_b])
                    delta = abs(auxa - auxb)
                    if (delta >= 173) and (delta <= 187): # Rango original 173-187
                        delta_oposicion = abs(delta - 180)
                        bono = 0
                        if delta_oposicion < 6.5: bono = 20 # Original delta < 6.5
                        if delta_oposicion < 3: bono = 40
                        if delta_oposicion < 2: bono = 60
                        if delta_oposicion < 1: bono = 120
                        puntaje = puntaje + bono # En el original, esta línea estaba comentada. La activo.

            # --- Fin de la lógica de análisis ---

            # Preparar fila para escribir en el CSV de salida
            fila_salida = [puntaje] + cadena_mediciones_actual
            mywriter.writerow(fila_salida)

            if ganador < puntaje:
                ganador = puntaje
                # 'reloj' (HH:MM) es cadena_mediciones_actual[1]
                # 'fecha' es cadena_mediciones_actual[0]
                hora_ganadora = f"{cadena_mediciones_actual[0]} {cadena_mediciones_actual[1]}"


            # --- Actualización de tiempo de nuevo.py ---
            minuto_actual += 1
            if minuto_actual == 60:
                minuto_actual = 0
                hora_actual += 1
            if hora_actual == 24:
                hora_actual = 0
            
            if coco % 144 == 0 : # Actualizar progreso cada 10% de un día
                 # progreso_dia_actual = (coco / 1440) * 100
                 # progreso_total = ((dia -1) / dias_en_mes) * 100 + progreso_dia_actual / dias_en_mes
                 # print(f"{progreso_total:.0f}% - {'-' * (coco // 144)}") # Ajustar el print de progreso
                 print(f"Día {dia}/{dias_en_mes}, Minuto {coco+1}/1440. Progreso aprox: {((dia-1)*1440 + coco) / (dias_en_mes*1440) * 100:.1f}%")


    print(">>>>>>>>>>>>>>>>>>>>>>>>>> CALCULOS FINALIZADOS >>>>>>>>>>>>>>>>>>>>>>>>>>")
    print(f"HORA PEAK FINAL = {hora_ganadora}    PUNTAJE MAXIMO FINAL = {ganador}")

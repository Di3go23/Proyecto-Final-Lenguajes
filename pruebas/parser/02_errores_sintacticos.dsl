# Prueba del parser (P2): 4 errores sintácticos en un solo programa.
# El parser los reporta todos y reconoce las instrucciones correctas.
SET x = ;              # error 1: falta la expresión
AVANZAR 5;
COMER (2 + 1;          # error 2: falta el paréntesis de cierre
ESTADO;
IF km > 5 THEN
  MOSTRAR km + * 3;    # error 3: dos operadores seguidos
ENDIF
DESCANSAR;
TRABAJAR 2             # error 4: falta el ';' (se detecta en la línea siguiente)
EVENTO TRANQUE;
ESTADO;

# Prueba del parser (P2): usa todos los comandos y estructuras
// y expresiones con precedencia y paréntesis
SET meta = 30;
SET porcion = 1 + 1;
COMPRAR 2 * 3 - 1;
REPEAT 2 TIMES
  IF energia > 40 AND NOT (km >= meta) THEN
    AVANZAR 5;
  ELSE
    BEGIN
      DESCANSAR;
      COMER porcion;
    END
  ENDIF
ENDREPEAT
IF dinero < 10 OR comida == 0 THEN
  TRABAJAR 2;
ENDIF
EVENTO LLUVIA;
MOSTRAR "Faltan " ;
MOSTRAR meta - km;
ESTADO;

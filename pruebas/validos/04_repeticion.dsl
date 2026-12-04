SET tramo = 5;
REPEAT 6 TIMES
  BEGIN
    AVANZAR tramo;
    // Tras ganar, el cuerpo se interrumpe inmediatamente.
    DESCANSAR;
  END
ENDREPEAT

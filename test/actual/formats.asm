DEMO    START   0
        CLEAR   X
        CLEAR   A
        FIX
        RMO     A,S
        +JSUB   SUBR
        STCH    BUF,X
        J       @PTR
        RSUB
SUBR    RSUB
BUF     RESB    4
PTR     WORD    0
        END
MAIN    START   4000
FIRST   +LDB    #TOTAL
        BASE    TOTAL
        CLEAR   X
        LDT     #6
LOOP    LDCH    SRC,X
        STCH    DEST,X
        TIXR    T
        JLT     LOOP
        +JSUB   SHOW
        LDA     =C'EOF'
        STA     TOTAL
        LDCH    =X'05'
        J       @RETPT
SRC     BYTE    C'ABCDEF'
DEST    RESB    6
RETPT   RESW    1
BUF     RESB    4096
TOTAL   RESW    1
SHOW    RSUB
        END     FIRST
PROG    START   100
FIRST   LDA     #5
        LDB     #LEN
        STA     RESULT
        LDA     MSG
        J       FIRST
MSG     BYTE    C'HELLO'
RESULT  RESW    1
LEN     WORD    5
        END     FIRST
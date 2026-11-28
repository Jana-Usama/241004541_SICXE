LITS    START   0
        LDA     =C'EOF'
        +LDB    #FAR
        BASE    FAR
        LDX     FAR
        LTORG
BIG     RESB    4096
FAR     WORD    1
        END
.psx
.open "game.exe", 0x8000F800
; New user data only. Keep all other options and existing saves.
.org 0x800910a8
    addiu v1, zero, 0x3f
.org 0x80064640
    jal latin

; Last 1.5 KiB of level 1 kanji. 80105D00 is overwritten on boot.
.org 0x800F9D54
.area 1536
latin:
    andi t0, a0, 0xff
    addiu t0, t0, -0xa0
    sltiu t1, t0, 48
    bnez t1, pair
    srl t2, a0, 8
original:
    j 0x80064110
    nop
pair:
    addiu t2, t2, -0x40
    sltiu t1, t2, 96
    bnez t1, even
    sll t0, t0, 1
    addiu t0, t0, 1
    addiu t2, t2, -96
even:
    sltiu t1, t2, 95
    beqz t1, original
    sltiu t1, t0, 95
    beqz t1, original
    nop
    la t3, letters
    sll t1, t0, 1
    addu t1, t1, t0
    sll t0, t0, 3
    addu t0, t0, t1
    addu t0, t0, t3
    sll t1, t2, 1
    addu t1, t1, t2
    sll t2, t2, 3
    addu t2, t2, t1
    addu t2, t2, t3
    la v0, cell
    move t3, v0
    li t4, 11
row:
    lbu t5, 0(t0)
    lbu t6, 0(t2)
    sll t5, t5, 3
    srl t7, t6, 3
    or t5, t5, t7
    sll t6, t6, 5
    sb t5, 0(t3)
    sb t6, 1(t3)
    addiu t0, t0, 1
    addiu t2, t2, 1
    addiu t4, t4, -1
    bnez t4, row
    addiu t3, t3, 2
    jr ra
    nop
cell:
    .fill 22
letters:
    .incbin "latin.dat"
.endarea
.close

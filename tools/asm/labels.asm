.psx
.open "game.exe", 0x8000F800

; Menu label allocator, 0x80062498 (label, sprite out) -> next sprite. The original keeps one shelf per label width
; in the 256 x 256 texels at VRAM (832, 256), sized for the Japanese: two 8-cell and two 9-cell labels fit, and a
; third runs into the next shelf. English widths differ, so every width now shares one shelf. It uses cursor 0 of the
; original ten, which the game still saves and restores as a block (0x80062430, 0x80062464).
; The caller centres the sprite in its button by the sprite's width, so the blanks that pad an English label (a cell
; is two letters) do not count towards it.

CURSOR      equ 0x8012A7B8      ; x in texels, y
STRLEN      equ 0x800C6C90
DRAW_LABEL  equ 0x80061B54      ; (string, rect, 0)

.org 0x80062498
.area 0x154
    addiu sp, sp, -0x30
    sw ra, 0x28(sp)
    sw s1, 0x24(sp)
    sw s0, 0x20(sp)
    move s0, a1
    jal STRLEN
    move s1, a0
    srl v1, v0, 1               ; cells
    slti t0, v1, 2
    bnez t0, @@return           ; one cell or none: nothing drawn, the sprite slot is not taken
    addu t6, s1, v0             ; the end of the label
    sll t2, v1, 1
    addu t2, t2, v1
    sll t2, t2, 2               ; width in texels
    move t7, t2                 ; and without the blanks at the end
@@trim:
    lbu t8, -2(t6)
    lbu t9, -1(t6)
    addiu t8, t8, -0xA0         ; 0: the cell's first letter is a space or "!"
    sltiu v1, t8, 48
    beqz v1, @@trimmed          ; not a Latin pair
    addiu v1, zero, 0xA0
    beq t9, v1, @@half          ; its second letter is a space, after an odd first letter
    addiu v1, zero, 0x40
    bne t9, v1, @@trimmed       ; the same after an even one, a space itself in cell A040
    nop
    bnez t8, @@half
    nop
    addiu t7, t7, -12
    bgtz t7, @@trim
    addiu t6, t6, -2
@@half:
    addiu t7, t7, -6
@@trimmed:
    sh t7, 4(s0)
    addiu t3, zero, 12
    sh t3, 6(s0)
    lui t4, hi(CURSOR)
    addiu t4, t4, lo(CURSOR)
    lhu t0, 0(t4)
    lhu t1, 2(t4)
    nop
    addu t5, t0, t2
    slti t5, t5, 0x101
    bnez t5, @@place
    nop
    move t0, zero
    addiu t1, t1, 12
@@place:
    sb t0, 0(s0)
    sb t1, 1(s0)
    addiu t5, zero, 0x7C38
    sh t5, 2(s0)
    addu t5, t0, t2
    sh t5, 0(t4)
    sh t1, 2(t4)
    srl t5, t0, 2
    addiu t5, t5, 0x340
    sh t5, 0x10(sp)
    addiu t5, t1, 0x100
    sh t5, 0x12(sp)
    addiu t5, zero, 3
    sh t5, 0x14(sp)
    sh t3, 0x16(sp)
    move a0, s1
    addiu a1, sp, 0x10
    jal DRAW_LABEL
    move a2, zero
    addiu s0, s0, 8
@@return:
    move v0, s0
    lw ra, 0x28(sp)
    lw s1, 0x24(sp)
    lw s0, 0x20(sp)
    jr ra
    addiu sp, sp, 0x30
.endarea

; Background picker: its three columns end at x 302. "View/Night" needs more than the middle column's 56 px, so that
; one takes 8 px, 4 from each of the place columns, whose 14 letters need 84.
.org 0x8005D11C                 ; x of the place columns, when the picker opens and when the group changes
    addiu a1, zero, 0x7A
.org 0x8005D2BC
    addiu a1, zero, 0x7A
.org 0x800E5F74 :: .halfword 64 ; outdoors: button widths of the lists (record: labels, w, h, ..)
.org 0x800E5F80 :: .halfword 64 ; indoors
.org 0x800E5F8C :: .halfword 88
.org 0x800E5F98 :: .halfword 88
.org 0x800E5FA4 :: .halfword 88
.org 0x800E5FB0 :: .halfword 88
.org 0x800E5FBC :: .halfword 88
.org 0x800E5FC8 :: .halfword 88
.org 0x800E5FD4 :: .halfword 88
.close

.psx
.open "game.exe", 0x8000F800

; Craymel Lab mission sentences in English word order (docs/re/graphics.md). The Japanese drawer at 0x8007B508
; places each word sprite with its own code; this replaces that code with one item list per mission type.
; Kept from the original frame: s2 icon records, s4 word records (18 bytes, width at +4), s5 ordering table,
; s7 y, s0 line height, fp digit width, sp+0x28 lab data, sp+0x2C digit record, sp+0x30 em, sp+0x38 icon width,
; sp+0x6C x, sp+0x78 brightness. Here s1 = item pointer, s3 = x, s6 = y of the line.

PLAYER          equ 0x8010A14C      ; -> player block (the original's lui 0x8011, lw -0x5EB4)
DRAW_SPRITE     equ 0x800ADE14      ; (ot, record, x, y, r, g, b, 0)
DRAW_NUMBER     equ 0x800AEE74      ; (ot, digits, width, bright, 0, n, right x, bottom y, 0)
DIGITS          equ 0x800AF3A0      ; (n) -> count
DRAW_ICON       equ 0x8007B430      ; (ot, icons, colour, x, y, em, bright)
DRAW_SEQUENCE   equ 0x8007B2AC      ; (ot, icons, arrow record, x, y, icon width, 0xFF, bright) -> x

; item kinds; the second byte of an item is its argument
I_END   equ 0
I_LINE  equ 1
I_WORD  equ 2       ; record
I_GAP   equ 3
I_NUM   equ 4       ; offset in the player block minus 0x100; 0: the byte at 0x0F
I_ICON  equ 5       ; offset in the player block minus 0x100
I_SEQ   equ 6       ; 1: with arrows
I_FRAME equ 7       ; the frame's colour icon

.org 0x8007B600
    move a2, zero               ; no static word list: every word is drawn below

.org 0x8007B61C
    j mission

.org 0x8007C168                 ; the goal panel's row counter: x of the number's right and the word's left edge
    addiu s1, s3, 0x35          ; 0x3A in the original; "rows" is 11 px wider than its word

.org 0x800F8154
.area 0x800
mission:
    lui v0, hi(PLAYER)
    lw v0, lo(PLAYER)(v0)
    lw s3, 0x6C(sp)             ; the state words sit on a third line, right edge at x + 10 em
    lw v1, 0x30(sp)
    nop
    sll t0, v1, 3
    sll t1, v1, 1
    addu t0, t0, t1
    addu s3, s3, t0             ; x + 10 em
    lw t2, 0x28(sp)
    nop
    lbu t0, 0x95(t2)            ; dark
    lbu t1, 0x94(t2)            ; haste
    nop
    or t1, t1, t0
    beqz t1, place
    addiu t1, s0, -14           ; the 12 px sentence is 14 px a line: three lines only fit 12 apart and higher up
    bnez t1, place
    nop
    addiu s0, zero, 12
    addiu s7, s7, -4
place:
    sll s6, s0, 1
    addu s6, s7, s6
    beqz t0, haste
    nop
    addiu a1, s4, 22 * 18
    lhu t1, 4(a1)
    nop
    subu s3, s3, t1
    jal sprite
    move a2, s3
    addiu s3, s3, -4
haste:
    lw t2, 0x28(sp)
    nop
    lbu t0, 0x94(t2)
    nop
    beqz t0, sentence
    nop
    addiu a1, s4, 23 * 18
    lhu t1, 4(a1)
    nop
    subu s3, s3, t1
    jal sprite
    move a2, s3
sentence:
    lui v0, hi(PLAYER)
    lw v0, lo(PLAYER)(v0)
    nop
    lb v1, 0x128(v0)            ; mission type
    nop
    sltiu t0, v1, 10
    beqz t0, done
    sll v1, v1, 2
    la t0, programs
    addu t0, t0, v1
    lw s1, 0(t0)
    lw s3, 0x6C(sp)
    move s6, s7
next:
    lbu t0, 0(s1)
    lbu t1, 1(s1)
    addiu s1, s1, 2
    beqz t0, done
    addiu t2, t0, -I_LINE
    beqz t2, newline
    addiu t2, t0, -I_WORD
    beqz t2, word
    addiu t2, t0, -I_GAP
    beqz t2, space
    addiu t2, t0, -I_NUM
    beqz t2, number
    addiu t2, t0, -I_ICON
    beqz t2, icon
    addiu t2, t0, -I_SEQ
    beqz t2, seq
    nop
    j frame
    nop

done:
    j 0x8007BF90                ; the original epilogue
    nop

newline:
    lw s3, 0x6C(sp)
    j next
    addu s6, s6, s0

space:
    lw t0, 0x30(sp)
    nop
    srl t0, t0, 2
    j next
    addu s3, s3, t0

word:
    sll a1, t1, 3
    sll t2, t1, 1
    addu a1, a1, t2
    sll a1, a1, 1               ; record * 20
    subu a1, a1, t1
    subu a1, a1, t1             ; record * 18
    addu a1, s4, a1
    lhu t2, 4(a1)
    move a2, s3
    jal sprite
    addu s3, s3, t2
    j next
    nop

number:
    lui v0, hi(PLAYER)
    lw v0, lo(PLAYER)(v0)
    bnez t1, high
    addu v0, v0, t1
    addiu v0, v0, 0x0F - 0x100
high:
    lb a0, 0x100(v0)
    nop
    bgez a0, positive
    nop
    negu a0, a0
positive:
    sw a0, 0x24(sp)
    jal DIGITS
    nop
    mult fp, v0
    move a0, s5
    lw a1, 0x2C(sp)
    move a2, fp
    lw a3, 0x78(sp)
    lw t1, 0x24(sp)
    sw zero, 0x10(sp)
    sw t1, 0x14(sp)
    mflo t0
    addu s3, s3, t0
    sw s3, 0x18(sp)
    lw t0, 0x34(sp)
    nop
    addu t0, s6, t0
    sw t0, 0x1C(sp)
    jal DRAW_NUMBER
    sw zero, 0x20(sp)
    j next
    nop

icon:
    lui v0, hi(PLAYER)
    lw v0, lo(PLAYER)(v0)
    nop
    addu v0, v0, t1
    lb a2, 0x100(v0)
    move a0, s5
    move a1, s2
    move a3, s3
    lw t0, 0x30(sp)
    lw t1, 0x78(sp)
    sw s6, 0x10(sp)
    sw t0, 0x14(sp)
    jal DRAW_ICON
    sw t1, 0x18(sp)
    lw t0, 0x38(sp)
    j next
    addu s3, s3, t0

seq:
    move a2, zero
    beqz t1, seq_draw
    move a0, s5
    addiu a2, s4, 2 * 18        ; the arrow
seq_draw:
    move a1, s2
    move a3, s3
    lw t0, 0x38(sp)
    lw t1, 0x78(sp)
    addiu t2, zero, 0xFF
    sw s6, 0x10(sp)
    sw t0, 0x14(sp)
    sw t2, 0x18(sp)
    jal DRAW_SEQUENCE
    sw t1, 0x1C(sp)
    j next
    move s3, v0

frame:
    lui v0, hi(PLAYER)
    lw v0, lo(PLAYER)(v0)
    nop
    lbu v0, 0x12C(v0)
    lw t0, 0x28(sp)
    sll v0, v0, 24
    sra v0, v0, 28
    addu v0, v0, t0
    lbu v1, 0xE7(v0)
    move a2, s3
    sll v0, v1, 3
    subu v0, v0, v1
    addiu v0, v0, 6             ; icon record 7 * colour + 6
    sll a1, v0, 3
    addu a1, a1, v0
    sll a1, a1, 1
    jal sprite
    addu a1, s2, a1
    lw t0, 0x38(sp)
    j next
    addu s3, s3, t0

; a1 = record, a2 = x; draws on the current line at the sentence's brightness.
sprite:
    addiu sp, sp, -0x28
    sw ra, 0x24(sp)
    lbu t0, 0x78 + 0x28(sp)
    move a0, s5
    move a3, s6
    sw t0, 0x10(sp)
    sw t0, 0x14(sp)
    sw t0, 0x18(sp)
    jal DRAW_SPRITE
    sw zero, 0x1C(sp)
    lw ra, 0x24(sp)
    nop
    jr ra
    addiu sp, sp, 0x28

.align 4
programs:
    .word type0, type1, type2, type3, type4, type5, type6, type6, type8, type9

; "Fill the frame with [c]"
type0:
    .byte I_WORD, 8, I_GAP, 0, I_FRAME, 0, I_END, 0
; "Last N moves without / crossing the line"
type1:
    .byte I_WORD, 18, I_GAP, 0, I_NUM, 0, I_GAP, 0, I_WORD, 10, I_GAP, 0, I_WORD, 1, I_LINE, 0
    .byte I_WORD, 17, I_END, 0
; "Last N moves without / reacting [c]"
type2:
    .byte I_WORD, 18, I_GAP, 0, I_NUM, 0, I_GAP, 0, I_WORD, 10, I_GAP, 0, I_WORD, 1, I_LINE, 0
    .byte I_WORD, 3, I_GAP, 0, I_ICON, 0x2C, I_END, 0
; "Make a N -chain!"
type3:
    .byte I_WORD, 21, I_GAP, 0, I_NUM, 0x2A, I_WORD, 4, I_END, 0
; "Drain N / or more at once"
type4:
    .byte I_WORD, 13, I_GAP, 0, I_NUM, 0x2B, I_LINE, 0, I_WORD, 6, I_END, 0
; "Drain N or more at once / Make a N -chain!"
type5:
    .byte I_WORD, 13, I_GAP, 0, I_NUM, 0x2B, I_GAP, 0, I_WORD, 6, I_LINE, 0
    .byte I_WORD, 21, I_GAP, 0, I_NUM, 0x2A, I_WORD, 5, I_END, 0
; "React in order: / [c]->[c]"
type6:
    .byte I_WORD, 0, I_LINE, 0, I_SEQ, 1, I_END, 0
; "React stones / N times"
type8:
    .byte I_WORD, 16, I_GAP, 0, I_WORD, 15, I_LINE, 0, I_NUM, 0x2E, I_GAP, 0, I_WORD, 20, I_END, 0
; "React at once: / [c][c]"
type9:
    .byte I_WORD, 11, I_LINE, 0, I_SEQ, 0, I_END, 0
.endarea
.close

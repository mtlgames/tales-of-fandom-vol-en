.psx
.open "game.exe", 0x8000F800
.include "ranking.inc"          ; written by tools/ranking.py: word positions and strings

; The online ranking panel (0x8008D3A0). The original picks each label out of two glyph rows by hand-placed
; sprites, in Japanese word order; this draws the same fields in English. Lines, by the entry's layout byte 0x22C
; (1: title, rating, author, subject; 2: title, rating, subject; 3: title, subject; 4: rating, author, subject):
;   Title: <title>
;   Rating: Under review   |   Rating: Popular #12  Score 45.67%
;   Author: <name> (20-29)
;   Subject: <genre> <series>
; Kept from the original frame: s3 next packet, sp+0x84 ordering table. Here s0 = ordering table, s1 = x, s7 = y.
; Glyph rows below the entry's first (ctx+0x228): title 0, author 12, row A 24, row B 36, names and age 48.

CTX         equ 0x1C6C          ; gp offset
SPRITE      equ 0x800897BC      ; (packet, ot, z, x, y, w, h, vram x, vram y, clut x, clut y) -> next packet
STRLEN      equ 0x800C6C90
UPLOAD      equ 0x8008A560      ; (string, vram x, vram y)

.org 0x8003CFF8
.include "ranking_row_a.inc"
.org 0x8003D024
    .fill 34, 0                 ; the second Japanese row: now row_b

.org 0x8008D098                 ; load of the second row
    lui a0, hi(row_b)
    addiu a0, a0, lo(row_b)

.org 0x8008D0CC                 ; the rest of the panel's uploads: subject names and age group, from the tables below
    j name_uploads              ; (the filter list's own names are padded to sit centred in its field)
    nop

.org 0x8008D758
.area 0x1344
    lw t0, CTX(gp)
    lw s0, 0x84(sp)
    lbu t1, 0x22C(t0)
    addiu s7, zero, 0
    beqz t1, no_panel
    lhu t2, 0x222(t0)
    nop
    addiu s7, t2, 4

    addiu v0, zero, 4
    beq t1, v0, line_rating
    nop
    jal left
    nop
    addiu a1, zero, TITLE
    addiu a2, zero, TITLE_N
    jal word
    addiu a3, zero, 24
    addiu s1, s1, 6
    lw a0, CTX(gp)
    jal STRLEN
    addiu a0, a0, 0x0C
    move a2, v0
    move a1, zero
    jal word
    move a3, zero
    addiu s7, s7, 20

line_rating:
    lw t0, CTX(gp)
    addiu v0, zero, 3
    lbu t1, 0x22C(t0)
    nop
    beq t1, v0, line_author
    nop
    jal left
    nop
    addiu a1, zero, RATING
    addiu a2, zero, RATING_N
    jal word
    addiu a3, zero, 24
    lw t0, CTX(gp)
    addiu v0, zero, 1
    lbu t1, 0x6E(t0)
    addiu a3, zero, 36
    bne t1, v0, @@ranked
    addiu v0, zero, 2
    addiu a1, zero, PENDING
    jal word
    addiu a2, zero, PENDING_N
    j @@end
    nop
@@ranked:
    addiu a1, zero, POPULAR
    beq t1, v0, @@kind
    addiu a2, zero, POPULAR_N
    addiu a1, zero, CLASSIC
    addiu a2, zero, CLASSIC_N
@@kind:
    jal word
    nop
    addiu a1, zero, NUMBER
    addiu a2, zero, NUMBER_N
    jal word
    addiu a3, zero, 36
    lw t0, CTX(gp)
    addiu a1, zero, 1           ; at least one digit
    lhu a0, 0x230(t0)
    jal put_number
    move a2, zero               ; no point
    addiu s1, s1, 12
    addiu a1, zero, SCORE
    addiu a2, zero, SCORE_N
    jal word
    addiu a3, zero, 24
    lw t0, CTX(gp)
    addiu a1, zero, 3           ; hundredths: 0.00
    lhu a0, 0x232(t0)
    jal put_number
    addiu a2, zero, 2
    addiu a1, zero, PERCENT
    addiu a2, zero, PERCENT_N
    jal word
    addiu a3, zero, 24
@@end:
    addiu s7, s7, 20

line_author:
    lw t0, CTX(gp)
    addiu v0, zero, 1
    lbu t1, 0x22C(t0)
    addiu v1, zero, 4
    beq t1, v0, @@draw
    nop
    bne t1, v1, line_subject
    nop
@@draw:
    jal left
    nop
    addiu a1, zero, AUTHOR
    addiu a2, zero, AUTHOR_N
    jal word
    addiu a3, zero, 24
    lw a0, CTX(gp)
    jal STRLEN
    addiu a0, a0, 0x34
    move a2, v0
    move a1, zero
    jal word
    addiu a3, zero, 12
    addiu s1, s1, 6
    lw t0, CTX(gp)
    addiu a2, zero, 20          ; cell 10 of the names row
    lbu a0, 0x22D(t0)
    la a1, age_table
    addiu a0, a0, -1
    jal name
    addiu a3, zero, AGE_COUNT
    addiu s7, s7, 20

line_subject:
    jal left
    nop
    addiu a1, zero, SUBJECT
    addiu a2, zero, SUBJECT_N
    jal word
    addiu a3, zero, 24
    addiu s1, s1, 6
    lw t0, CTX(gp)
    move a2, zero               ; cell 0 of the names row
    lbu a0, 0x22E(t0)
    la a1, genre_table
    jal name
    addiu a3, zero, GENRE_COUNT
    addiu s1, s1, 6
    lw t0, CTX(gp)
    addiu a2, zero, 10          ; cell 5
    lbu a0, 0x22F(t0)
    la a1, series_table
    jal name
    addiu a3, zero, SERIES_COUNT
    addiu fp, sp, 0x38          ; the box drawn next takes its rectangle from here
    j 0x8008EA9C
    nop
no_panel:
    j 0x8008EAF0                ; reloads a0 = ctx, which the original held here; 0x8008EAF4 hangs every menu window
    nop

; Draw entry a0 of the a3 names at table a1, which name_uploads put at letter a2 of the names row; none if a0 is
; out of range.
name:
    addiu sp, sp, -0x20
    sw ra, 0x1C(sp)
    sw s2, 0x18(sp)
    sltu v0, a0, a3
    beqz v0, @@return
    move s2, a2
    sll a0, a0, 2
    addu a0, a0, a1
    lw a0, 0(a0)
    jal STRLEN
    nop
    move a2, v0
    move a1, s2
    jal word
    addiu a3, zero, 48
@@return:
    lw ra, 0x1C(sp)
    lw s2, 0x18(sp)
    jr ra
    addiu sp, sp, 0x20

; x of a new line
left:
    lw t0, CTX(gp)
    nop
    lhu s1, 0x220(t0)
    nop
    jr ra
    addiu s1, s1, 4

; Draw a2 letters from letter a1 of the glyph row a3 px below the entry's first, at (s1, s7); s1 moves past them.
word:
    addiu sp, sp, -0x40
    sw ra, 0x3C(sp)
    sw s6, 0x38(sp)
    sw s5, 0x34(sp)
    sw s4, 0x30(sp)
    move s6, s3                 ; this packet
    andi s5, a1, 1              ; an odd letter starts 6 texels into its cell
    sll s4, a2, 2
    sll v0, a2, 1
    addu s4, s4, v0             ; width: 6 px a letter
    beqz a2, @@return
    lw t0, CTX(gp)
    sw s7, 0x10(sp)
    sw s4, 0x14(sp)
    addiu v0, zero, 12
    sw v0, 0x18(sp)
    srl v0, a1, 1
    sll v1, v0, 1
    addu v0, v0, v1             ; 3 VRAM words a cell
    lhu v1, 8(t0)
    nop
    addu v0, v0, v1
    sw v0, 0x1C(sp)
    addiu v1, v1, 0x30
    sw v1, 0x24(sp)
    lhu v0, 0x228(t0)
    nop
    addu v0, v0, a3
    sw v0, 0x20(sp)
    lhu v0, 0x0A(t0)
    lbu a2, 3(t0)
    addiu v0, v0, 0xA8
    sw v0, 0x28(sp)
    move a0, s3
    move a1, s0
    jal SPRITE
    move a3, s1
    move s3, v0
    beqz s5, @@advance
    lbu v0, 0x0C(s6)
    nop
    addiu v0, v0, 6
    sb v0, 0x0C(s6)
@@advance:
    addu s1, s1, s4
@@return:
    lw ra, 0x3C(sp)
    lw s6, 0x38(sp)
    lw s5, 0x34(sp)
    lw s4, 0x30(sp)
    jr ra
    addiu sp, sp, 0x40

; Draw a0 with at least a1 digits, with a point before the last a2 of them (0: none).
put_number:
    addiu sp, sp, -0x30
    sw ra, 0x2C(sp)
    sw s6, 0x28(sp)
    sw s5, 0x24(sp)
    sw s4, 0x20(sp)
    move s4, zero               ; digits, least significant first, at sp+0x10
    move s6, a2
    addiu t2, zero, 10
@@split:
    divu a0, t2
    mflo a0
    mfhi t0
    addu t1, sp, s4
    sb t0, 0x10(t1)
    addiu s4, s4, 1
    bnez a0, @@split
    slt v0, s4, a1
    bnez v0, @@split
    nop
@@draw:
    bne s4, s6, @@digit
    nop
    beqz s6, @@digit
    addiu a1, zero, POINT
    addiu a2, zero, POINT_N
    jal word
    addiu a3, zero, 36
@@digit:
    addiu s4, s4, -1
    addu t1, sp, s4
    lbu a1, 0x10(t1)
    addiu a2, zero, 1
    jal word
    addiu a3, zero, 36
    bnez s4, @@draw
    nop
    lw ra, 0x2C(sp)
    lw s6, 0x28(sp)
    lw s5, 0x24(sp)
    lw s4, 0x20(sp)
    jr ra
    addiu sp, sp, 0x30

; The names row, 48 px below the entry's first (the uploads' s2): genre at cell 0, series at cell 5, age at cell 10.
name_uploads:
    lw t0, CTX(gp)
    move a2, zero
    lbu a0, 0x22E(t0)
    la a1, genre_table
    jal upload_name
    addiu a3, zero, GENRE_COUNT
    lw t0, CTX(gp)
    addiu a2, zero, 15          ; cells in VRAM words: 3 each
    lbu a0, 0x22F(t0)
    la a1, series_table
    jal upload_name
    addiu a3, zero, SERIES_COUNT
    lw t0, CTX(gp)
    addiu a2, zero, 30
    lbu a0, 0x22D(t0)
    la a1, age_table
    addiu a0, a0, -1
    jal upload_name
    addiu a3, zero, AGE_COUNT
    lw v0, CTX(gp)
    addiu a0, zero, -3
    lw v1, 0x4C(v0)
    nop
    and v1, v1, a0
    j 0x8008D1C0
    sw v1, 0x4C(v0)

; Upload entry a0 of the a3 names at table a1, a2 VRAM words into the names row; none if a0 is out of range.
upload_name:
    sltu v0, a0, a3
    beqz v0, @@none
    sll a0, a0, 2
    addu a0, a0, a1
    lw t0, CTX(gp)
    lw a0, 0(a0)
    lh a1, 8(t0)
    lhu t1, 0x0A(t0)
    addu a1, a1, a2
    addiu v1, s2, 4
    sll v0, v1, 1
    addu v0, v0, v1
    sll v0, v0, 2               ; 12 px a row
    addu a2, t1, v0
    sll a2, a2, 16
    j UPLOAD                    ; returns to our caller
    sra a2, a2, 16
@@none:
    jr ra
    nop

.include "ranking_strings.inc"
.endarea
.close

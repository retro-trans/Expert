"""R3000A code for the SLPS-00342 renderer. All locations are virtual addresses."""

from font import pack_font
from keystone import KS_ARCH_MIPS, KS_MODE_LITTLE_ENDIAN, KS_MODE_MIPS32, Ks

VWF = 0x80017B70
FONT = 0x800177B8
MENU = 0x800104A0
STORY = 0x80104670
asm = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 | KS_MODE_LITTLE_ENDIAN)


def install(exe, kuma, chars):
    def emit(addr, end, src):
        buf, origin = (exe, 0x8000F800) if addr < 0x800D8264 else (kuma, 0x800D8264)
        code = (
            src
            if isinstance(src, bytes)
            else bytes(asm.asm(".set noreorder\n" + src, addr)[0])
        )
        assert len(code) <= end - addr, (hex(addr), len(code), end - addr)
        buf[addr - origin : end - origin] = code.ljust(end - addr, b"\0")

    emit(FONT, VWF, pack_font(chars))
    # a0 encoded cursor, a1 destination, a2 ink, a3 paper, t8 starting column, t9 gradient.
    # Each call writes exactly one 16x16 tile. A partially drawn glyph resumes in the next.
    emit(
        VWF,
        0x80017C38,
        """
  move $v0,$a0
  move $v1,$t8
  addiu $t7,$a1,16
  lui $t6,0x8001
  ori $t6,$t6,0x77b8
 next:
  lbu $t0,0($v0)
  move $t4,$a1
  sltiu $t1,$t0,160
  beq $t1,$zero,glyph
  move $t8,$a2
  ori $t0,$zero,160
 glyph:
  sll $t2,$t0,1
  addu $t2,$t2,$t6
  lhu $t2,-320($t2)
  sb $a3,0($t4)
  srl $t3,$t2,12
  andi $t2,$t2,4095
  addu $t2,$t2,$t6
  addu $t2,$t2,$v1
  lbu $t2,0($t2)
  sb $a3,16($t4)
  sll $t2,$t2,1
  addu $t2,$t2,$t6
  lhu $t2,190($t2)
  sb $a3,224($t4)
  sb $a3,240($t4)
  ori $t5,$zero,12
 row:
  andi $a0,$t2,1
  beq $a0,$zero,store
  move $a0,$a3
  move $a0,$t8
 store:
  sb $a0,32($t4)
  addu $t8,$t8,$t9
  srl $t2,$t2,1
  addiu $t5,$t5,-1
  bne $t5,$zero,row
  addiu $t4,$t4,16
  addiu $v1,$v1,1
  bne $v1,$t3,more
  addiu $a1,$a1,1
  move $v1,$zero
  xori $t1,$t1,1
  addu $v0,$v0,$t1
 more:
  bne $a1,$t7,next
  nop
  jr $ra
  nop
 """,
    )
    # The old card renderer counted pairs. Use the compiler's tile count instead.
    emit(
        0x800148E8,
        0x80014914,
        """
  move $a0,$s0
  jal 0x800104a8
  ori $a1,$zero,1
  move $s2,$v0
 """,
    )
    emit(0x800EFFD0, 0x800EFFD8, "jal 0x800104a0\nmove $a0,$s0")
    # Separate entry for fixed 256px overlay prompts vs variable length card lines.
    emit(
        MENU,
        0x800105AC,
        """
  b begin
  move $a1,$zero
  ori $a1,$zero,1
 begin:
  addiu $sp,$sp,-320
  sw $ra,316($sp)
  sw $s0,312($sp)
  sw $s1,308($sp)
  sw $s2,304($sp)
  sw $s3,300($sp)
  sw $s4,296($sp)
  move $s4,$a0
  lw $s3,16($s4)
  ori $t0,$zero,768
  ori $t1,$zero,480
  beq $a1,$zero,rect
  ori $s2,$zero,16
  ori $t0,$zero,896
  ori $t1,$zero,256
  lbu $s2,-1($s3)
 rect:
  lbu $t2,12($s4)
  sh $t0,272($sp)
  addu $t1,$t1,$t2
  sh $t1,274($sp)
  ori $t0,$zero,8
  sh $t0,276($sp)
  ori $t0,$zero,16
  sh $t0,278($sp)
  move $s1,$s2
  move $s0,$zero
 tile:
  move $a0,$s3
  addiu $a1,$sp,16
  lbu $a2,4($s4)
  lbu $a3,5($s4)
  lbu $t9,6($s4)
  jal 0x80017b70
  move $t8,$s0
  move $s3,$v0
  move $s0,$v1
  addiu $a0,$sp,272
  jal 0x800403ac
  addiu $a1,$sp,16
  jal 0x80040184
  move $a0,$zero
  lhu $t0,272($sp)
  addiu $s1,$s1,-1
  addiu $t0,$t0,8
  bne $s1,$zero,tile
  sh $t0,272($sp)
  move $v0,$s2
  lw $ra,316($sp)
  lw $s0,312($sp)
  lw $s1,308($sp)
  lw $s2,304($sp)
  lw $s3,300($sp)
  lw $s4,296($sp)
  jr $ra
  addiu $sp,$sp,320
 """,
    )
    # s4 is zero in the numeric parser. Reset at row start and at the E command.
    emit(0x800F9340, 0x800F9344, "move $s4,$zero")
    emit(0x800F95A8, 0x800F95AC, "move $s4,$zero")
    emit(
        0x800F9A24,
        0x800F9A8C,
        """
  move $a0,$s1
  addiu $a1,$sp,16
  sll $v0,$s2,2
  addu $v0,$v0,$s2
  sll $v0,$v0,2
  addu $v0,$v0,$s6
  lbu $a2,4($v0)
  lbu $a3,5($v0)
  lbu $t9,6($v0)
  jal 0x80017b70
  move $t8,$s4
  move $s1,$v0
  move $s4,$v1
  addiu $a0,$sp,272
 """,
    )
    emit(0x800F9ABC, 0x800F9AC0, "nop")

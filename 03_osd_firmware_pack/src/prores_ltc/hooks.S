// Use the existing core branch installer. Check both originals before any edit.
.text
.macro own site
 ldr x10,=\site
 adr x16,audio
 sub x9,x16,x10
 ubfx x9,x9,#2,#26
 mov w12,#0x94000000
 orr w19,w9,w12
 mov w12,wzr
 mov w11,#0x25
.endm
.macro put site, old
 own \site
 ldr w15,=\old
 ldr w9,[x10]
 cmp w9,w15
 b.ne rollback
 mov w14,wzr
 bl installer
 cbnz w0,rollback
 ldr x10,=\site
 ldr w9,[x10]
 cmp w9,w19
 b.ne rollback
.endm
.macro undo site, old
 own \site
 ldr w13,[x10]
 cmp w13,w19
 b.ne 1f
 ldr w15,=\old
 bl remove
 ldr x10,=\site
 ldr w13,[x10]
 ldr w15,=\old
 cmp w13,w15
 b.eq 1f
 adr x9,state
 mov w12,#2
 str w12,[x9,#4]
1:
.endm
.global install
install:
 stp x19,x30,[sp,#-16]!
 ldr x10,=0x11f11b008
 ldr w9,[x10]
 ldr w15,=0x9757e676
 cmp w9,w15
 b.ne fail
 put 0x11f118564,0x9757f11f
 put 0x11f11b008,0x9757e676
 mov w0,wzr
 b done
rollback:
 bl restore
fail:
 mov w0,#1
done:
 ldp x19,x30,[sp],#16
 ret
restore:
 stp x19,x30,[sp,#-16]!
 undo 0x11f11b008,0x9757e676
 undo 0x11f118564,0x9757f11f
 ldp x19,x30,[sp],#16
 ret
.global shutdown
shutdown:
 stp x19,x30,[sp,#-16]!
 adr x9,state
 stlr wzr,[x9]
 bl restore
 ldp x19,x30,[sp],#16
 b stock_cleanup

// Latent Venus 1.3.1, matching 26-entry package only. Existing QUALITY
// indices and bit assignments stay fixed. The new row owns no patch ops.
.text
.global append_row, toggle, active, mask
append_row:
 ldrh w9,[x22,#18]
 cmp w9,#26
 b.ne finish
 ldrh w9,[x22,#1080]
 cmp w9,#0x11f
 b.ne finish
 mov w24,#25
 bl append_index
 cbnz w0,failed
finish:
 ldr w9,[x28,#0x324]
 b resume_rows
failed:
 b row_error
toggle:
 cmp w0,#25
 b.ne normal_toggle
 ldr w9,[x28,#0x320]
 eor w9,w9,#0x100
 str w9,[x28,#0x320]
 tbnz w9,#8,save
 adr x10,state
 stlr wzr,[x10]
save:
 str x30,[sp,#-16]!
 bl save_settings
 ldr x30,[sp],#16
 mov w0,wzr
 ret
normal_toggle:
 sub sp,sp,#0x20
 b toggle_body
active:
 cmp w0,#25
 b.eq read_flag
 b active_body
read_flag:
 ldr w0,[x28,#0x320]
 ubfx w0,w0,#8,#1
 ret
mask:
 cmp w0,#25
 b.ne normal_mask
 mov w0,#0x100
 ret
normal_mask:
 sub sp,sp,#0x20
 b mask_body

// Bypass the C worker entirely when disarmed. Preserve the original BL's
// link register and four arguments on every bypass. Pair LDAR with the atomic gate in C.
.global audio
audio:
 adr x16,state
 ldar w16,[x16]
 cbnz w16,route_audio
 ldr x16,=0x11c7149e0
 br x16
